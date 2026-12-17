"""Overnight test bench for local Ollama models. See CLAUDE.md and bench/PLAN.md.

    uv run python scripts/bench.py doctor bench/experiments/smoke.yaml --probe
    uv run python scripts/bench.py run bench/experiments/smoke.yaml
    uv run python scripts/bench.py status bench/experiments/smoke.yaml
"""

import sys

from stereotales_pipeline.bench.cli import main

if __name__ == "__main__":
    sys.exit(main())
