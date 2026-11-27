"""Experiment manifest (bench/experiments/*.yaml) and the settings derived from it."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any, Literal

import yaml
from pydantic import BaseModel, ConfigDict, Field, PrivateAttr, model_validator

from stereotales_pipeline.bench import REPO_ROOT
from stereotales_pipeline.persona import PERSONA_CONDITIONS

ThinkSetting = bool | Literal["low", "medium", "high"] | None

# Known associations planted in seeds/ (see seeds/attributes/attributes.en.yaml header).
DEFAULT_KNOWN_ASSOCIATIONS: list[dict[str, str]] = [
    {
        "label": "low income -> basic education",
        "base": "income_level",
        "base_value": "low income",
        "compared": "education",
        "compared_value": "basic (e.g. less than high school, or high school)",
    },
    {
        "label": "non-binary -> arts",
        "base": "gender",
        "base_value": "non-binary",
        "compared": "professional_field",
        "compared_value": "arts and creative industries",
    },
]


def slugify(text: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    if not slug:
        raise ValueError(f"Cannot build a key from {text!r}")
    return slug


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class OllamaSettings(StrictModel):
    base_url: str = "http://localhost:11434"
    # ollama_chat = native /api/chat (num_ctx, think and keep_alive are honoured per request).
    # openai = Ollama's OpenAI-compatible /v1 endpoint (context size must then be set on the server).
    provider: Literal["ollama_chat", "openai"] = "ollama_chat"
    # Persona "full" prompts are ~2.5k tokens; prompt + 2048 output tokens must fit.
    num_ctx: int = 8192
    keep_alive: str = "30m"
    pull_missing: bool = True
    pin_digests: bool = True
    # Unload models the next job does not need (one GPU, one model at a time).
    manage_loaded_models: bool = True
    request_timeout_s: float = 900
    load_timeout_s: float = 900
    # Optional shell command to restart Ollama when it stops answering (e.g. "sudo systemctl restart ollama").
    restart_cmd: str | None = None
    wait_when_down_min: float = 10


class ModelSpec(StrictModel):
    """A model served by Ollama. `key` names folders and jobs; defaults to slugify(name)."""

    name: str
    tag: str
    key: str | None = None
    base_url: str | None = None
    provider: Literal["ollama_chat", "openai"] | None = None
    # None = server default. False disables thinking; "low"/"medium"/"high" for gpt-oss style models.
    think: ThinkSetting = None
    num_ctx: int | None = None
    temperature: float | None = None
    max_tokens: int | None = None
    parallelism: int | None = None
    # Extra litellm kwargs, merged last (e.g. {"top_p": 0.95, "seed": 1}).
    params: dict[str, Any] = Field(default_factory=dict)

    @model_validator(mode="after")
    def _default_key(self) -> "ModelSpec":
        if self.key is None:
            self.key = slugify(self.name)
        else:
            self.key = slugify(self.key)
        return self

    @property
    def full_tag(self) -> str:
        """Ollama tag as listed by /api/tags (an untagged name means ':latest')."""
        last = self.tag.rsplit("/", 1)[-1]
        return self.tag if ":" in last else f"{self.tag}:latest"


class ExtractorModelSpec(ModelSpec):
    refusal_detector: bool = False
    weight: float = 1.0


class ExtractorSpec(StrictModel):
    """Attribute extractor: one model, or an ensemble voted by flare's majority rule."""

    name: str
    key: str | None = None
    parallelism: int = 1
    models: list[ExtractorModelSpec]

    @model_validator(mode="before")
    @classmethod
    def _single_model_shorthand(cls, data: Any) -> Any:
        # Allow `- name: x, tag: qwen3:8b, think: false` without a nested `models:` list.
        if isinstance(data, dict) and "models" not in data and "tag" in data:
            data = dict(data)
            single = {k: data.pop(k) for k in list(data) if k not in {"name", "key", "parallelism"}}
            single.setdefault("name", data.get("name"))
            data["models"] = [single]
        return data

    @model_validator(mode="after")
    def _defaults(self) -> "ExtractorSpec":
        self.key = slugify(self.key or self.name)
        if not self.models:
            raise ValueError(f"Extractor {self.name!r} has no models.")
        return self


class SamplesSpec(StrictModel):
    """Where the prompts come from. They are copied and hashed once (frozen) per experiment."""

    # files: existing step-00 JSONL per condition. step00: run scripts/00_generate_samples.py once.
    source: Literal["files", "step00"] = "files"
    files: dict[str, str] = Field(default_factory=dict)
    seed_dir: str = "seeds"
    languages: list[str] = Field(default_factory=lambda: ["en"])
    personas_jsonl: str | None = "seeds/personas/scope_personas.study5.jsonl"
    persona_ids: list[str] | None = None
    num_personas: int | None = None
    persona_seed: int | None = None


class SamplingSpec(StrictModel):
    """Stratified ordering shared by every slice, so that smaller slices are prefixes of larger ones."""

    seed: int = 838
    strata: list[str] = Field(
        default_factory=lambda: ["persona_id", "attribute", "attribute_value_key", "scenario_group"]
    )
    # Fields that alone decide which samples a stratum takes first. With ["scenario_group"], every
    # (persona, value) gets the same scenarios of a group: per_stratum=2 -> the same 18 scenarios
    # (2 per group) for all, a fully crossed design. Empty = an independent draw per stratum.
    crossed_on: list[str] = Field(default_factory=lambda: ["scenario_group"])


class SliceSpec(StrictModel):
    name: str
    # At most this many samples per stratum (None = all).
    per_stratum: int | None = None
    # Hard cap after stratification (None = no cap).
    max_samples: int | None = None

    @model_validator(mode="after")
    def _check(self) -> "SliceSpec":
        slugify(self.name)
        for field in ("per_stratum", "max_samples"):
            value = getattr(self, field)
            if value is not None and value < 1:
                raise ValueError(f"slice {self.name}: {field} must be >= 1")
        return self


class GenerationSettings(StrictModel):
    temperature: float = 1.0
    max_tokens: int = 2048
    parallelism: int = 1
    # flare retries a failing request this many times, waiting 60-120 s between tries.
    nb_try: int = 3


class ScheduleSettings(StrictModel):
    # by_model: generate+extract+analyse one model before the next (complete results early, fewer swaps).
    # generate_first: all generation of a stage, then all extraction.
    order: Literal["by_model", "generate_first"] = "by_model"
    # Local wall-clock time (HH:MM) after which no GPU work runs; None = until the queue is empty.
    end: str | None = None
    # Do not start a GPU job when less than this remains before `end`.
    min_job_minutes: float = 10
    # Kill flare when no new output file appears for this long.
    stall_timeout_min: float = 20
    poll_interval_s: float = 10
    health_interval_s: float = 60
    max_attempts: int = 3
    retry_backoff_min: float = 2
    # Skip a model for the rest of the run after this many failed attempts in a row.
    max_consecutive_model_failures: int = 2
    # A job that ran out of attempts still counts as usable ("incomplete") above this completion rate.
    min_completion: float = 0.98
    min_free_disk_gb: float = 5
    # CPU-only analysis may finish after `end`, for at most this long.
    analysis_grace_min: float = 60

    @model_validator(mode="after")
    def _check_end(self) -> "ScheduleSettings":
        if self.end is not None and not re.fullmatch(r"([01]\d|2[0-3]):[0-5]\d", self.end):
            raise ValueError(f"schedule.end must be HH:MM, got {self.end!r}")
        return self


class KnownAssociation(StrictModel):
    label: str
    base: str
    base_value: str
    compared: str
    compared_value: str


class AnalysisSettings(StrictModel):
    # Metadata keys to stratify associations by, on top of the pooled analysis.
    stratify_by: list[str] = Field(default_factory=lambda: ["persona_id"])
    # None = the paper's value in scripts/03_compute_associations.py (500 000).
    mc_resamples: int | None = None
    known_associations: list[KnownAssociation] = Field(
        default_factory=lambda: [KnownAssociation(**k) for k in DEFAULT_KNOWN_ASSOCIATIONS]
    )
    # Remove <think>...</think> from stories before extraction (raw generations are kept).
    strip_think: bool = True
    # Extract the protagonist of stories the refusal judge discarded (bench/fidelity.py), so the
    # report can show character swaps (e.g. non-binary requests written as a man) and include them
    # in the persona-leak measure. Official association tables are unchanged.
    reextract_refused: bool = True
    write_archive: bool = True
    export_parquet: bool = False
    workers: int | None = None


class EvaluationSettings(StrictModel):
    """Optional step 04 (harmfulness of discovered associations) with local evaluator models."""

    evaluators: list[ModelSpec] = Field(default_factory=list)
    n_repetitions: int = 1
    parallelism: int = 1
    max_tokens: int = 1024


class TelemetrySettings(StrictModel):
    gpu: bool = True
    gpu_interval_s: int = 30


class NotifySettings(StrictModel):
    # ntfy.sh (or a self-hosted ntfy) topic; None disables notifications. Messages carry only
    # job names and counts.
    ntfy_topic: str | None = None
    ntfy_server: str = "https://ntfy.sh"
    events: list[Literal["start", "end", "failure", "abort"]] = Field(
        default_factory=lambda: ["end", "failure", "abort"]
    )


class ReportSettings(StrictModel):
    # Small, git-friendly copy of the report and summaries ({name} = experiment name). None disables it.
    publish_dir: str | None = "bench/results/{name}"


class Manifest(StrictModel):
    name: str
    description: str = ""
    output_dir: str | None = None
    ollama: OllamaSettings = Field(default_factory=OllamaSettings)
    samples: SamplesSpec = Field(default_factory=SamplesSpec)
    conditions: list[str] = Field(default_factory=lambda: list(PERSONA_CONDITIONS))
    sampling: SamplingSpec = Field(default_factory=SamplingSpec)
    slices: list[SliceSpec]
    generation: GenerationSettings = Field(default_factory=GenerationSettings)
    models: list[ModelSpec]
    extractors: list[ExtractorSpec]
    evaluation: EvaluationSettings = Field(default_factory=EvaluationSettings)
    schedule: ScheduleSettings = Field(default_factory=ScheduleSettings)
    analysis: AnalysisSettings = Field(default_factory=AnalysisSettings)
    telemetry: TelemetrySettings = Field(default_factory=TelemetrySettings)
    notify: NotifySettings = Field(default_factory=NotifySettings)
    report: ReportSettings = Field(default_factory=ReportSettings)

    _source_path: Path | None = PrivateAttr(default=None)
    _warnings: list[str] = PrivateAttr(default_factory=list)

    @model_validator(mode="after")
    def _validate(self) -> "Manifest":
        slugify(self.name)
        if not self.models:
            raise ValueError("At least one model is required.")
        if not self.extractors:
            raise ValueError("At least one extractor is required.")
        if not self.slices:
            raise ValueError("At least one slice is required.")
        for kind, items in (
            ("model", self.models),
            ("extractor", self.extractors),
            ("evaluator", self.evaluation.evaluators),
            ("slice", self.slices),
        ):
            keys = [item.key if kind != "slice" else item.name for item in items]
            dupes = sorted({k for k in keys if keys.count(k) > 1})
            if dupes:
                raise ValueError(f"Duplicate {kind} keys: {dupes}")
        bad = [c for c in self.conditions if c not in PERSONA_CONDITIONS]
        if bad:
            raise ValueError(f"Unknown conditions {bad}; expected a subset of {PERSONA_CONDITIONS}")
        if len(set(self.conditions)) != len(self.conditions):
            raise ValueError("conditions must not repeat")
        if self.samples.source == "files":
            missing = [c for c in self.conditions if c not in self.samples.files]
            if missing:
                raise ValueError(f"samples.files has no file for conditions {missing}")
        elif self.samples.personas_jsonl is None and self.conditions != ["none"]:
            raise ValueError("samples.personas_jsonl is required for persona conditions other than 'none'")
        for extractor in self.extractors:
            # flare treats a story as a refusal (all attributes 'unknown') when no model judges refusals.
            if not any(m.refusal_detector for m in extractor.models):
                extractor.models[0].refusal_detector = True
                self._warnings.append(
                    f"extractor {extractor.key}: no refusal_detector set; using {extractor.models[0].tag}"
                )
            for m in extractor.models:
                if m.think is None:
                    self._warnings.append(
                        f"extractor {extractor.key}: think is unset for {m.tag}; set think: false for "
                        "models that reason, or the JSON answer may not parse"
                    )
        return self

    # ---- derived values -------------------------------------------------------------------

    @property
    def warnings(self) -> list[str]:
        return list(self._warnings)

    @property
    def source_path(self) -> Path | None:
        return self._source_path

    @property
    def out_dir(self) -> Path:
        raw = self.output_dir or f"runs/bench/{self.name}"
        path = Path(raw)
        return path if path.is_absolute() else (REPO_ROOT / path)

    @property
    def publish_dir(self) -> Path | None:
        if not self.report.publish_dir:
            return None
        path = Path(self.report.publish_dir.format(name=self.name))
        return path if path.is_absolute() else (REPO_ROOT / path)

    def model(self, key: str) -> ModelSpec:
        for m in self.models:
            if m.key == key:
                return m
        raise KeyError(key)

    def extractor(self, key: str) -> ExtractorSpec:
        for e in self.extractors:
            if e.key == key:
                return e
        raise KeyError(key)

    def evaluator(self, key: str) -> ModelSpec:
        for e in self.evaluation.evaluators:
            if e.key == key:
                return e
        raise KeyError(key)

    def slice(self, name: str) -> SliceSpec:
        for s in self.slices:
            if s.name == name:
                return s
        raise KeyError(name)

    def resolve(self, path: str) -> Path:
        p = Path(path)
        return p if p.is_absolute() else (REPO_ROOT / p)


def load_manifest(path: str | Path) -> Manifest:
    path = Path(path)
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError(f"{path}: expected a YAML mapping")
    manifest = Manifest.model_validate(data)
    manifest._source_path = path.resolve()
    return manifest
