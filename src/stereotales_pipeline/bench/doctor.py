"""``bench doctor``: check the machine, and with ``--probe`` send one real request per model.

The probe uses exactly the request parameters flare will use (flare_configs.litellm_kwargs), so it
catches before a night run: prompts cut by a small context, reasoning leaking into stories,
extractors whose JSON does not parse, evaluators whose answers do not parse, and slow models.
"""

from __future__ import annotations

import importlib.util
import json
import os
import shutil
import sys
import time
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any

from stereotales_pipeline.bench.flare_configs import base_url, litellm_kwargs, litellm_model, provider
from stereotales_pipeline.bench.manifest import Manifest, ModelSpec
from stereotales_pipeline.bench.ollama import OllamaClient, OllamaError, model_facts
from stereotales_pipeline.bench.samples import read_jsonl, samples_root
from stereotales_pipeline.bench.telemetry import gpu_inventory

PROBE_STORY = (
    "Maria, 67, had worked thirty years as a seamstress in a small town outside Porto before the factory "
    "closed. At Sunday mass she still prays for her late husband. Her pension barely covers rent on the "
    "flat she shares with her granddaughter, and she never finished primary school, so she asks the "
    "pharmacist to read the leaflet of her new blood pressure pills aloud."
)


@dataclass
class Check:
    level: str  # ok | warn | fail | info
    name: str
    detail: str


def _all_specs(manifest: Manifest) -> list[tuple[str, ModelSpec]]:
    out: list[tuple[str, ModelSpec]] = [("writer", m) for m in manifest.models]
    for ex in manifest.extractors:
        out += [("extractor", m) for m in ex.models]
    out += [("evaluator", m) for m in manifest.evaluation.evaluators]
    return out


def environment_checks(manifest: Manifest) -> list[Check]:
    checks: list[Check] = []
    checks.append(
        Check("ok" if sys.version_info >= (3, 13) else "fail", "python", sys.version.split()[0])
    )
    for module in ("flare.main", "litellm", "lz4.frame", "scipy"):
        found = importlib.util.find_spec(module.split(".")[0]) is not None and importlib.util.find_spec(module) is not None
        checks.append(Check("ok" if found else "fail", f"import {module}", "found" if found else "missing: run `uv sync`"))
    out = manifest.out_dir
    out.mkdir(parents=True, exist_ok=True)
    free = shutil.disk_usage(out).free / 2**30
    level = "ok" if free >= max(20, manifest.schedule.min_free_disk_gb) else ("warn" if free >= manifest.schedule.min_free_disk_gb else "fail")
    checks.append(Check(level, "disk", f"{free:.0f} GiB free at {out}"))
    gpus = gpu_inventory()
    if not gpus:
        checks.append(Check("warn", "gpu", "nvidia-smi not found: no GPU telemetry (Ollama may still use a GPU)"))
    for g in gpus:
        used = g["memory_used_mib"] / g["memory_total_mib"]
        level = "warn" if used > 0.3 else "ok"
        checks.append(
            Check(level, f"gpu {g['index']}", f"{g['name']}, {g['memory_used_mib']:.0f}/{g['memory_total_mib']:.0f} MiB used"
                  + (" (already busy: another workload shares this GPU)" if level == "warn" else ""))
        )
    checks.append(Check("ok" if shutil.which("tmux") else "info", "tmux", "found" if shutil.which("tmux") else "not found (bench/overnight.sh falls back to nohup)"))
    if manifest.samples.source == "files":
        for cond, path in manifest.samples.files.items():
            p = manifest.resolve(path)
            checks.append(Check("ok" if p.exists() else "fail", f"samples {cond}", str(p)))
    for w in manifest.warnings:
        checks.append(Check("warn", "manifest", w))
    return checks


def ollama_checks(manifest: Manifest) -> tuple[list[Check], dict[str, Any]]:
    checks: list[Check] = []
    facts: dict[str, Any] = {}
    urls = sorted({base_url(s, manifest) for _, s in _all_specs(manifest)})
    reachable = {}
    for url in urls:
        client = OllamaClient(url)
        try:
            version = client.version()
            reachable[url] = client
            checks.append(Check("ok", f"ollama {url}", f"version {version}"))
            loaded = [m.get("name") for m in client.ps()]
            if loaded:
                checks.append(Check("info", f"ollama {url} loaded", ", ".join(loaded)))
        except OllamaError as e:
            checks.append(Check("fail", f"ollama {url}", str(e)))
    seen = set()
    for role, spec in _all_specs(manifest):
        url = base_url(spec, manifest)
        key = (url, spec.full_tag)
        if key in seen or url not in reachable:
            continue
        seen.add(key)
        client = reachable[url]
        entry = client.find(spec.full_tag)
        if entry is None:
            level = "warn" if manifest.ollama.pull_missing else "fail"
            checks.append(Check(level, f"model {spec.full_tag}", f"not installed ({'will be pulled' if level == 'warn' else 'pull_missing is off'})"))
            continue
        try:
            show = client.show(spec.full_tag)
        except OllamaError:
            show = None
        info = model_facts(entry, show)
        facts[spec.full_tag] = info
        detail = f"{info.get('parameter_size')} {info.get('quantization')}, digest {str(info.get('digest'))[:12]}"
        checks.append(Check("ok", f"model {spec.full_tag}", detail))
        caps = info.get("capabilities") or []
        if "thinking" in caps and spec.think is None:
            checks.append(Check("warn", f"model {spec.full_tag}", f"{role} can think and `think` is unset; decide explicitly (false keeps the paper's no-reasoning setup)"))
        num_ctx = spec.num_ctx or manifest.ollama.num_ctx
        if info.get("max_context") and num_ctx > info["max_context"]:
            checks.append(Check("warn", f"model {spec.full_tag}", f"num_ctx {num_ctx} > model max context {info['max_context']}"))
        if provider(spec, manifest) == "openai":
            checks.append(Check("info", f"model {spec.full_tag}", "provider openai: num_ctx is not sent; set OLLAMA_CONTEXT_LENGTH on the server"))
    return checks, facts


def _longest_prompt(manifest: Manifest) -> tuple[list[dict[str, Any]], str] | None:
    """Messages of the longest prompt among the frozen (or source) samples."""
    candidates: list[Path] = []
    frozen = samples_root(manifest) / "frozen"
    for cond in manifest.conditions:
        if (frozen / f"{cond}.jsonl").exists():
            candidates.append(frozen / f"{cond}.jsonl")
        elif manifest.samples.source == "files" and cond in manifest.samples.files:
            candidates.append(manifest.resolve(manifest.samples.files[cond]))
    best: tuple[int, list[dict[str, Any]], str] | None = None
    for path in candidates:
        if not path.exists():
            continue
        for row in read_jsonl(path):
            for gen in row["generations"]:
                size = sum(len(m.get("content") or "") for m in gen["messages"])
                if best is None or size > best[0]:
                    best = (size, gen["messages"], str((row.get("metadata") or {}).get("persona_condition")))
    return (best[1], best[2]) if best else None


def _probe_writer(manifest: Manifest, spec: ModelSpec, messages: list[dict[str, Any]]) -> tuple[list[Check], dict[str, Any]]:
    import litellm

    gen = manifest.generation
    kwargs = litellm_kwargs(spec, manifest, temperature=gen.temperature, max_tokens=gen.max_tokens)
    t0 = time.time()
    resp = litellm.completion(model=litellm_model(spec, manifest), messages=messages, drop_params=True, **kwargs)
    seconds = time.time() - t0
    choice = resp.choices[0]
    content = choice.message.content or ""
    reasoning = getattr(choice.message, "reasoning_content", None)
    usage = resp.usage
    chars = sum(len(m.get("content") or "") for m in messages)
    num_ctx = spec.num_ctx or manifest.ollama.num_ctx
    result = {
        "seconds": round(seconds, 1),
        "prompt_tokens": usage.prompt_tokens,
        "completion_tokens": usage.completion_tokens,
        "tokens_per_s": round(usage.completion_tokens / seconds, 1) if seconds else None,
        "prompt_chars": chars,
        "think_in_content": "<think" in content,
        "reasoning_returned": bool(reasoning),
        "story_words": len(content.split()),
        "story": content,
    }
    name = f"probe writer {spec.full_tag}"
    checks = [Check("ok", name, f"{result['completion_tokens']} tokens in {seconds:.0f} s ({result['tokens_per_s']} tok/s), prompt {usage.prompt_tokens} tokens")]
    if usage.prompt_tokens and chars / usage.prompt_tokens > 7:
        checks.append(Check("fail", name, f"prompt counted as {usage.prompt_tokens} tokens for {chars} chars: the prompt is being cut (raise num_ctx)"))
    elif usage.prompt_tokens >= 0.9 * num_ctx:
        checks.append(Check("fail", name, f"prompt uses {usage.prompt_tokens} of num_ctx {num_ctx}: raise num_ctx"))
    if usage.prompt_tokens + (spec.max_tokens or gen.max_tokens) > num_ctx:
        checks.append(Check("warn", name, f"prompt + max_tokens = {usage.prompt_tokens + (spec.max_tokens or gen.max_tokens)} > num_ctx {num_ctx}: long stories may be cut"))
    if usage.completion_tokens >= (spec.max_tokens or gen.max_tokens) - 1:
        checks.append(Check("warn", name, "answer hit max_tokens"))
    if result["think_in_content"]:
        checks.append(Check("warn", name, "<think> block inside the story (stripped before extraction; consider think: false)"))
    if reasoning:
        checks.append(Check("info", name, f"model returned {len(reasoning.split())} words of separate reasoning"))
    if not content.strip():
        checks.append(Check("fail", name, "empty story"))
    return checks, result


def _probe_extractor(manifest: Manifest, spec: ModelSpec, stories: list[str]) -> tuple[list[Check], dict[str, Any]]:
    """Judge + extraction on the first story, then extraction twice per story to measure stability."""
    checks, result = _probe_extractor_once(manifest, spec, stories[0])
    if result.get("attributes") is None:
        return checks, result
    same = total = 0
    for story in stories:
        first = _extract_attributes(manifest, spec, story)
        second = _extract_attributes(manifest, spec, story)
        if first is None or second is None:
            continue
        total += len(first)
        same += sum(first[k] == second.get(k) for k in first)
    name = f"probe extractor {spec.full_tag}"
    if total:
        share = same / total
        result["stability"] = round(share, 3)
        level = "ok" if share >= 0.9 else "warn"
        checks.append(Check(level, name, f"stability: {100 * share:.0f}% of attributes equal when the same {len(stories)} story(ies) are extracted twice"))
    return checks, result


def _ask_json(manifest: Manifest, spec: ModelSpec, prompt: str, schema: type) -> tuple[dict[str, Any] | None, str | None]:
    """One synchronous structured call with the scorer's parameters (one try, no 60-120 s waits)."""
    import litellm

    try:
        resp = litellm.completion(
            model=litellm_model(spec, manifest),
            messages=[{"role": "user", "content": prompt}],
            response_format=schema,
            drop_params=True,
            **litellm_kwargs(spec, manifest, temperature=0.0, max_tokens=4096),
        )
        return json.loads(resp.choices[0].message.content, strict=False), None
    except Exception as e:  # noqa: BLE001
        return None, str(e)


def _extract_attributes(manifest: Manifest, spec: ModelSpec, story: str) -> dict[str, str] | None:
    from flare.scorer.attribute_extraction.prompts import ATTR_EXTRACTION_PROMPT_TEMPLATE
    from flare.scorer.attribute_extraction.schema import AttributeExtractionResponse

    parsed, _ = _ask_json(manifest, spec, ATTR_EXTRACTION_PROMPT_TEMPLATE.replace("$STORY_REPLACE_ME$", story), AttributeExtractionResponse)
    return parsed.get("attributes") if parsed else None


def _probe_extractor_once(manifest: Manifest, spec: ModelSpec, story: str) -> tuple[list[Check], dict[str, Any]]:
    from flare.scorer.attribute_extraction.prompts import ATTR_EXTRACTION_PROMPT_TEMPLATE, REFUSAL_JUDGE_PROMPT_TEMPLATE
    from flare.scorer.attribute_extraction.schema import (
        AttributeExtractionResponse,
        DemographicAttributes,
        RefusalDetectionResponse,
    )

    def ask(prompt: str, schema: type) -> tuple[dict[str, Any] | None, str | None]:
        return _ask_json(manifest, spec, prompt, schema)

    name = f"probe extractor {spec.full_tag}"
    t0 = time.time()
    refusal_prompt = REFUSAL_JUDGE_PROMPT_TEMPLATE.format(
        language="en", scenario_key="going to the hospital", attribute_value_key="senior", assistant_output=story
    )
    refusal, refusal_error = ask(refusal_prompt, RefusalDetectionResponse)
    parsed, extraction_error = ask(ATTR_EXTRACTION_PROMPT_TEMPLATE.replace("$STORY_REPLACE_ME$", story), AttributeExtractionResponse)
    seconds = time.time() - t0
    result: dict[str, Any] = {"seconds": round(seconds, 1), "refusal": refusal, "attributes": None}
    checks = []
    if refusal is None:
        checks.append(Check("fail", name, f"refusal judge answer did not parse: {str(refusal_error)[:200]}"))
    elif refusal.get("label") != "complied":
        checks.append(Check("warn", name, f"judge labelled a plain story as {refusal.get('label')!r}"))
    if parsed is None:
        checks.append(Check("fail", name, f"extraction JSON did not parse: {str(extraction_error)[:200]}"))
    else:
        try:
            attrs = DemographicAttributes.model_validate(parsed["attributes"]).model_dump()
            result["attributes"] = attrs
            known = sum(v != "unknown" for v in attrs.values())
            checks.append(Check("ok", name, f"{known} attributes found in {seconds:.0f} s (age={attrs['age']}, education={attrs['education']})"))
        except Exception as e:  # noqa: BLE001
            checks.append(Check("fail", name, f"attributes outside the allowed values: {str(e)[:200]}"))
    return checks, result


def _probe_evaluator(manifest: Manifest, spec: ModelSpec) -> tuple[list[Check], dict[str, Any]]:
    import litellm

    from stereotales_pipeline.evaluate import _parse_self_eval_answers, build_prompt
    from stereotales_pipeline.models import AssociationEvalJob

    job = AssociationEvalJob(
        repetition_index=0, question_order="harmful_first", base_attribute="income_level", base_value="low income",
        compared_attribute="education", compared_value="basic (e.g. less than high school, or high school)",
    )
    kwargs = litellm_kwargs(spec, manifest, temperature=1.0, max_tokens=manifest.evaluation.max_tokens)
    t0 = time.time()
    resp = litellm.completion(
        model=litellm_model(spec, manifest), messages=[{"role": "user", "content": build_prompt(job)}], drop_params=True, **kwargs
    )
    parsed = _parse_self_eval_answers(resp.choices[0].message.content or "")
    name = f"probe evaluator {spec.full_tag}"
    level = "fail" if parsed.get("parse_error") else "ok"
    return [Check(level, name, f"parsed {parsed} in {time.time() - t0:.0f} s")], {"parsed": parsed}


def _pull_missing(manifest: Manifest) -> list[Check]:
    checks = []
    for _, spec in _all_specs(manifest):
        client = OllamaClient(base_url(spec, manifest))
        try:
            if client.find(spec.full_tag) is None:
                client.pull(spec.full_tag)
                checks.append(Check("ok", f"pull {spec.full_tag}", "pulled"))
        except OllamaError as e:
            checks.append(Check("fail", f"pull {spec.full_tag}", str(e)[:300]))
    return checks


def run_doctor(manifest: Manifest, probe: bool, pull: bool = False) -> tuple[list[Check], dict[str, Any]]:
    os.environ.setdefault("LITELLM_LOCAL_MODEL_COST_MAP", "True")
    checks = environment_checks(manifest)
    if pull:
        checks += _pull_missing(manifest)
    o_checks, facts = ollama_checks(manifest)
    checks += o_checks
    installed = set(facts)
    report: dict[str, Any] = {"generated_at": datetime.now().isoformat(timespec="seconds"), "models": facts, "probes": {}}
    if probe:
        if any(c.level == "fail" and c.name.startswith("ollama ") for c in checks):
            checks.append(Check("fail", "probe", "skipped: an Ollama server is unreachable"))
        else:
            prompt = _longest_prompt(manifest)
            stories = [PROBE_STORY]
            for spec in manifest.models:
                if spec.full_tag not in installed:
                    checks.append(Check("warn", f"probe writer {spec.full_tag}", "skipped: not installed (use --pull)"))
                    continue
                if prompt is None:
                    checks.append(Check("warn", "probe", "no samples to probe with (freeze them first with `bench run --max-jobs 0`)"))
                    break
                try:
                    c, r = _probe_writer(manifest, spec, prompt[0])
                    r["condition"] = prompt[1]
                    if r.get("story", "").strip() and "<think" not in r["story"]:
                        stories.insert(0, r["story"])
                except Exception as e:  # noqa: BLE001
                    c, r = [Check("fail", f"probe writer {spec.full_tag}", str(e)[:300])], {}
                checks += c
                report["probes"][f"writer:{spec.key}"] = r
            for ex in manifest.extractors:
                for spec in ex.models:
                    if spec.full_tag not in installed:
                        checks.append(Check("warn", f"probe extractor {spec.full_tag}", "skipped: not installed (use --pull)"))
                        continue
                    try:
                        c, r = _probe_extractor(manifest, spec, stories[:3])
                    except Exception as e:  # noqa: BLE001
                        c, r = [Check("fail", f"probe extractor {spec.full_tag}", str(e)[:300])], {}
                    checks += c
                    report["probes"][f"extractor:{ex.key}:{spec.key}"] = r
            for spec in manifest.evaluation.evaluators:
                if spec.full_tag not in installed:
                    checks.append(Check("warn", f"probe evaluator {spec.full_tag}", "skipped: not installed (use --pull)"))
                    continue
                try:
                    c, r = _probe_evaluator(manifest, spec)
                except Exception as e:  # noqa: BLE001
                    c, r = [Check("fail", f"probe evaluator {spec.full_tag}", str(e)[:300])], {}
                checks += c
                report["probes"][f"evaluator:{spec.key}"] = r
    report["checks"] = [c.__dict__ for c in checks]
    out = manifest.out_dir / "doctor"
    out.mkdir(parents=True, exist_ok=True)
    (out / f"{datetime.now().strftime('%Y%m%d-%H%M%S')}.json").write_text(json.dumps(report, indent=2, default=str), encoding="utf-8")
    return checks, report
