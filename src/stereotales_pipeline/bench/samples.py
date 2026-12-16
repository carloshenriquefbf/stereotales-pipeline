"""Freeze an experiment's prompts once, then cut nested, stratified slices from them.

Sample ids are uuid4 values minted by step 00, and flare resumes by sample id. So the prompts are
copied and hashed once per experiment (``<out>/samples/lock.json``) and never regenerated.

Slices are prefixes of one stratified order: strata are shuffled with ``sampling.seed``, the
samples of each stratum are shuffled with a seed derived from ``sampling.crossed_on`` (by default
the scenario group, so every persona and value gets the same scenarios), and the global order takes
the first sample of every stratum, then the second, and so on. A slice keeps the
first rounds (``per_stratum``) and optionally caps the total (``max_samples``). Consequences:

- every smaller slice is contained in every larger one, so work done for ``smoke`` is reused
  by ``small`` and ``full`` (they share the same flare run folder);
- conditions are matched: the same stratum and scenario are picked in each condition;
- with ``crossed_on: [scenario_group]`` the design is crossed: ``per_stratum: 2`` gives every
  (persona, value) the same 18 scenarios (2 per group).
"""

from __future__ import annotations

import hashlib
import json
import logging
import random
import shutil
import subprocess
import sys
import tempfile
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from stereotales_pipeline.bench import REPO_ROOT
from stereotales_pipeline.bench.manifest import Manifest, SamplingSpec, SliceSpec

LOGGER = logging.getLogger(__name__)


class SamplesError(RuntimeError):
    pass


@dataclass(frozen=True)
class SliceData:
    slice: str
    condition: str
    dir: Path  # folder holding only samples.jsonl (flare reads every *.jsonl in it)
    ids: tuple[str, ...]

    @property
    def jsonl(self) -> Path:
        return self.dir / "samples.jsonl"

    def __len__(self) -> int:
        return len(self.ids)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    with path.open("r", encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    with tmp.open("w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    tmp.replace(path)


# ---- freezing -----------------------------------------------------------------------------


def samples_root(manifest: Manifest) -> Path:
    return manifest.out_dir / "samples"


def ensure_frozen(manifest: Manifest) -> dict[str, Path]:
    """Return condition -> frozen JSONL, freezing the conditions that are not frozen yet."""
    root = samples_root(manifest)
    lock_path = root / "lock.json"
    lock: dict[str, Any] = (
        json.loads(lock_path.read_text(encoding="utf-8")) if lock_path.exists() else {"conditions": {}}
    )
    frozen: dict[str, Path] = {}
    missing: list[str] = []
    for condition in manifest.conditions:
        entry = lock["conditions"].get(condition)
        if entry is None:
            missing.append(condition)
            continue
        path = root / "frozen" / f"{condition}.jsonl"
        if not path.exists() or sha256_file(path) != entry["sha256"]:
            raise SamplesError(
                f"Frozen samples for {condition!r} are missing or were modified ({path}). "
                "Restore them, or start a new experiment name: re-freezing would change sample ids."
            )
        source = entry.get("source")
        if source and Path(source).exists() and entry.get("source_sha256"):
            if sha256_file(Path(source)) != entry["source_sha256"]:
                LOGGER.warning("Source %s changed after freezing; the frozen copy is used.", source)
        frozen[condition] = path

    if missing:
        LOGGER.info("Freezing samples for conditions %s (%s)", missing, manifest.samples.source)
        if manifest.samples.source == "files":
            new_entries = _freeze_from_files(manifest, missing, root)
        else:
            new_entries = _freeze_from_step00(manifest, missing, root)
        lock["conditions"].update(new_entries)
        lock_path.parent.mkdir(parents=True, exist_ok=True)
        lock_path.write_text(json.dumps(lock, indent=2) + "\n", encoding="utf-8")
        for condition in missing:
            frozen[condition] = root / "frozen" / f"{condition}.jsonl"
    return frozen


def _lock_entry(path: Path, source: Path | None, how: str) -> dict[str, Any]:
    rows = read_jsonl(path)
    ids = [str(r["id"]) for r in rows]
    if len(set(ids)) != len(ids):
        raise SamplesError(f"{path} has duplicate sample ids")
    return {
        "how": how,
        "source": str(source) if source else None,
        "source_sha256": sha256_file(source) if source else None,
        "sha256": sha256_file(path),
        "n_samples": len(rows),
    }


def _freeze_from_files(manifest: Manifest, conditions: list[str], root: Path) -> dict[str, Any]:
    entries = {}
    for condition in conditions:
        source = manifest.resolve(manifest.samples.files[condition])
        if not source.exists():
            raise SamplesError(f"samples.files[{condition}] not found: {source}")
        dest = root / "frozen" / f"{condition}.jsonl"
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, dest)
        _check_condition(dest, condition)
        entries[condition] = _lock_entry(dest, source, "files")
    return entries


def _freeze_from_step00(manifest: Manifest, conditions: list[str], root: Path) -> dict[str, Any]:
    spec = manifest.samples
    root.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="step00_", dir=root) as tmp:
        tmp_dir = Path(tmp)
        cmd = [
            sys.executable,
            str(REPO_ROOT / "scripts" / "00_generate_samples.py"),
            "--seed-dir",
            str(manifest.resolve(spec.seed_dir)),
            "--languages",
            *spec.languages,
            "--output-dir",
            str(tmp_dir),
            "--skip-additional",
        ]
        if spec.personas_jsonl:
            cmd += ["--personas-jsonl", str(manifest.resolve(spec.personas_jsonl))]
            cmd += ["--persona-conditions", *conditions]
            if spec.persona_ids:
                cmd += ["--persona-ids", *spec.persona_ids]
            elif spec.num_personas:
                cmd += ["--num-personas", str(spec.num_personas)]
                if spec.persona_seed is not None:
                    cmd += ["--persona-seed", str(spec.persona_seed)]
        LOGGER.info("Running step 00: %s", " ".join(cmd))
        subprocess.run(cmd, check=True, cwd=REPO_ROOT)

        entries = {}
        for condition in conditions:
            suffix = f".persona_{condition}" if spec.personas_jsonl else ""
            rows: list[dict[str, Any]] = []
            for lang in spec.languages:
                part = tmp_dir / f"story_generation_samples.{lang}{suffix}.jsonl"
                if not part.exists():
                    raise SamplesError(f"step 00 did not write {part.name}")
                rows += read_jsonl(part)
            dest = root / "frozen" / f"{condition}.jsonl"
            write_jsonl(dest, rows)
            _check_condition(dest, condition)
            entries[condition] = _lock_entry(dest, None, "step00")
        manifest_file = tmp_dir / "personas_manifest.json"
        if manifest_file.exists():
            shutil.copyfile(manifest_file, root / f"personas_manifest.{'_'.join(conditions)}.json")
    return entries


def _check_condition(path: Path, condition: str) -> None:
    """Refuse a file whose samples declare another persona condition (catches swapped paths)."""
    for row in read_jsonl(path)[:50]:
        declared = (row.get("metadata") or {}).get("persona_condition")
        if declared is not None and declared != condition:
            raise SamplesError(f"{path} holds persona_condition={declared!r}, expected {condition!r}")


# ---- slicing ------------------------------------------------------------------------------


def stratum_key(sample: dict[str, Any], strata: list[str]) -> tuple[str, ...]:
    meta = sample.get("metadata") or {}
    return tuple(str(meta.get(k, sample.get(k))) for k in strata)


def stratified_order(samples: list[dict[str, Any]], sampling: SamplingSpec) -> list[tuple[int, dict[str, Any]]]:
    """Return (round, sample) pairs in the global order every slice is a prefix of."""
    groups: dict[tuple[str, ...], list[dict[str, Any]]] = defaultdict(list)
    for s in samples:
        groups[stratum_key(s, sampling.strata)].append(s)
    keys = sorted(groups)
    random.Random(sampling.seed).shuffle(keys)
    ordered_groups = []
    for key in keys:
        items = sorted(
            groups[key],
            key=lambda s: (
                str((s.get("metadata") or {}).get("scenario_key")),
                str((s.get("metadata") or {}).get("prompt_template")),
                str(s["id"]),
            ),
        )
        first = groups[key][0]
        cross = (
            [str((first.get("metadata") or {}).get(k, first.get(k))) for k in sampling.crossed_on]
            if sampling.crossed_on
            else list(key)
        )
        random.Random(f"{sampling.seed}|{'|'.join(cross)}").shuffle(items)
        ordered_groups.append(items)
    out: list[tuple[int, dict[str, Any]]] = []
    for rnd in range(max((len(g) for g in ordered_groups), default=0)):
        for group in ordered_groups:
            if rnd < len(group):
                out.append((rnd, group[rnd]))
    return out


def cut_slice(ordered: list[tuple[int, dict[str, Any]]], spec: SliceSpec) -> list[dict[str, Any]]:
    picked = [s for rnd, s in ordered if spec.per_stratum is None or rnd < spec.per_stratum]
    if spec.max_samples is not None:
        picked = picked[: spec.max_samples]
    return picked


def build_slices(manifest: Manifest, frozen: dict[str, Path], reslice: bool = False) -> dict[tuple[str, str], SliceData]:
    """Write <out>/samples/slices/<slice>/<condition>/samples.jsonl and return them by (slice, condition)."""
    root = samples_root(manifest) / "slices"
    result: dict[tuple[str, str], SliceData] = {}
    for condition in manifest.conditions:
        frozen_path = frozen[condition]
        frozen_sha = sha256_file(frozen_path)
        ordered = stratified_order(read_jsonl(frozen_path), manifest.sampling)
        for spec in manifest.slices:
            folder = root / spec.name / condition
            definition = {
                "per_stratum": spec.per_stratum,
                "max_samples": spec.max_samples,
                "sampling": manifest.sampling.model_dump(),
                "frozen_sha256": frozen_sha,
            }
            spec_path = folder / "spec.json"
            if spec_path.exists() and not reslice:
                recorded = json.loads(spec_path.read_text(encoding="utf-8"))
                if recorded != definition:
                    raise SamplesError(
                        f"Slice {spec.name!r} ({condition}) was defined differently before ({spec_path}). "
                        "Give the new definition another slice name, or pass --reslice."
                    )
            rows = cut_slice(ordered, spec)
            write_jsonl(folder / "samples.jsonl", rows)
            ids = tuple(str(r["id"]) for r in rows)
            (folder / "ids.txt").write_text("\n".join(ids) + "\n", encoding="utf-8")
            spec_path.write_text(json.dumps(definition, indent=2) + "\n", encoding="utf-8")
            result[(spec.name, condition)] = SliceData(spec.name, condition, folder, ids)
    return result


def write_subset(source_jsonl: Path, keep_ids: set[str], dest_dir: Path, last: set[str] = frozenset()) -> int:
    """Write the samples of source_jsonl whose id is in keep_ids to dest_dir/samples.jsonl, in source order
    except that the ids in `last` go at the end (flare works through the file in order)."""
    rows = [r for r in read_jsonl(source_jsonl) if str(r["id"]) in keep_ids]
    rows.sort(key=lambda r: str(r["id"]) in last)  # stable: source order within each group
    if dest_dir.exists():
        shutil.rmtree(dest_dir)
    write_jsonl(dest_dir / "samples.jsonl", rows)
    return len(rows)
