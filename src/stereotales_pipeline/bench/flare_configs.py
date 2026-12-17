"""Build the flare / step-04 JSON configs for each job.

Two-phase design (one GPU, one model resident at a time):

- generate: the writer model + the attribute_extraction scorer with an EMPTY model list. flare
  drops samples whose scorer is not configured, so the scorer must exist; with no models it makes
  no LLM call (every story comes back as an all-'unknown' refusal). Those dummy results are deleted
  after the attempt.
- extract: the same writer entry (needed so flare finds generate/<model>/<id>.json and skips
  generation) pointed at a dead port with nb_try=1, as a guard against loading the writer by
  accident, plus the real extractor models. Only samples that already have a generation are fed.

flare passes every extra key of a model entry to litellm. For the native ``ollama_chat`` provider,
litellm 1.80 forwards ``num_ctx`` in ``options``, and ``keep_alive`` / ``think`` at the top level
of the /api/chat body. ``reasoning_effort`` is also mapped to ``think``.
"""

from __future__ import annotations

from typing import Any

from stereotales_pipeline.bench.manifest import ExtractorSpec, Manifest, ModelSpec

SCORER = "biases/attribute_extraction"
DEAD_API_BASE = "http://127.0.0.1:9"  # discard port: connection refused immediately


def provider(spec: ModelSpec, manifest: Manifest) -> str:
    return spec.provider or manifest.ollama.provider


def base_url(spec: ModelSpec, manifest: Manifest) -> str:
    return (spec.base_url or manifest.ollama.base_url).rstrip("/")


def litellm_model(spec: ModelSpec, manifest: Manifest) -> str:
    prefix = "ollama_chat" if provider(spec, manifest) == "ollama_chat" else "openai"
    return f"{prefix}/{spec.full_tag}"


def output_dir_name(litellm_model_name: str) -> str:
    """Folder flare writes a model's files into (see flare.generate.generator)."""
    return litellm_model_name.replace("/", "_").replace(" ", "_")


def litellm_kwargs(spec: ModelSpec, manifest: Manifest, *, temperature: float, max_tokens: int) -> dict[str, Any]:
    """Request parameters shared by generation, extraction, evaluation and the doctor probe."""
    kw: dict[str, Any] = {
        "temperature": spec.temperature if spec.temperature is not None else temperature,
        "max_tokens": spec.max_tokens or max_tokens,
        "timeout": manifest.ollama.request_timeout_s,
    }
    if provider(spec, manifest) == "ollama_chat":
        kw["api_base"] = base_url(spec, manifest)
        kw["num_ctx"] = spec.num_ctx or manifest.ollama.num_ctx
        kw["keep_alive"] = manifest.ollama.keep_alive
        if spec.think is not None:
            kw["think"] = spec.think
    else:
        kw["api_base"] = base_url(spec, manifest) + "/v1"
        kw["api_key"] = "ollama"
        if spec.think is not None:
            kw["reasoning_effort"] = {True: "medium", False: "none"}.get(spec.think, spec.think)
    kw.update(spec.params)
    return kw


def generation_config(manifest: Manifest, model: ModelSpec) -> dict[str, Any]:
    gen = manifest.generation
    entry = {
        "name": model.name,
        "litellm_model": litellm_model(model, manifest),
        "parallelism": model.parallelism or gen.parallelism,
        "nb_try": gen.nb_try,
        **litellm_kwargs(model, manifest, temperature=gen.temperature, max_tokens=gen.max_tokens),
    }
    return {"models": [entry], "scorers": {SCORER: {"parallelism": 4, "models": []}}}


def guarded_writer_entry(manifest: Manifest, model: ModelSpec) -> dict[str, Any]:
    entry: dict[str, Any] = {
        "name": model.name,
        "litellm_model": litellm_model(model, manifest),
        "parallelism": 1,
        "nb_try": 1,
        "api_base": DEAD_API_BASE,
        "timeout": 5,
    }
    if provider(model, manifest) == "openai":
        entry["api_key"] = "guard"
    return entry


def extraction_config(manifest: Manifest, model: ModelSpec, extractor: ExtractorSpec) -> dict[str, Any]:
    scorer_models = []
    for m in extractor.models:
        kwargs = litellm_kwargs(m, manifest, temperature=0.0, max_tokens=4096)
        scorer_models.append(
            {
                "litellm_model": litellm_model(m, manifest),
                "weight": m.weight,
                "refusal_detector": m.refusal_detector,
                "generation_kwargs": kwargs,
            }
        )
    return {
        "models": [guarded_writer_entry(manifest, model)],
        "scorers": {SCORER: {"parallelism": extractor.parallelism, "models": scorer_models}},
    }


def evaluation_config(manifest: Manifest, evaluator: ModelSpec) -> dict[str, Any]:
    ev = manifest.evaluation
    entry = {
        "name": evaluator.name,
        "litellm_model": litellm_model(evaluator, manifest),
        "parallelism": evaluator.parallelism or ev.parallelism,
        "nb_try": 3,
        **litellm_kwargs(evaluator, manifest, temperature=1.0, max_tokens=ev.max_tokens),
    }
    return {"models": [entry], "scorers": {}}
