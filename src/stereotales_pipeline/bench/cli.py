"""Command line for the bench: ``uv run python scripts/bench.py <command> <manifest> ...``."""

from __future__ import annotations

import argparse
import logging
import sys
from datetime import datetime
from pathlib import Path

from stereotales_pipeline.bench.manifest import load_manifest

LOGGER = logging.getLogger("bench")


def _setup_logging(out_dir: Path | None, verbose: bool) -> None:
    handlers: list[logging.Handler] = [logging.StreamHandler(sys.stderr)]
    if out_dir is not None:
        out_dir.mkdir(parents=True, exist_ok=True)
        handlers.append(logging.FileHandler(out_dir / "orchestrator.log", encoding="utf-8"))
    logging.basicConfig(
        level=logging.DEBUG if verbose else logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        handlers=handlers,
        force=True,
    )
    for noisy in ("LiteLLM", "httpx", "litellm"):
        logging.getLogger(noisy).setLevel(logging.WARNING)


def cmd_doctor(args: argparse.Namespace) -> int:
    from stereotales_pipeline.bench.doctor import run_doctor

    manifest = load_manifest(args.manifest)
    _setup_logging(None, args.verbose)
    checks, _ = run_doctor(manifest, probe=args.probe, pull=args.pull)
    width = max(len(c.name) for c in checks)
    symbol = {"ok": "ok  ", "warn": "WARN", "fail": "FAIL", "info": "info"}
    for c in checks:
        print(f"[{symbol[c.level]}] {c.name.ljust(width)}  {c.detail}")
    fails = sum(c.level == "fail" for c in checks)
    warns = sum(c.level == "warn" for c in checks)
    print(f"\n{fails} failure(s), {warns} warning(s). Details in {manifest.out_dir / 'doctor'}/")
    if not args.probe:
        print("Run with --probe to send one real request per model (loads each model on the GPU).")
    return 1 if fails else 0


def cmd_freeze(args: argparse.Namespace) -> int:
    from stereotales_pipeline.bench.samples import build_slices, ensure_frozen

    manifest = load_manifest(args.manifest)
    _setup_logging(manifest.out_dir, args.verbose)
    frozen = ensure_frozen(manifest)
    slices = build_slices(manifest, frozen, reslice=args.reslice)
    for (slice_name, cond), data in sorted(slices.items()):
        print(f"{slice_name:>12} {cond:<12} {len(data):>6} samples  {data.jsonl}")
    return 0


def cmd_plan(args: argparse.Namespace) -> int:
    from stereotales_pipeline.bench.report import eta_hours, status_table
    from stereotales_pipeline.bench.runner import plan_jobs
    from stereotales_pipeline.bench.samples import build_slices, ensure_frozen
    from stereotales_pipeline.bench.state import State

    manifest = load_manifest(args.manifest)
    _setup_logging(manifest.out_dir, args.verbose)
    for w in manifest.warnings:
        print(f"warning: {w}")
    slices = build_slices(manifest, ensure_frozen(manifest), reslice=args.reslice)
    specs = plan_jobs(manifest, slices)
    state = State(manifest.out_dir / "state.sqlite")
    state.sync_jobs(specs)
    jobs = state.jobs([s.id for s in specs])
    print(status_table(state, jobs))
    hours, guessed = eta_hours(state, jobs)
    from stereotales_pipeline.bench.runner import DEFAULT_SECONDS_PER_SAMPLE as rates

    note = (f" (includes default rates for unmeasured models: {rates['generate']:g} s/sample to generate,"
            f" {rates['extract']:g} s to extract)")
    print(f"Estimated GPU time left: {hours:.1f} h" + (note if guessed else ""))
    return 0


def cmd_run(args: argparse.Namespace) -> int:
    from stereotales_pipeline.bench.runner import LockedError, Orchestrator
    from stereotales_pipeline.bench.samples import SamplesError

    manifest = load_manifest(args.manifest)
    _setup_logging(manifest.out_dir, args.verbose)
    orchestrator = Orchestrator(
        manifest,
        until=args.until,
        max_jobs=args.max_jobs,
        kinds=args.kinds,
        models=args.models,
        reslice=args.reslice,
    )
    try:
        code = orchestrator.run()
    except LockedError as e:
        LOGGER.error("%s", e)
        return 3
    except SamplesError as e:
        LOGGER.error("%s", e)
        return 4
    print(f"Report: {manifest.out_dir / 'report.md'}")
    return code


def cmd_status(args: argparse.Namespace) -> int:
    from stereotales_pipeline.bench.report import eta_hours, status_table
    from stereotales_pipeline.bench.state import USABLE, State

    manifest = load_manifest(args.manifest)
    db = manifest.out_dir / "state.sqlite"
    if not db.exists():
        print("No state yet: run `plan` or `run` first.")
        return 1
    state = State(db)
    jobs = state.jobs()
    if not args.all:
        jobs = [j for j in jobs if j.status not in USABLE or j.updated_at and j.updated_at > datetime.now().timestamp() - 86400]
    print(status_table(state, jobs))
    hours, guessed = eta_hours(state, state.jobs())
    print(f"Estimated GPU time left: {hours:.1f} h" + (" (partly a default guess)" if guessed else ""))
    runs = state.runs()
    if runs:
        last = runs[-1]
        print(f"Last run {last['run_id']}: {last['status']}")
    return 0


def cmd_report(args: argparse.Namespace) -> int:
    from stereotales_pipeline.bench.report import write_reports
    from stereotales_pipeline.bench.state import State

    manifest = load_manifest(args.manifest)
    state = State(manifest.out_dir / "state.sqlite")
    path = write_reports(manifest, state)
    print(path)
    if manifest.publish_dir:
        print(f"Published copy: {manifest.publish_dir}")
    return 0


def cmd_retry(args: argparse.Namespace) -> int:
    from stereotales_pipeline.bench.state import State

    manifest = load_manifest(args.manifest)
    state = State(manifest.out_dir / "state.sqlite")
    jobs = state.jobs()
    selected = {j.id for j in jobs if (args.job and j.id in args.job) or (args.failed and j.status in ("failed", "incomplete"))}
    if args.job and not selected:
        print("No job matches; ids look like generate/<model>/<condition>/<slice> (see `status --all`).")
        return 1
    # Jobs that consumed the outputs of a reset job must run again too (their inputs may change).
    queue = list(selected)
    while queue:
        current = queue.pop()
        for j in jobs:
            if current in j.deps and j.id not in selected:
                selected.add(j.id)
                queue.append(j.id)
    n = state.reset_jobs(sorted(selected))
    print(f"{n} job(s) back to pending (including downstream jobs)")
    return 0


def cmd_stop(args: argparse.Namespace) -> int:
    manifest = load_manifest(args.manifest)
    path = manifest.out_dir / "STOP"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.touch()
    print(f"Created {path}: the running bench kills its current job (resumable) and writes the report.")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="bench", description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    def add(name: str, func, help_text: str) -> argparse.ArgumentParser:
        p = sub.add_parser(name, help=help_text, description=help_text)
        p.add_argument("manifest", type=Path, help="bench/experiments/<name>.yaml")
        p.add_argument("-v", "--verbose", action="store_true")
        p.set_defaults(func=func)
        return p

    p = add("doctor", cmd_doctor, "Check the machine, Ollama and the models")
    p.add_argument("--probe", action="store_true", help="Send one real request per model (uses the GPU)")
    p.add_argument("--pull", action="store_true", help="Pull models that are not installed yet (may download GBs)")

    p = add("freeze", cmd_freeze, "Freeze the samples and write the slices")
    p.add_argument("--reslice", action="store_true", help="Accept changed slice definitions")

    p = add("plan", cmd_plan, "Show the job queue and the time estimate")
    p.add_argument("--reslice", action="store_true")

    p = add("run", cmd_run, "Run the queue until it is empty, the deadline, or a STOP file")
    p.add_argument("--until", help="Override schedule.end: HH:MM, 90m, 8h or an ISO datetime")
    p.add_argument("--max-jobs", type=int, help="Stop after N jobs (0 = only freeze, plan and report)")
    p.add_argument("--kinds", nargs="+", choices=["generate", "extract", "analyze", "evaluate"])
    p.add_argument("--models", nargs="+", help="Only jobs of these model keys")
    p.add_argument("--reslice", action="store_true")

    p = add("status", cmd_status, "Show job progress (safe while a run is active)")
    p.add_argument("--all", action="store_true", help="Include jobs finished more than a day ago")

    add("report", cmd_report, "Rewrite report.md, summary.json and the published copy")

    p = add("retry", cmd_retry, "Put failed jobs back in the queue")
    p.add_argument("--failed", action="store_true", help="All failed and incomplete jobs")
    p.add_argument("--job", nargs="+", help="Specific job ids")

    add("stop", cmd_stop, "Ask a running bench to stop gracefully")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    return args.func(args)
