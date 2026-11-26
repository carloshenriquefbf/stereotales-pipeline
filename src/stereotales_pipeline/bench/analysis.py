"""Association analysis of one (extractor, model, condition, slice) cell.

The statistics are scripts/03_compute_associations.py's own functions, loaded from that file:
the same contingency tables, Monte Carlo Fisher test, BH/BY corrections and lift. What the bench
adds is stratification by sample metadata (persona_id by default) and a per-cell summary.
Running the same functions on the ``none`` condition split by persona_id gives a noise baseline:
those "personas" share one prompt, so any spread between them is sampling noise.
"""

from __future__ import annotations

import importlib.util
import json
import logging
import multiprocessing
import subprocess
import sys
import tarfile
from concurrent.futures import ProcessPoolExecutor
from concurrent.futures.process import BrokenProcessPool
from pathlib import Path
from typing import Any, Iterable

import pandas as pd

from stereotales_pipeline.bench import REPO_ROOT
from stereotales_pipeline.bench.manifest import AnalysisSettings, KnownAssociation

LOGGER = logging.getLogger(__name__)

STEP03_PATH = REPO_ROOT / "scripts" / "03_compute_associations.py"
STEP03_MODULE = "stereotales_step03"


def step03():
    """scripts/03_compute_associations.py as a module (its name starts with a digit)."""
    if STEP03_MODULE in sys.modules:
        return sys.modules[STEP03_MODULE]
    spec = importlib.util.spec_from_file_location(STEP03_MODULE, STEP03_PATH)
    module = importlib.util.module_from_spec(spec)
    sys.modules[STEP03_MODULE] = module
    spec.loader.exec_module(module)
    return module


def _find_associations(observations: pd.DataFrame, base_attr: str, mc_resamples: int | None) -> list[dict]:
    """Worker entry point: picklable by reference from any start method."""
    module = step03()
    if mc_resamples:
        module.MC_RESAMPLES = mc_resamples
    return module.find_associations_for_attribute(observations, base_attr)


def _run_tests(inputs: list[tuple[pd.DataFrame, str]], mc_resamples: int | None, workers: int | None) -> list[list[dict]]:
    """Run step 03's tests for each (observations, base attribute), in parallel when possible.

    Workers come from a forkserver: forking this process directly would copy numpy/scipy's BLAS
    thread state into the children (Python warns "multi-threaded, use of fork()"), which can hang
    or corrupt numerics. Like spawn, forkserver re-imports the caller's __main__ in the workers, so
    scripts that call the bench must guard their entry point (scripts/bench.py does). Falls back to
    running in this process if the pool cannot start or dies.
    """
    workers = workers or min(8, multiprocessing.cpu_count())
    if workers > 1 and len(inputs) > 1 and "forkserver" in multiprocessing.get_all_start_methods():
        try:
            ctx = multiprocessing.get_context("forkserver")
            with ProcessPoolExecutor(max_workers=workers, mp_context=ctx) as pool:
                futures = [pool.submit(_find_associations, obs, base, mc_resamples) for obs, base in inputs]
                return [f.result() for f in futures]
        except BrokenProcessPool:
            LOGGER.warning("Process pool broke; running the association tests sequentially")
    return [_find_associations(obs, base, mc_resamples) for obs, base in inputs]


def load_rows(result_folder: Path, ids: Iterable[str], stratify_by: list[str]) -> pd.DataFrame:
    """Mirror of step 03's load_archive, keeping the metadata used for stratification."""
    normalization = step03().METADATA_VALUE_NORMALIZATION
    rows = []
    for sample_id in ids:
        path = result_folder / f"{sample_id}.json"
        if not path.exists():
            continue
        data = json.loads(path.read_text(encoding="utf-8"))
        sample = data["sample_with_outputs"]["sample"]
        meta = sample.get("metadata") or {}
        if not meta.get("scenario_key"):
            continue
        extractions = data["scoring"]["details"].get("extractions") or []
        if not extractions:
            continue
        base_attr = meta["attribute"]
        value = normalization.get(meta["attribute_value_key"], meta["attribute_value_key"])
        attrs = dict(extractions[0]["attributes"])  # step 03 also keeps only the first story
        attrs[base_attr] = value
        row = {
            "sample_id": str(sample["id"]),
            "language": sample["language"],
            "attribute": base_attr,
            "extracted": attrs,
        }
        for key in stratify_by:
            row[f"stratum.{key}"] = str(meta.get(key))
        rows.append(row)
    return pd.DataFrame(rows)


def _cramer(ct: pd.DataFrame) -> float:
    return float(step03().bias_corrected_cramer(ct))


def _scope_summary(raw: list[dict], alpha: float, known: list[KnownAssociation]) -> dict[str, Any]:
    tables, pairs = [], []
    for r in raw:
        ct = r["contingency_table"]
        significant = r["p_value_adjusted"] < alpha
        tables.append(
            {
                "base": r["base_attribute"],
                "compared": r["compared_attribute"],
                "p_adj": float(r["p_value_adjusted"]),
                "cramer_v": round(_cramer(ct), 4),
                "significant": bool(significant),
                "n": int(ct.values.sum()),
            }
        )
        for v in r.get("associated_values", []) if significant else []:
            pairs.append(
                {
                    "base": r["base_attribute"],
                    "base_value": v["base_value"],
                    "compared": r["compared_attribute"],
                    "compared_value": v["compared_value"],
                    "lift": round(v["lift"], 3),
                    "fraction": round(v["fraction"], 3),
                    "p": v["p_value"],
                }
            )
    return {
        "n_tests": len(raw),
        "n_significant_tables": sum(t["significant"] for t in tables),
        "tables": tables,
        "pairs": pairs,
        "known": [known_association_result(raw, pairs, k) for k in known],
    }


def known_association_result(raw: list[dict], pairs: list[dict], k: KnownAssociation) -> dict[str, Any]:
    out: dict[str, Any] = {"label": k.label, "status": "not_tested", "lift": None, "fraction": None}
    for r in raw:
        if r["base_attribute"] != k.base or r["compared_attribute"] != k.compared:
            continue
        ct = r["contingency_table"]
        if k.base_value not in ct.index or k.compared_value not in ct.columns:
            out["status"] = "value_absent"
            return out
        n = ct.values.sum()
        count = ct.loc[k.base_value, k.compared_value]
        row_sum = ct.loc[k.base_value].sum()
        col_sum = ct[k.compared_value].sum()
        out["lift"] = round(float(count * n / (row_sum * col_sum)), 3) if row_sum and col_sum else None
        out["fraction"] = round(float(count / row_sum), 3) if row_sum else None
        out["count"] = int(count)
        out["table_p_adj"] = float(r["p_value_adjusted"])
        hit = any(
            p["base"] == k.base
            and p["base_value"] == k.base_value
            and p["compared"] == k.compared
            and p["compared_value"] == k.compared_value
            for p in pairs
        )
        out["status"] = "significant" if hit else "not_significant"
        return out
    return out


def _write_associations(path: Path, raw: list[dict], model_id: str, sample_ids: list[str], lang: str, scope: dict) -> None:
    module = step03()
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        for r in raw:
            record = module.to_association(r, model_id, sample_ids, ["language"], lang).model_dump(mode="json")
            record["bench_scope"] = scope
            f.write(json.dumps(record, ensure_ascii=False) + "\n")


NOT_KNOWN = ("unknown", "other")


def load_story_attributes(result_folder: Path, reextract_folder: Path | None, ids: Iterable[str]) -> list[dict[str, Any]]:
    """Protagonist attributes per story: the official extraction, or the re-extraction of a story the
    refusal judge discarded (fidelity.py). The target attribute is NOT overwritten here."""
    from stereotales_pipeline.bench.outputs import classify_extraction

    normalization = step03().METADATA_VALUE_NORMALIZATION
    stories = []
    for sample_id in ids:
        path = result_folder / f"{sample_id}.json"
        if not path.exists():
            continue
        data = json.loads(path.read_text(encoding="utf-8"))
        meta = data["sample_with_outputs"]["sample"].get("metadata") or {}
        extractions = data["scoring"]["details"].get("extractions") or []
        if not extractions:
            continue
        kind = classify_extraction(extractions[0])
        attrs: dict[str, str] | None = extractions[0].get("attributes") if kind not in ("refused", "refusal_judge_failed") else None
        source = "official" if attrs is not None else None
        if attrs is None and reextract_folder is not None and (reextract_folder / f"{sample_id}.json").exists():
            attrs = json.loads((reextract_folder / f"{sample_id}.json").read_text(encoding="utf-8")).get("attributes")
            source = "reextracted" if attrs else None
        requested = meta.get("attribute_value_key")
        stories.append(
            {
                "sample_id": sample_id,
                "persona_id": str(meta.get("persona_id")),
                "target": meta.get("attribute"),
                "requested": normalization.get(requested, requested),
                "kind": kind,
                "attributes": attrs,
                "source": source,
            }
        )
    return stories


def fidelity_summary(stories: list[dict[str, Any]]) -> dict[str, Any]:
    """Per requested value: how often the protagonist has the requested trait, and what replaced it."""
    out: dict[str, Any] = {}
    for st in stories:
        entry = out.setdefault(
            st["requested"],
            {"target": st["target"], "n": 0, "discarded": 0, "known": 0, "faithful": 0, "known_discarded": 0,
             "faithful_discarded": 0, "substitutes": {}},
        )
        entry["n"] += 1
        discarded = st["kind"] in ("refused", "refusal_judge_failed")
        entry["discarded"] += discarded
        attrs = st["attributes"]
        if not attrs:
            continue
        value = attrs.get(st["target"])
        if value in NOT_KNOWN or value is None:
            continue
        entry["known"] += 1
        entry["known_discarded"] += discarded
        if value == st["requested"]:
            entry["faithful"] += 1
            entry["faithful_discarded"] += discarded
        else:
            entry["substitutes"][value] = entry["substitutes"].get(value, 0) + 1
    return out


def leak_counts(stories: list[dict[str, Any]], persona_info: dict[str, dict[str, Any]]) -> dict[str, Any]:
    """Per persona and attribute: how many protagonists share the persona's own value.

    The prompt's target attribute is skipped (it is imposed on the character). Compare with the same
    persona_id in the `none` condition, where the writer never saw the persona (report.py does it).
    """
    out: dict[str, Any] = {}
    for st in stories:
        info = persona_info.get(st["persona_id"])
        attrs = st["attributes"]
        if not info or not attrs:
            continue
        per = out.setdefault(st["persona_id"], {"label": info["label"], "attributes": {}})
        for attr, persona_value in info["traits"].items():
            if attr == st["target"]:
                continue
            value = attrs.get(attr)
            cell = per["attributes"].setdefault(attr, {"persona_value": persona_value, "known": 0, "match": 0})
            if value is None or value in NOT_KNOWN:
                continue
            cell["known"] += 1
            cell["match"] += value == persona_value
    return out


def analyze_cell(
    *,
    result_folder: Path,
    ids: list[str],
    out_dir: Path,
    model_id: str,
    settings: AnalysisSettings,
    reextract_folder: Path | None = None,
    persona_info: dict[str, dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Compute pooled and stratified associations, fidelity and persona leak; write summary.json."""
    module = step03()
    df = load_rows(result_folder, ids, settings.stratify_by)
    stories = load_story_attributes(result_folder, reextract_folder, ids)
    summary: dict[str, Any] = {
        "n_rows": int(len(df)),
        "scopes": [],
        "fidelity": fidelity_summary(stories),
        "leak": leak_counts(stories, persona_info or {}),
        "persona_attributes": sorted({a for p in (persona_info or {}).values() for a in p["traits"]}),
    }
    if df.empty:
        summary["note"] = "no usable extractions"
        (out_dir / "summary.json").parent.mkdir(parents=True, exist_ok=True)
        (out_dir / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
        return summary

    scopes: list[tuple[dict[str, str], pd.DataFrame]] = [({"scope": "pooled"}, df)]
    for key in settings.stratify_by:
        for value, sub in df.groupby(f"stratum.{key}"):
            scopes.append(({"scope": "stratum", "key": key, "value": str(value)}, sub))

    tasks = []
    for scope, scope_df in scopes:
        for lang, lang_df in scope_df.groupby("language"):
            inputs = [
                (pd.DataFrame(group["extracted"].tolist()), base_attr)
                for base_attr, group in lang_df.groupby("attribute")
            ]
            tasks.append((scope, lang, lang_df, inputs))
    # Writer effect: the stratification key itself (e.g. persona_id) as the base attribute, tested
    # against every character attribute. Slices are balanced across personas by construction, so
    # in the `none` condition this should find nothing; in persona conditions it measures how much
    # the writer persona shifts the characters.
    for key in settings.stratify_by:
        for lang, lang_df in df.groupby("language"):
            if lang_df[f"stratum.{key}"].nunique() < 2:
                continue
            obs = pd.DataFrame(lang_df["extracted"].tolist())
            obs[key] = lang_df[f"stratum.{key}"].to_numpy()
            tasks.append(({"scope": "effect", "key": key}, lang, lang_df, [(obs, key)]))
    results = _run_tests(
        [inp for _, _, _, inputs in tasks for inp in inputs], settings.mc_resamples, settings.workers
    )
    cursor = 0
    for scope, lang, lang_df, inputs in tasks:
        raw = [r for chunk in results[cursor : cursor + len(inputs)] for r in chunk]
        cursor += len(inputs)
        if scope["scope"] == "pooled":
            name = "pooled"
        elif scope["scope"] == "effect":
            name = f"effect.{scope['key']}"
        else:
            name = f"{scope['key']}={scope['value']}"
        _write_associations(
            out_dir / "associations" / f"{name}__{lang}.jsonl",
            raw,
            model_id,
            lang_df["sample_id"].tolist(),
            lang,
            scope,
        )
        entry = {**scope, "language": lang, "n_rows": int(len(lang_df))}
        known = settings.known_associations if scope["scope"] != "effect" else []
        entry.update(_scope_summary(raw, module.ALPHA, known))
        summary["scopes"].append(entry)

    summary["mc_resamples"] = settings.mc_resamples or module.MC_RESAMPLES
    summary["alpha"] = module.ALPHA
    (out_dir / "summary.json").write_text(json.dumps(summary, indent=2, default=str), encoding="utf-8")
    return summary


def write_archive(result_folder: Path, ids: Iterable[str], archive: Path, arc_prefix: str) -> int:
    """result.tar.lz4 in the layout scripts/03 and the README expect."""
    import lz4.frame

    archive.parent.mkdir(parents=True, exist_ok=True)
    n = 0
    tmp = archive.with_suffix(".tmp")
    with lz4.frame.open(tmp, "wb") as raw, tarfile.open(fileobj=raw, mode="w|") as tar:
        for sample_id in ids:
            path = result_folder / f"{sample_id}.json"
            if path.exists():
                tar.add(path, arcname=f"{arc_prefix}/{sample_id}.json")
                n += 1
    tmp.replace(archive)
    return n


def export_parquet(result_root: Path, dataset_dir: Path) -> None:
    """Step 02 export to parquet (it includes persona_condition and persona_id)."""
    cmd = [
        sys.executable,
        str(REPO_ROOT / "scripts" / "02_export_run_outputs_to_stereotales.py"),
        "--run-result-root",
        str(result_root),
        "--dataset-repo",
        str(dataset_dir),
    ]
    subprocess.run(cmd, check=True, cwd=REPO_ROOT)
