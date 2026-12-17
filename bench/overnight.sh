#!/usr/bin/env bash
# Start a bench run detached from the terminal (tmux if available, nohup otherwise).
#
#   bench/overnight.sh bench/experiments/ollama_personas_v1.yaml            # until schedule.end
#   bench/overnight.sh bench/experiments/smoke.yaml --until 06:30
#
# Follow it:   tmux attach -t bench-<name>     (detach: Ctrl-b d)
#              uv run python scripts/bench.py status <manifest>
#              tail -f runs/bench/<name>/orchestrator.log
# Stop it:     uv run python scripts/bench.py stop <manifest>   (graceful, resumable)
set -euo pipefail

if [[ $# -lt 1 ]]; then
  echo "usage: $0 bench/experiments/<name>.yaml [bench run options]" >&2
  exit 64
fi
MANIFEST=$1
shift

cd "$(dirname "$0")/.."
NAME=$(basename "$MANIFEST" .yaml)
SESSION="bench-$NAME"
mkdir -p runs/bench
CONSOLE="runs/bench/$NAME.console.log"
CMD=(uv run python scripts/bench.py run "$MANIFEST" "$@")

if command -v tmux >/dev/null 2>&1; then
  if tmux has-session -t "$SESSION" 2>/dev/null; then
    echo "tmux session $SESSION already exists (a run is active, or attach and close it)" >&2
    exit 1
  fi
  tmux new-session -d -s "$SESSION" "$(printf '%q ' "${CMD[@]}") 2>&1 | tee -a $(printf '%q' "$CONSOLE")"
  echo "Started in tmux session $SESSION (tmux attach -t $SESSION). Console log: $CONSOLE"
else
  nohup "${CMD[@]}" >>"$CONSOLE" 2>&1 &
  echo "Started with nohup (pid $!). Console log: $CONSOLE"
fi
