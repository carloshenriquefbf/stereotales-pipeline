"""The overnight orchestrator: plan jobs, pick the next runnable one, run it under a watchdog.

Job kinds and their outputs (``<out>`` = manifest.out_dir):

- generate  -> <out>/gen/<model>/<condition>/generate/...            (flare, writer model only)
- extract   -> <out>/extract/<extractor>/<model>/<condition>/result/ (flare, extractor only)
- analyze   -> <out>/analysis/<extractor>/<model>/<condition>/<slice>/ (CPU, step 03 statistics)
- evaluate  -> <out>/step04/evaluations/<evaluator>/                 (step 04, optional)

Every slice of a (model, condition) shares one flare run folder, and slices are nested, so a
larger slice only generates what the smaller ones did not. Attempts keep their logs, configs,
GPU samples and flare error files under <out>/jobs/<job>/attempt-<n>/.
"""

from __future__ import annotations

import fcntl
import json
import logging
import os
import shutil
import signal
import subprocess
import sys
import time
import traceback
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Callable, Iterable

from stereotales_pipeline.bench import REPO_ROOT
from stereotales_pipeline.bench import analysis as analysis_mod
from stereotales_pipeline.bench.flare_configs import (
    base_url,
    evaluation_config,
    extraction_config,
    generation_config,
    litellm_model,
    output_dir_name,
)
from stereotales_pipeline.bench.fidelity import reextract_discarded
from stereotales_pipeline.bench.persona_traits import load_persona_traits
from stereotales_pipeline.bench.manifest import Manifest, ModelSpec
from stereotales_pipeline.bench.ollama import OllamaClient, OllamaError, model_facts
from stereotales_pipeline.bench.outputs import (
    count_files,
    existing_ids,
    extraction_metrics,
    generate_dir,
    generation_metrics,
    repair_json_files,
    result_dir,
    stage_generations,
)
from stereotales_pipeline.bench.samples import SliceData, build_slices, ensure_frozen, write_subset
from stereotales_pipeline.bench.state import USABLE, Job, JobSpec, State
from stereotales_pipeline.bench.telemetry import GpuSampler, environment_snapshot, notify

LOGGER = logging.getLogger(__name__)

KIND_ORDER = {"generate": 0, "extract": 1, "analyze": 2, "evaluate": 3}
# Used until a model has measured throughput. The 9B llama.cpp test runs took 18-22 s/sample for
# generation and extraction together; single-sample timings put extraction (judge + JSON, two calls)
# at 31-35 s and generation at 10-14 s. With parallelism 1 (the default) and the phases run one after
# the other:
DEFAULT_SECONDS_PER_SAMPLE = {"generate": 12.0, "extract": 33.0}


class ModelUnavailable(RuntimeError):
    pass


class OllamaDown(RuntimeError):
    pass


class LockedError(RuntimeError):
    pass


class IdentityMismatch(RuntimeError):
    """A run folder was produced by another model or other output-affecting parameters."""


OUTPUT_IRRELEVANT = {"timeout", "keep_alive", "api_base", "api_key", "parallelism", "nb_try", "name"}


def _identity(entries: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [{k: v for k, v in sorted(e.items()) if k not in OUTPUT_IRRELEVANT} for e in entries]


def ensure_identity(run_dir: Path, identity: Any) -> None:
    """Record what produces a run folder; refuse to mix outputs if it changed in place."""
    path = run_dir / "bench_identity.json"
    run_dir.mkdir(parents=True, exist_ok=True)
    if path.exists():
        recorded = json.loads(path.read_text(encoding="utf-8"))
        if recorded != json.loads(json.dumps(identity)):
            raise IdentityMismatch(
                f"{run_dir} was produced with {recorded}, the manifest now says {identity}. "
                "Give the model/extractor a new name (new folder) instead of editing it in place."
            )
    else:
        path.write_text(json.dumps(identity, indent=2), encoding="utf-8")


@dataclass
class AttemptResult:
    reason: str  # finished | crashed | stall | deadline | stopped | ollama_down
    returncode: int | None
    seconds: float
    log_tail: str = ""
    gpu: dict[str, Any] = field(default_factory=dict)


@dataclass
class Outcome:
    kind: str  # complete | interrupted | failed_attempt | progressed | fatal
    done: int = 0
    total: int | None = None
    error: str | None = None
    model_failure: bool = False
    # Only a few samples are missing (nearly_done: >= schedule.min_completion, or <= FEW_MISSING) and the process either ended cleanly
    # or stalled on them: the model works, some samples fail on their own (e.g. an extractor JSON cut at
    # max_tokens on every try; flare's 60-120 s waits between retries can outlast stall_timeout_min).
    # Such attempts must not make the run skip the model.
    model_healthy: bool = False


# ---- paths ------------------------------------------------------------------------------------


def gen_run_dir(manifest: Manifest, model: str, condition: str) -> Path:
    return manifest.out_dir / "gen" / model / condition


def extract_run_dir(manifest: Manifest, extractor: str, model: str, condition: str) -> Path:
    return manifest.out_dir / "extract" / extractor / model / condition


def analysis_dir(manifest: Manifest, extractor: str, model: str, condition: str, slice_name: str) -> Path:
    return manifest.out_dir / "analysis" / extractor / model / condition / slice_name


def step04_dir(manifest: Manifest) -> Path:
    return manifest.out_dir / "step04"


def job_dir(manifest: Manifest, job_id: str) -> Path:
    return manifest.out_dir / "jobs" / job_id.replace("/", "__")


# ---- planning ---------------------------------------------------------------------------------


def plan_jobs(manifest: Manifest, slices: dict[tuple[str, str], SliceData]) -> list[JobSpec]:
    by_model = manifest.schedule.order == "by_model"
    specs: list[JobSpec] = []

    def key(stage: int, kind: str, mi: int, ci: int, ei: int = 0, vi: int = 0) -> tuple:
        k = KIND_ORDER[kind]
        if kind == "evaluate":  # grouped by evaluator at the end of a stage (fewer model swaps)
            return (stage, 1, vi, mi, ei, ci, k)
        if by_model:
            return (stage, 0, mi, k, ei, ci, vi)
        return (stage, 0, k, mi, ei, ci, vi)

    for si, sl in enumerate(manifest.slices):
        for mi, model in enumerate(manifest.models):
            for ci, cond in enumerate(manifest.conditions):
                total = len(slices[(sl.name, cond)])
                gen_id = f"generate/{model.key}/{cond}/{sl.name}"
                specs.append(
                    JobSpec(gen_id, "generate", model.key, cond, sl.name, sort_key=key(si, "generate", mi, ci), total=total)
                )
                for ei, ex in enumerate(manifest.extractors):
                    ext_id = f"extract/{ex.key}/{model.key}/{cond}/{sl.name}"
                    ana_id = f"analyze/{ex.key}/{model.key}/{cond}/{sl.name}"
                    specs.append(
                        JobSpec(ext_id, "extract", model.key, cond, sl.name, extractor=ex.key,
                                sort_key=key(si, "extract", mi, ci, ei), deps=(gen_id,), total=total)
                    )
                    specs.append(
                        JobSpec(ana_id, "analyze", model.key, cond, sl.name, extractor=ex.key,
                                sort_key=key(si, "analyze", mi, ci, ei), deps=(ext_id,), total=total)
                    )
                    for vi, ev in enumerate(manifest.evaluation.evaluators):
                        specs.append(
                            JobSpec(f"evaluate/{ev.key}/{ex.key}/{model.key}/{cond}/{sl.name}", "evaluate",
                                    model.key, cond, sl.name, extractor=ex.key, evaluator=ev.key,
                                    sort_key=key(si, "evaluate", mi, ci, ei, vi), deps=(ana_id,))
                        )
    return specs


def parse_until(spec: str | None, now: datetime | None = None) -> float | None:
    """'07:00' (next occurrence), '90m' / '8h' (from now) or an ISO datetime -> epoch seconds."""
    if not spec:
        return None
    now = now or datetime.now()
    spec = spec.strip()
    if spec[-1:] in ("m", "h") and spec[:-1].replace(".", "", 1).isdigit():
        minutes = float(spec[:-1]) * (60 if spec[-1] == "h" else 1)
        return (now + timedelta(minutes=minutes)).timestamp()
    if len(spec) == 5 and spec[2] == ":":
        target = now.replace(hour=int(spec[:2]), minute=int(spec[3:]), second=0, microsecond=0)
        if target <= now:
            target += timedelta(days=1)
        return target.timestamp()
    return datetime.fromisoformat(spec).timestamp()


def nearly_done(done: int, total: int | None, min_completion: float) -> bool:
    """Only a few samples are missing: done/total >= min_completion, or at most FEW_MISSING missing out of at
    least 90%. The absolute rule is for small slices, where min_completion allows no miss at all (smoke has
    24 samples: one sample whose JSON the extractor always cuts gives 23/24 = 96%; seen on 14/12/2026, when
    that made the run skip the extractor for every remaining job)."""
    if not total:
        return False
    return done / total >= min_completion or (total - done <= FEW_MISSING and done / total >= 0.9)


FEW_MISSING = 2


def passed_over(order: Iterable[str], missing: set[str]) -> set[str]:
    """The missing ids that come before the last id already done in `order` (ids not missing count as done).
    flare works through the samples in order, so an earlier attempt reached these and could not finish them:
    sent first again, their retries can outlast stall_timeout_min before any new sample is written (seen on
    11/12/2026 after a crash: Granite `full` resumed on the 4 samples its previous attempt had given up on)."""
    pending: set[str] = set()
    out: set[str] = set()
    for sid in order:
        if sid in missing:
            pending.add(sid)
        else:
            out |= pending
            pending = set()
    return out


# ---- orchestrator -----------------------------------------------------------------------------


class RunLock:
    def __init__(self, path: Path):
        self.path = path
        self._fh = None

    def __enter__(self) -> "RunLock":
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._fh = self.path.open("w")
        try:
            fcntl.flock(self._fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as e:
            raise LockedError(f"Another bench run holds {self.path}") from e
        self._fh.write(str(os.getpid()))
        self._fh.flush()
        return self

    def __exit__(self, *exc: Any) -> None:
        if self._fh:
            fcntl.flock(self._fh, fcntl.LOCK_UN)
            self._fh.close()


class Orchestrator:
    def __init__(
        self,
        manifest: Manifest,
        *,
        until: str | None = None,
        max_jobs: int | None = None,
        kinds: Iterable[str] | None = None,
        models: Iterable[str] | None = None,
        reslice: bool = False,
    ):
        self.m = manifest
        self.out = manifest.out_dir
        self.until = until
        self.max_jobs = max_jobs
        self.kinds = set(kinds) if kinds else None
        self.only_models = set(models) if models else None
        self.reslice = reslice
        self.state: State | None = None
        self.run_id = datetime.now().strftime("%Y%m%d-%H%M%S")
        self.deadline: float | None = None
        self.slices: dict[tuple[str, str], SliceData] = {}
        self.planned: list[str] = []
        self._stop = False
        self.aborted: str | None = None
        self.model_failures: dict[str, int] = {}
        self.skipped_models: set[str] = set()
        self.jobs_run = 0

    # ---- helpers --------------------------------------------------------------------------

    def log_event(self, job_id: str | None, level: str, message: str) -> None:
        getattr(LOGGER, level if level in ("info", "warning", "error") else "info")(
            "%s%s", f"[{job_id}] " if job_id else "", message
        )
        if self.state:
            self.state.event(self.run_id, job_id, level, message)

    def notify(self, event: str, title: str, message: str) -> None:
        if event in self.m.notify.events:
            notify(self.m.notify.ntfy_server, self.m.notify.ntfy_topic, title, message)

    def stop_requested(self) -> bool:
        if (self.out / "STOP").exists():
            self._stop = True
        return self._stop

    def _handle_signal(self, signum: int, _frame: Any) -> None:
        LOGGER.warning("Signal %s received: stopping after the current attempt is killed", signum)
        self._stop = True

    def gpu_closed(self, now: float) -> bool:
        return self.deadline is not None and now >= self.deadline - 60 * self.m.schedule.min_job_minutes

    def analysis_closed(self, now: float) -> bool:
        return self.deadline is not None and now >= self.deadline + 60 * self.m.schedule.analysis_grace_min

    def specs_for(self, job: Job) -> list[ModelSpec]:
        if job.kind == "generate":
            return [self.m.model(job.model)]
        if job.kind == "extract":
            return list(self.m.extractor(job.extractor).models)
        if job.kind == "evaluate":
            return [self.m.evaluator(job.evaluator)]
        return []

    def model_ids(self, job: Job) -> set[str]:
        return {f"{base_url(s, self.m)}|{s.full_tag}" for s in self.specs_for(job)}

    # ---- main loop ------------------------------------------------------------------------

    def run(self) -> int:
        self.out.mkdir(parents=True, exist_ok=True)
        with RunLock(self.out / ".lock"):
            if (self.out / "STOP").exists():
                LOGGER.info("Removing a STOP file left by a previous run")
                (self.out / "STOP").unlink()
            old = {s: signal.signal(s, self._handle_signal) for s in (signal.SIGINT, signal.SIGTERM)}
            try:
                return self._run_locked()
            finally:
                for s, handler in old.items():
                    signal.signal(s, handler)

    def _run_locked(self) -> int:
        self.state = State(self.out / "state.sqlite")
        for warning in self.m.warnings:
            LOGGER.warning("manifest: %s", warning)
        self.deadline = parse_until(self.until or self.m.schedule.end)
        frozen = ensure_frozen(self.m)
        self.slices = build_slices(self.m, frozen, reslice=self.reslice)
        specs = plan_jobs(self.m, self.slices)
        self.state.sync_jobs(specs)
        self.planned = [s.id for s in specs]
        recovered = self.state.recover_running()
        if recovered:
            LOGGER.warning("Recovered %d job(s) left running by a previous process", len(recovered))

        versions = {}
        for url in sorted({base_url(s, self.m) for s in self._all_specs()}):
            try:
                versions[url] = OllamaClient(url).version()
            except OllamaError as e:
                versions[url] = f"unreachable: {e}"
        env = environment_snapshot(versions)
        (self.out / "env").mkdir(exist_ok=True)
        (self.out / "env" / f"{self.run_id}.json").write_text(json.dumps(env, indent=2), encoding="utf-8")
        self.state.start_run(self.run_id, self.deadline, env)
        deadline_txt = datetime.fromtimestamp(self.deadline).isoformat(timespec="minutes") if self.deadline else "none"
        self.log_event(None, "info", f"run {self.run_id} started; deadline {deadline_txt}")
        self.notify("start", f"bench {self.m.name}", f"run {self.run_id} started, deadline {deadline_txt}")

        status = "finished"
        try:
            while True:
                if self.stop_requested():
                    status = "stopped"
                    break
                if self.aborted:
                    status = "aborted"
                    break
                if self.max_jobs is not None and self.jobs_run >= self.max_jobs:
                    break
                free_gb = shutil.disk_usage(self.out).free / 2**30
                if free_gb < self.m.schedule.min_free_disk_gb:
                    self.aborted = f"only {free_gb:.1f} GiB free on {self.out}"
                    self.log_event(None, "error", self.aborted)
                    status = "aborted"
                    break
                job, wait_until = self.next_job()
                if job is None:
                    if wait_until is None:
                        break
                    self._sleep_until(wait_until)
                    continue
                self.execute(job)
                self.jobs_run += 1
        finally:
            from stereotales_pipeline.bench.report import write_reports

            summary = self.run_summary(status)
            self.state.end_run(self.run_id, status, summary)
            try:
                write_reports(self.m, self.state, self.slices, run_id=self.run_id)
            except Exception:  # noqa: BLE001 - a report bug must not hide the run's outcome
                LOGGER.exception("Report generation failed")
            event = "abort" if status == "aborted" else "end"
            self.notify(event, f"bench {self.m.name}: {status}", self._summary_line(summary))
            self.log_event(None, "info", f"run {self.run_id} {status}: {self._summary_line(summary)}")
            self.state.close()
        return 0 if status in ("finished", "stopped") else 2

    def _all_specs(self) -> list[ModelSpec]:
        specs: list[ModelSpec] = list(self.m.models)
        for ex in self.m.extractors:
            specs += ex.models
        return specs + list(self.m.evaluation.evaluators)

    def _sleep_until(self, ts: float) -> None:
        while time.time() < ts and not self.stop_requested():
            time.sleep(min(5.0, max(0.1, ts - time.time())))

    def next_job(self) -> tuple[Job | None, float | None]:
        """The first runnable job by sort key, or (None, time to wake up for a backed-off job)."""
        jobs = self.state.jobs(self.planned)
        by_id = {j.id: j for j in jobs}
        now = time.time()
        wake: float | None = None
        for job in jobs:
            if job.status != "pending":
                continue
            if self.kinds and job.kind not in self.kinds:
                continue
            if self.only_models and job.model not in self.only_models:
                continue
            if any(by_id.get(d) is None or by_id[d].status not in USABLE for d in job.deps):
                continue
            if job.is_gpu:
                if self.gpu_closed(now) or self.model_ids(job) & self.skipped_models:
                    continue
            elif self.analysis_closed(now):
                continue
            if job.not_before and job.not_before > now:
                if not job.is_gpu or self.deadline is None or job.not_before < self.deadline:
                    wake = job.not_before if wake is None else min(wake, job.not_before)
                continue
            return job, None
        return None, wake

    # ---- execution ------------------------------------------------------------------------

    def execute(self, job: Job) -> None:
        state = self.state
        state.update_job(job.id, status="running", started_at=job.started_at or time.time(), last_error=None)
        self.log_event(job.id, "info", f"start (attempt {job.attempts + 1}, {job.done}/{job.total or '?'} done)")
        t0 = time.time()
        try:
            runner = {
                "generate": self.run_generate,
                "extract": self.run_extract,
                "analyze": self.run_analyze,
                "evaluate": self.run_evaluate,
            }[job.kind]
            outcome = runner(job)
        except ModelUnavailable as e:
            outcome = Outcome("failed_attempt", error=str(e), model_failure=True)
        except IdentityMismatch as e:
            outcome = Outcome("fatal", error=str(e))  # retrying cannot help
        except OllamaDown as e:
            self.aborted = str(e)
            outcome = Outcome("interrupted", error=str(e))
        except Exception as e:  # noqa: BLE001 - one broken job must not end the night
            outcome = Outcome("failed_attempt", error=f"{e}\n{traceback.format_exc()[-3000:]}")
        self.finish(job, outcome, time.time() - t0)

    def finish(self, job: Job, outcome: Outcome, seconds: float) -> None:
        state = self.state
        current = state.job(job.id)
        fields: dict[str, Any] = {"seconds": current.seconds + seconds, "last_error": outcome.error}
        if outcome.total is not None:
            fields["total"] = outcome.total
        if outcome.done:
            fields["done"] = outcome.done
        sched = self.m.schedule
        if outcome.kind == "complete":
            fields.update(status="done", finished_at=time.time(), not_before=None)
        elif outcome.kind == "fatal":
            fields.update(status="failed", finished_at=time.time())
            self.notify("failure", f"bench {self.m.name}: job failed", f"{job.id}: {str(outcome.error)[:300]}")
        elif outcome.kind in ("interrupted", "progressed"):
            delay = 0 if outcome.kind == "interrupted" else 60
            fields.update(status="pending", not_before=time.time() + delay)
        else:
            attempts = current.attempts + 1
            fields["attempts"] = attempts
            total = outcome.total if outcome.total is not None else current.total
            done = outcome.done or current.done
            if attempts >= sched.max_attempts:
                if nearly_done(done, total, sched.min_completion):
                    fields.update(status="incomplete", finished_at=time.time())
                else:
                    fields.update(status="failed", finished_at=time.time())
                    self.notify("failure", f"bench {self.m.name}: job failed", f"{job.id}: {str(outcome.error)[:300]}")
            else:
                fields.update(status="pending", not_before=time.time() + 60 * sched.retry_backoff_min * attempts)
        state.update_job(job.id, **fields)
        level = "info" if outcome.kind in ("complete", "interrupted", "progressed") else "warning"
        msg = f"{outcome.kind} -> {fields['status']} ({outcome.done}/{outcome.total if outcome.total is not None else '?'}) in {seconds / 60:.1f} min"
        if outcome.error:
            msg += f": {outcome.error.splitlines()[0][:300]}"
        self.log_event(job.id, level, msg)

        if job.is_gpu:
            for mid in self.model_ids(job):
                if outcome.kind == "failed_attempt" and not outcome.model_healthy:
                    self.model_failures[mid] = self.model_failures.get(mid, 0) + 1
                    if self.model_failures[mid] >= sched.max_consecutive_model_failures:
                        if mid not in self.skipped_models:
                            self.skipped_models.add(mid)
                            self.log_event(job.id, "error", f"skipping {mid} for the rest of this run")
                elif outcome.kind in ("complete", "progressed") or outcome.model_healthy:
                    self.model_failures[mid] = 0

    # ---- models ---------------------------------------------------------------------------

    def ensure_up(self, client: OllamaClient) -> None:
        if client.healthy():
            return
        cfg = self.m.ollama
        self.log_event(None, "warning", f"Ollama at {client.base_url} is not answering")
        if cfg.restart_cmd:
            self.log_event(None, "warning", f"running restart_cmd: {cfg.restart_cmd}")
            subprocess.run(cfg.restart_cmd, shell=True, check=False, timeout=300)
        deadline = time.time() + 60 * cfg.wait_when_down_min
        while time.time() < deadline and not self.stop_requested():
            time.sleep(15)
            if client.healthy():
                self.log_event(None, "info", f"Ollama at {client.base_url} is back")
                return
        raise OllamaDown(f"Ollama at {client.base_url} down for {cfg.wait_when_down_min} min")

    def prepare_models(self, job: Job, specs: list[ModelSpec]) -> dict[str, Any]:
        """Pull if needed, check digests, unload other models, load these. Returns load facts."""
        cfg = self.m.ollama
        facts: dict[str, Any] = {}
        groups: dict[str, list[ModelSpec]] = {}
        for s in specs:
            groups.setdefault(base_url(s, self.m), []).append(s)
        for url, group in groups.items():
            client = OllamaClient(url)
            self.ensure_up(client)
            for spec in group:
                tag = spec.full_tag
                try:
                    entry = client.find(tag)
                    if entry is None:
                        if not cfg.pull_missing:
                            raise ModelUnavailable(f"{tag} is not installed on {url} (pull_missing is off)")
                        self.log_event(job.id, "info", f"pulling {tag} on {url}")
                        client.pull(tag)
                        entry = client.find(tag)
                        if entry is None:
                            raise ModelUnavailable(f"{tag} still missing on {url} after pull")
                    try:
                        show = client.show(tag)
                    except OllamaError:
                        show = None
                except OllamaError as e:
                    raise ModelUnavailable(str(e)) from e
                info = model_facts(entry, show)
                pin_key = f"{url}|{tag}"
                pinned = self.state.pinned_model(pin_key)
                digest = info.get("digest")
                if pinned and pinned.get("digest") and digest and pinned["digest"] != digest:
                    message = f"{tag} digest changed on {url}: {pinned['digest'][:12]} -> {digest[:12]}"
                    if cfg.pin_digests:
                        raise ModelUnavailable(message + " (pin_digests is on; re-pull the pinned version or start a new experiment)")
                    self.log_event(job.id, "warning", message)
                if not pinned or (pinned.get("digest") != digest and not cfg.pin_digests):
                    self.state.pin_model(pin_key, tag, url, digest, info)
                facts[tag] = {"digest": digest, "quantization": info.get("quantization"), "max_context": info.get("max_context")}
            try:
                if cfg.manage_loaded_models:
                    wanted = {s.full_tag for s in group}
                    for loaded in client.ps():
                        name = loaded.get("name") or loaded.get("model")
                        if name and name not in wanted:
                            self.log_event(job.id, "info", f"unloading {name} from {url}")
                            client.unload(name)
                for spec in group:
                    t0 = time.time()
                    client.load(spec.full_tag, cfg.keep_alive, timeout=cfg.load_timeout_s)
                    facts[spec.full_tag]["load_s"] = round(time.time() - t0, 1)
                for loaded in client.ps():
                    name = loaded.get("name") or loaded.get("model")
                    if name in facts and loaded.get("size"):
                        vram = loaded.get("size_vram") or 0
                        facts[name]["size_bytes"] = loaded["size"]
                        facts[name]["gpu_fraction"] = round(vram / loaded["size"], 3)
                        if vram < loaded["size"]:
                            self.log_event(
                                job.id,
                                "warning",
                                f"{name} only {100 * vram / loaded['size']:.0f}% in VRAM (CPU offload is slow)",
                            )
            except OllamaError as e:
                if not client.healthy():
                    self.ensure_up(client)
                raise ModelUnavailable(f"loading on {url} failed: {e}") from e
        return facts

    # ---- process watchdog ---------------------------------------------------------------

    def run_process(
        self,
        job: Job,
        cmd: list[str],
        attempt_dir: Path,
        progress: Callable[[], int],
        health_urls: list[str],
    ) -> AttemptResult:
        sched = self.m.schedule
        log_path = attempt_dir / "process.log"
        env = os.environ.copy()
        env.setdefault("LITELLM_LOCAL_MODEL_COST_MAP", "True")  # no network fetch at litellm import
        env.setdefault("PYTHONUNBUFFERED", "1")
        start = time.time()
        last_value = progress()
        last_change = start
        last_health = start
        down_since: float | None = None
        reason = "finished"
        clients = [OllamaClient(u) for u in health_urls]
        with GpuSampler(attempt_dir / "gpu.csv", self.m.telemetry.gpu_interval_s, self.m.telemetry.gpu) as gpu, \
                log_path.open("w", encoding="utf-8") as log:
            proc = subprocess.Popen(
                cmd, cwd=REPO_ROOT, stdout=log, stderr=subprocess.STDOUT, env=env, start_new_session=True
            )
            while True:
                try:
                    rc = proc.wait(timeout=sched.poll_interval_s)
                    reason = "finished" if rc == 0 else "crashed"
                    break
                except subprocess.TimeoutExpired:
                    pass
                now = time.time()
                value = progress()
                if value != last_value:
                    last_value, last_change = value, now
                    self.state.update_job(job.id, done=value)
                if self.stop_requested():
                    reason = "stopped"
                elif job.is_gpu and self.deadline is not None and now >= self.deadline:
                    reason = "deadline"
                elif now - last_change > 60 * sched.stall_timeout_min:
                    reason = "stall"
                elif clients and now - last_health >= sched.health_interval_s:
                    last_health = now
                    if all(c.healthy() for c in clients):
                        down_since = None
                    else:
                        down_since = down_since or now
                        if now - down_since >= 2 * sched.health_interval_s:
                            reason = "ollama_down"
                if reason != "finished":
                    self.log_event(job.id, "warning", f"killing the process: {reason}")
                    _kill_group(proc)
                    break
            gpu_summary = gpu.summary()
        return AttemptResult(reason, proc.returncode, time.time() - start, _tail(log_path), gpu_summary)

    def _attempt_dir(self, job: Job) -> Path:
        base = job_dir(self.m, job.id)
        n = 1
        while (base / f"attempt-{n}").exists():
            n += 1
        path = base / f"attempt-{n}"
        path.mkdir(parents=True)
        return path

    def _flare_cmd(self, config_path: Path, sample_dir: Path, run_dir: Path) -> list[str]:
        flare_bin = os.environ.get("FLARE_BIN")
        base = [flare_bin] if flare_bin else [sys.executable, "-m", "flare.main"]
        return base + [
            "--config-path",
            str(config_path),
            "--sample-path",
            str(sample_dir),
            "--run-path",
            str(run_dir.parent),
            "--name",
            run_dir.name,
        ]

    def _outcome_from_attempt(
        self, attempt: AttemptResult, done_before: int, done_after: int, total: int
    ) -> Outcome:
        if done_after >= total:
            return Outcome("complete", done_after, total)
        if attempt.reason in ("deadline", "stopped"):
            return Outcome("interrupted", done_after, total, error=f"interrupted ({attempt.reason})")
        error = f"{attempt.reason} (rc={attempt.returncode}), {done_after}/{total} done\n{attempt.log_tail}"
        if attempt.reason == "ollama_down":
            for url in self._health_urls_for_failure():
                self.ensure_up(OllamaClient(url))  # raises OllamaDown -> run aborts
        if attempt.reason != "finished" and done_after > done_before:
            # Made progress before dying: retry soon without spending an attempt.
            return Outcome("progressed", done_after, total, error=error)
        # A stall here made no progress (else "progressed" above) and Ollama was up (else "ollama_down").
        healthy = (
            ((attempt.reason == "finished" and attempt.returncode == 0) or attempt.reason == "stall")
            and nearly_done(done_after, total, self.m.schedule.min_completion)
        )
        return Outcome("failed_attempt", done_after, total, error=error, model_healthy=healthy)

    def _settled_in_smaller_slices(self, job: Job) -> set[str]:
        """Sample ids of the smaller slices whose job of the same kind, model, condition and extractor already
        ran to the end. A sample of theirs that is still missing failed every try there (e.g. an extractor JSON
        cut at max_tokens). Slices are prefixes of one order, so flare would retry those samples first, and its
        60-120 s waits between tries can outlast stall_timeout_min before any new sample is written: the
        watchdog then counts a model failure and skips the extractor. Sent last, they stall only at the end,
        above min_completion, where a stall is sample-level. See also passed_over (same job, earlier attempt)."""
        names = [s.name for s in self.m.slices]
        prefix = job.id.rsplit("/", 1)[0]
        settled: set[str] = set()
        for name in names[: names.index(job.slice)]:
            try:
                prior = self.state.job(f"{prefix}/{name}")
            except KeyError:
                continue
            if prior.status in USABLE and (name, job.condition) in self.slices:
                settled.update(self.slices[(name, job.condition)].ids)
        return settled

    def _health_urls_for_failure(self) -> list[str]:
        return sorted({base_url(s, self.m) for s in self._all_specs()})

    # ---- job kinds ------------------------------------------------------------------------

    def run_generate(self, job: Job) -> Outcome:
        model = self.m.model(job.model)
        sl = self.slices[(job.slice, job.condition)]
        run_dir = gen_run_dir(self.m, model.key, job.condition)
        ensure_identity(run_dir, _identity(generation_config(self.m, model)["models"]))
        lm = litellm_model(model, self.m)
        folder = generate_dir(run_dir, output_dir_name(lm))
        repair_json_files(run_dir / "generate")
        ids = set(sl.ids)
        done_before = len(existing_ids(folder, ids))
        total = len(sl)
        attempt: AttemptResult | None = None
        facts: dict[str, Any] = {}
        if done_before < total:
            facts = self.prepare_models(job, [model])
            attempt_dir = self._attempt_dir(job)
            config_path = attempt_dir / "flare_config.json"
            config_path.write_text(json.dumps(generation_config(self.m, model), indent=2), encoding="utf-8")
            attempt = self.run_process(
                job,
                self._flare_cmd(config_path, sl.dir, run_dir),
                attempt_dir,
                lambda: len(existing_ids(folder, ids)),
                [base_url(model, self.m)],
            )
            self._keep_flare_errors(run_dir, attempt_dir)
            shutil.rmtree(run_dir / "result", ignore_errors=True)  # dummy scorer output (see flare_configs)
            repair_json_files(run_dir / "generate")
        done_after = len(existing_ids(folder, ids))
        num_ctx = (model.num_ctx or self.m.ollama.num_ctx) if (model.provider or self.m.ollama.provider) == "ollama_chat" else None
        metrics: dict[str, Any] = {
            "qc": generation_metrics(folder, sl.ids, model.max_tokens or self.m.generation.max_tokens, num_ctx),
            "models": facts or None,
        }
        if attempt is not None:
            metrics["last_attempt"] = {"reason": attempt.reason, "seconds": round(attempt.seconds), "gpu": attempt.gpu}
            self.state.record_throughput(model.key, "generate", done_after - done_before, attempt.seconds)
        self.state.merge_metrics(job.id, metrics)
        if attempt is None:
            return Outcome("complete", done_after, total)
        return self._outcome_from_attempt(attempt, done_before, done_after, total)

    def run_extract(self, job: Job) -> Outcome:
        model = self.m.model(job.model)
        extractor = self.m.extractor(job.extractor)
        sl = self.slices[(job.slice, job.condition)]
        lm_dir = output_dir_name(litellm_model(model, self.m))
        gen_folder = generate_dir(gen_run_dir(self.m, model.key, job.condition), lm_dir)
        run_dir = extract_run_dir(self.m, extractor.key, model.key, job.condition)
        scorer = extraction_config(self.m, model, extractor)["scorers"]["biases/attribute_extraction"]["models"]
        ensure_identity(
            run_dir,
            {"writer": _identity(generation_config(self.m, model)["models"]),
             "extractor": [{**_identity([m])[0], "generation_kwargs": _identity([m["generation_kwargs"]])[0]} for m in scorer],
             "strip_think": self.m.analysis.strip_think},
        )
        res_folder = result_dir(run_dir, lm_dir)
        repair_json_files(run_dir)
        available = existing_ids(gen_folder, sl.ids)
        staged = stage_generations(
            gen_folder, generate_dir(run_dir, lm_dir), sorted(available), self.m.analysis.strip_think, res_folder
        )
        target = set(available)
        total = len(target)
        done_before = len(existing_ids(res_folder, target))
        self.state.update_job(job.id, total=total, done=done_before)
        attempt: AttemptResult | None = None
        facts: dict[str, Any] = {}
        if done_before < total:
            facts = self.prepare_models(job, list(extractor.models))
            attempt_dir = self._attempt_dir(job)
            missing = target - existing_ids(res_folder, target)
            sample_dir = attempt_dir / "samples"
            failed_before = (missing & self._settled_in_smaller_slices(job)) | passed_over(
                [i for i in sl.ids if i in target], missing
            )
            if failed_before:
                self.log_event(
                    job.id, "info", f"{len(failed_before)} sample(s) that an earlier attempt or slice could not extract go last"
                )
            write_subset(sl.jsonl, missing, sample_dir, last=failed_before)
            config_path = attempt_dir / "flare_config.json"
            config_path.write_text(json.dumps(extraction_config(self.m, model, extractor), indent=2), encoding="utf-8")
            attempt = self.run_process(
                job,
                self._flare_cmd(config_path, sample_dir, run_dir),
                attempt_dir,
                lambda: len(existing_ids(res_folder, target)),
                sorted({base_url(s, self.m) for s in extractor.models}),
            )
            guard_hits = self._keep_flare_errors(run_dir, attempt_dir)
            if guard_hits:
                self.log_event(job.id, "warning", f"{guard_hits} sample(s) reached the writer guard (no generation file)")
            shutil.rmtree(sample_dir, ignore_errors=True)
            repair_json_files(run_dir / "result")
        done_after = len(existing_ids(res_folder, target))
        reextract: dict[str, Any] | None = None
        if self.m.analysis.reextract_refused and done_after:
            reextract = self._reextract(job, extractor, run_dir, lm_dir, sorted(target), loaded=bool(facts))
        metrics: dict[str, Any] = {
            "qc": extraction_metrics(res_folder, sorted(target)),
            "staging": staged,
            "models": facts or None,
            "refused_reextract": reextract,
        }
        if attempt is not None:
            metrics["last_attempt"] = {"reason": attempt.reason, "seconds": round(attempt.seconds), "gpu": attempt.gpu}
            self.state.record_throughput(extractor.key, "extract", done_after - done_before, attempt.seconds)
        self.state.merge_metrics(job.id, metrics)
        if attempt is None:
            return Outcome("complete", done_after, total)
        return self._outcome_from_attempt(attempt, done_before, done_after, total)

    def _reextract(self, job: Job, extractor, run_dir: Path, lm_dir: str, ids: list[str], loaded: bool) -> dict[str, Any]:
        """Protagonist of the stories the refusal judge discarded (fidelity.py), in a watched subprocess."""
        kwargs = dict(
            ids=ids,
            generate_folder=generate_dir(run_dir, lm_dir),
            result_folder=result_dir(run_dir, lm_dir),
            out_folder=run_dir / "refused_reextract",
        )
        pending = reextract_discarded(self.m, extractor, pending_only=True, **kwargs)
        if not pending["pending"] or self.m.source_path is None:
            return pending
        if self.stop_requested() or (self.deadline is not None and time.time() >= self.deadline):
            return pending
        try:
            if not loaded:
                self.prepare_models(job, list(extractor.models))
        except (ModelUnavailable, OllamaDown) as e:
            self.log_event(job.id, "warning", f"re-extraction of discarded stories skipped: {e}")
            return pending
        attempt_dir = job_dir(self.m, job.id) / f"reextract-{datetime.now().strftime('%Y%m%d-%H%M%S')}"
        attempt_dir.mkdir(parents=True)
        ids_file = attempt_dir / "ids.txt"
        ids_file.write_text("\n".join(ids) + "\n", encoding="utf-8")
        cmd = [
            sys.executable, "-m", "stereotales_pipeline.bench.fidelity",
            "--manifest", str(self.m.source_path),
            "--extractor", extractor.key,
            "--ids-file", str(ids_file),
            "--generate-folder", str(kwargs["generate_folder"]),
            "--result-folder", str(kwargs["result_folder"]),
            "--out-folder", str(kwargs["out_folder"]),
        ]
        attempt = self.run_process(
            job, cmd, attempt_dir, lambda: count_files(kwargs["out_folder"]),
            sorted({base_url(s, self.m) for s in extractor.models}),
        )
        after = reextract_discarded(self.m, extractor, pending_only=True, **kwargs)
        after["reason"] = attempt.reason
        self.log_event(job.id, "info", f"re-extracted discarded stories: {after}")
        return after

    def run_analyze(self, job: Job) -> Outcome:
        model = self.m.model(job.model)
        extractor = self.m.extractor(job.extractor)
        sl = self.slices[(job.slice, job.condition)]
        lm_dir = output_dir_name(litellm_model(model, self.m))
        run_dir = extract_run_dir(self.m, extractor.key, model.key, job.condition)
        res_folder = result_dir(run_dir, lm_dir)
        ids = [i for i in sl.ids if (res_folder / f"{i}.json").exists()]
        out_dir = analysis_dir(self.m, extractor.key, model.key, job.condition, job.slice)
        if out_dir.exists():
            shutil.rmtree(out_dir)
        out_dir.mkdir(parents=True)
        summary = analysis_mod.analyze_cell(
            result_folder=res_folder,
            ids=ids,
            out_dir=out_dir,
            model_id=model.key,
            settings=self.m.analysis,
            reextract_folder=run_dir / "refused_reextract",
            persona_info=self._persona_info(),
        )
        if self.m.analysis.write_archive:
            analysis_mod.write_archive(
                res_folder, ids, out_dir / "result.tar.lz4", f"result/{lm_dir}/biases/story_generation"
            )
        if self.m.analysis.export_parquet:
            analysis_mod.export_parquet(run_dir / "result", out_dir / "dataset")
        pooled = [s for s in summary.get("scopes", []) if s.get("scope") == "pooled"]
        self.state.merge_metrics(
            job.id,
            {
                "rows": summary.get("n_rows"),
                "significant_pairs": sum(len(s["pairs"]) for s in pooled),
                "known": {k["label"]: k["status"] for s in pooled for k in s["known"]},
            },
        )
        return Outcome("complete", len(ids), len(sl))

    def _persona_info(self) -> dict[str, dict[str, Any]]:
        path = self.m.samples.personas_jsonl
        return load_persona_traits(self.m.resolve(path)) if path else {}

    def run_evaluate(self, job: Job) -> Outcome:
        evaluator = self.m.evaluator(job.evaluator)
        a_dir = analysis_dir(self.m, job.extractor, job.model, job.condition, job.slice)
        files = sorted((a_dir / "associations").glob("pooled__*.jsonl"))
        if not files:
            return Outcome("complete", 0, 0, error="no pooled associations to evaluate")
        facts = self.prepare_models(job, [evaluator])
        attempt_dir = self._attempt_dir(job)
        config_path = attempt_dir / "eval_config.json"
        config_path.write_text(json.dumps(evaluation_config(self.m, evaluator), indent=2), encoding="utf-8")
        eval_root = step04_dir(self.m)
        eval_folder = eval_root / "evaluations" / litellm_model(evaluator, self.m).replace("/", "_").replace(" ", "_")
        seconds = 0.0
        for assoc in files:
            cmd = [
                sys.executable,
                str(REPO_ROOT / "scripts" / "04_evaluate_associations.py"),
                str(config_path),
                "--run-dir",
                str(eval_root),
                "--associations-file",
                str(assoc),
                "-n",
                str(self.m.evaluation.n_repetitions),
            ]
            attempt = self.run_process(job, cmd, attempt_dir, lambda: count_files(eval_folder), [base_url(evaluator, self.m)])
            seconds += attempt.seconds
            if attempt.reason != "finished":
                self.state.merge_metrics(job.id, {"models": facts, "last_attempt": {"reason": attempt.reason}})
                if attempt.reason in ("deadline", "stopped"):
                    return Outcome("interrupted", error=attempt.reason)
                return Outcome("failed_attempt", error=f"{attempt.reason}\n{attempt.log_tail}")
        self.state.merge_metrics(job.id, {"models": facts, "evaluations": count_files(eval_folder), "seconds": round(seconds)})
        return Outcome("complete")

    def _keep_flare_errors(self, run_dir: Path, attempt_dir: Path) -> int:
        """flare deletes <run>/error at start; keep a copy per attempt."""
        errors = run_dir / "error"
        if not errors.exists():
            return 0
        n = count_files(errors)
        shutil.copytree(errors, attempt_dir / "flare_errors", dirs_exist_ok=True)
        return n

    # ---- summaries ------------------------------------------------------------------------

    def run_summary(self, status: str) -> dict[str, Any]:
        jobs = self.state.jobs(self.planned) if self.planned else []
        counts: dict[str, int] = {}
        for j in jobs:
            counts[j.status] = counts.get(j.status, 0) + 1
        return {
            "status": status,
            "aborted": self.aborted,
            "jobs_run": self.jobs_run,
            "job_status": counts,
            "skipped_models": sorted(self.skipped_models),
        }

    @staticmethod
    def _summary_line(summary: dict[str, Any]) -> str:
        counts = ", ".join(f"{k}={v}" for k, v in sorted(summary.get("job_status", {}).items()))
        line = f"{summary.get('jobs_run', 0)} job(s) run; {counts}"
        if summary.get("aborted"):
            line += f"; aborted: {summary['aborted']}"
        return line


def _kill_group(proc: subprocess.Popen) -> None:
    for sig, wait in ((signal.SIGINT, 20), (signal.SIGTERM, 10), (signal.SIGKILL, 10)):
        try:
            os.killpg(proc.pid, sig)
        except ProcessLookupError:
            return
        try:
            proc.wait(timeout=wait)
            return
        except subprocess.TimeoutExpired:
            continue


def _tail(path: Path, lines: int = 25) -> str:
    try:
        content = path.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return ""
    return "\n".join(content[-lines:])
