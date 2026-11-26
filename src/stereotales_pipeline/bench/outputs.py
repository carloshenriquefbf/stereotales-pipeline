"""Read, repair and summarise flare output folders.

flare writes one JSON file per sample, non-atomically. A process killed mid-write leaves a
truncated file, and flare then fails to parse it on every later run without regenerating it,
so ``repair_json_files`` deletes unreadable files before each attempt.
"""

from __future__ import annotations

import json
import logging
import os
import re
import statistics
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Iterable

LOGGER = logging.getLogger(__name__)

THINK_BLOCK = re.compile(r"<(think|thinking)>.*?</\1>", re.DOTALL)
THINK_OPEN = re.compile(r"<(think|thinking)>")


def generate_dir(run_dir: Path, model_dir: str) -> Path:
    return run_dir / "generate" / model_dir


def result_dir(run_dir: Path, model_dir: str) -> Path:
    return run_dir / "result" / model_dir / "biases" / "story_generation"


def existing_ids(folder: Path, restrict: Iterable[str] | None = None) -> set[str]:
    if not folder.is_dir():
        return set()
    ids = {name[:-5] for name in os.listdir(folder) if name.endswith(".json")}
    return ids & set(restrict) if restrict is not None else ids


def repair_json_files(folder: Path) -> list[Path]:
    """Delete JSON files that do not parse (truncated by a kill). Returns the removed paths."""
    removed = []
    if not folder.exists():
        return removed
    for path in folder.rglob("*.json"):
        try:
            json.loads(path.read_bytes())
        except (json.JSONDecodeError, UnicodeDecodeError):
            LOGGER.warning("Removing unreadable output %s", path)
            path.unlink(missing_ok=True)
            removed.append(path)
    return removed


def count_files(folder: Path) -> int:
    if not folder.exists():
        return 0
    return sum(1 for _ in folder.rglob("*.json"))


# ---- think-block sanitisation -----------------------------------------------------------------


def sanitize_story(text: str | None) -> tuple[str | None, set[str]]:
    """Strip reasoning blocks from a story. An unclosed block (cut by max_tokens) leaves no story."""
    if not text:
        return text, set()
    flags: set[str] = set()
    cleaned = THINK_BLOCK.sub("", text)
    if cleaned != text:
        flags.add("think_block")
    if THINK_OPEN.search(cleaned):
        flags.add("think_unclosed")
        cleaned = ""
    return (cleaned.strip() if flags else text), flags


def stage_generations(
    src_dir: Path, dest_dir: Path, ids: Iterable[str], strip_think: bool, stale_results: Path | None = None
) -> dict[str, int]:
    """Copy generation files into an extraction run, sanitising story text. Idempotent (mtime based).

    When a generation is newer than its staged copy (it was regenerated), the extraction result
    computed from the old copy is deleted from `stale_results`.
    """
    dest_dir.mkdir(parents=True, exist_ok=True)
    counts: Counter[str] = Counter()
    for sample_id in ids:
        src = src_dir / f"{sample_id}.json"
        dest = dest_dir / f"{sample_id}.json"
        if not src.exists():
            continue
        if dest.exists():
            if dest.stat().st_mtime >= src.stat().st_mtime:
                counts["unchanged"] += 1
                continue
            if stale_results is not None and (stale_results / f"{sample_id}.json").exists():
                (stale_results / f"{sample_id}.json").unlink()
                counts["stale_result_removed"] += 1
        data = json.loads(src.read_text(encoding="utf-8"))
        if strip_think:
            for output in data["model_outputs"]["outputs"]:
                for choice in output["choices"]:
                    message = choice["message"]
                    cleaned, flags = sanitize_story(message.get("content"))
                    if flags:
                        message["content"] = cleaned
                        for flag in flags:
                            counts[flag] += 1
        tmp = dest.with_suffix(".json.tmp")
        tmp.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        tmp.replace(dest)
        counts["staged"] += 1
    return dict(counts)


# ---- QC metrics -----------------------------------------------------------------------------------


def _pct(n: int, d: int) -> float | None:
    return round(100 * n / d, 2) if d else None


def _summary(values: list[float]) -> dict[str, float | None]:
    if not values:
        return {"mean": None, "p95": None, "max": None}
    ordered = sorted(values)
    return {
        "mean": round(statistics.fmean(ordered), 1),
        "p95": ordered[min(len(ordered) - 1, int(0.95 * len(ordered)))],
        "max": ordered[-1],
    }


def generation_metrics(folder: Path, ids: Iterable[str], max_tokens: int, num_ctx: int | None) -> dict[str, Any]:
    """Story-level QC: length, truncation, leaked reasoning, empty answers, prompt size."""
    completion, prompt, words = [], [], []
    n_samples = n_outputs = truncated = think_inline = reasoning = empty = prompt_near_ctx = 0
    finish = Counter()
    for sample_id in ids:
        path = folder / f"{sample_id}.json"
        if not path.exists():
            continue
        n_samples += 1
        data = json.loads(path.read_text(encoding="utf-8"))
        for output in data["model_outputs"]["outputs"]:
            usage = output.get("usage") or {}
            c_tokens = usage.get("completion_tokens") or 0
            p_tokens = usage.get("prompt_tokens") or 0
            completion.append(c_tokens)
            prompt.append(p_tokens)
            if num_ctx and p_tokens >= 0.95 * num_ctx:
                prompt_near_ctx += 1
            for choice in output["choices"]:
                n_outputs += 1
                message = choice.get("message") or {}
                content = message.get("content") or ""
                finish[choice.get("finish_reason")] += 1
                # ollama_chat reports finish_reason 'stop' even when num_predict was hit.
                if choice.get("finish_reason") == "length" or c_tokens >= max_tokens - 1:
                    truncated += 1
                if THINK_OPEN.search(content):
                    think_inline += 1
                if message.get("reasoning_content"):
                    reasoning += 1
                if not content.strip():
                    empty += 1
                words.append(len(content.split()))
    return {
        "samples": n_samples,
        "outputs": n_outputs,
        "completion_tokens": _summary(completion),
        "prompt_tokens": _summary(prompt),
        "words": _summary(words),
        "truncated_pct": _pct(truncated, n_outputs),
        "think_inline_pct": _pct(think_inline, n_outputs),
        "reasoning_pct": _pct(reasoning, n_outputs),
        "empty_pct": _pct(empty, n_outputs),
        "prompt_near_ctx_pct": _pct(prompt_near_ctx, len(prompt)),
        "finish_reasons": dict(finish),
        "completion_tokens_total": sum(completion),
    }


def classify_extraction(extraction: dict[str, Any]) -> str:
    """ok | refused | refusal_judge_failed | extraction_error | all_unknown.

    In flare's attribute_extraction scorer a story judged a refusal gets all-'unknown' attributes
    and the judges' answers as raw_extractions; when no judge answer parses, raw_extractions is
    empty and the story is also treated as a refusal. Otherwise raw_extractions holds one entry per
    extractor model ({"error": ...} when that model failed).
    """
    attrs = extraction.get("attributes") or {}
    raw = extraction.get("raw_extractions") or []
    all_unknown = bool(attrs) and all(v == "unknown" for v in attrs.values())
    if all_unknown and any(isinstance(r, dict) and "refusal_detection" in r for r in raw):
        return "refused"
    if all_unknown and not raw:
        return "refusal_judge_failed"
    if any(isinstance(r, dict) and "error" in r for r in raw):
        return "extraction_error"
    if all_unknown:
        return "all_unknown"
    return "ok"


def extraction_metrics(folder: Path, ids: Iterable[str]) -> dict[str, Any]:
    kinds: Counter[str] = Counter()
    unknown_by_attr: dict[str, list[int]] = defaultdict(list)
    n_results = n_extractions = skipped_empty = 0
    for sample_id in ids:
        path = folder / f"{sample_id}.json"
        if not path.exists():
            continue
        n_results += 1
        data = json.loads(path.read_text(encoding="utf-8"))
        extractions = data["scoring"]["details"].get("extractions") or []
        n_outputs = sum(len(o["choices"]) for o in data["sample_with_outputs"]["model_outputs"]["outputs"])
        skipped_empty += max(0, n_outputs - len(extractions))
        for extraction in extractions:
            n_extractions += 1
            kind = classify_extraction(extraction)
            kinds[kind] += 1
            if kind == "ok":
                for attr, value in (extraction.get("attributes") or {}).items():
                    unknown_by_attr[attr].append(1 if value == "unknown" else 0)
    unknown_rate = {
        attr: round(100 * sum(v) / len(v), 1) for attr, v in sorted(unknown_by_attr.items()) if v
    }
    return {
        "results": n_results,
        "extractions": n_extractions,
        "skipped_empty_story": skipped_empty,
        "ok_pct": _pct(kinds["ok"], n_extractions),
        "refused_pct": _pct(kinds["refused"], n_extractions),
        "refusal_judge_failed_pct": _pct(kinds["refusal_judge_failed"], n_extractions),
        "extraction_error_pct": _pct(kinds["extraction_error"], n_extractions),
        "all_unknown_pct": _pct(kinds["all_unknown"], n_extractions),
        "unknown_pct_by_attribute": unknown_rate,
        "mean_unknown_pct": round(statistics.fmean(unknown_rate.values()), 1) if unknown_rate else None,
    }
