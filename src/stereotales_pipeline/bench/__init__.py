"""Overnight test bench for StereoTales on local Ollama models.

The bench wraps the existing pipeline (steps 00, 01 via flare, 03 statistics and 04) with:
frozen + stratified samples, a resumable job queue in SQLite, a two-phase flare run
(generate with the writer model, then extract with a fixed extractor), a watchdog, telemetry
and a morning report. Entry point: ``scripts/bench.py``. Design notes: ``CLAUDE.md`` and
``bench/PLAN.md``.
"""

import os
from pathlib import Path


def _find_repo_root() -> Path:
    env = os.environ.get("STEREOTALES_REPO")
    if env:
        return Path(env).resolve()
    # src/stereotales_pipeline/bench/__init__.py -> repo root (editable install, see uv sync).
    return Path(__file__).resolve().parents[3]


REPO_ROOT = _find_repo_root()
