"""Shared helpers for the bench tests."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import urllib.request
from pathlib import Path
from typing import Any

import yaml

from stereotales_pipeline.bench.manifest import Manifest, load_manifest

REPO = Path(__file__).resolve().parents[2]
SAMPLES = {
    cond: f"samples/story_generation_samples.en.persona_{cond}.jsonl" for cond in ("none", "demographic", "full")
}

E2E_SKIP_REASON = "BENCH_SKIP_E2E is set"
SKIP_E2E = bool(os.environ.get("BENCH_SKIP_E2E"))


def manifest_dict(out_dir: Path, port: int = 1, **overrides: Any) -> dict[str, Any]:
    data: dict[str, Any] = {
        "name": "test",
        "output_dir": str(out_dir),
        "ollama": {"base_url": f"http://127.0.0.1:{port}", "wait_when_down_min": 0.05},
        "samples": {"files": {c: SAMPLES[c] for c in ("none", "full")}},
        "conditions": ["none", "full"],
        "slices": [{"name": "smoke", "max_samples": 12}, {"name": "small", "per_stratum": 1}],
        "generation": {"parallelism": 8, "nb_try": 1},
        "models": [{"name": "Writer", "tag": "mock-writer:1b", "think": False}],
        "extractors": [{"name": "Ext", "tag": "mock-extractor:1b", "think": False, "parallelism": 8}],
        "schedule": {"poll_interval_s": 1, "health_interval_s": 3, "retry_backoff_min": 0.05},
        "analysis": {"mc_resamples": 2000},
        "telemetry": {"gpu": False},
        "report": {"publish_dir": None},
    }
    for key, value in overrides.items():
        if isinstance(value, dict) and isinstance(data.get(key), dict):
            data[key] = {**data[key], **value}
        else:
            data[key] = value
    return data


def write_manifest(path: Path, data: dict[str, Any]) -> Manifest:
    path.write_text(yaml.safe_dump(data), encoding="utf-8")
    return load_manifest(path)


class MockServer:
    """The mock Ollama in a subprocess (no server threads in the test process, so fork stays safe)."""

    def __init__(self, *args: str):
        self.args = args
        self.proc: subprocess.Popen | None = None
        self.port: int | None = None

    def __enter__(self) -> "MockServer":
        self.proc = subprocess.Popen(
            [sys.executable, "-m", "stereotales_pipeline.bench.mock_ollama", "--port", "0", *self.args],
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            text=True,
            cwd=REPO,
        )
        line = self.proc.stdout.readline()
        self.port = int(line.split("127.0.0.1:")[1].split()[0])
        return self

    @property
    def url(self) -> str:
        return f"http://127.0.0.1:{self.port}"

    def stats(self) -> dict[str, Any]:
        with urllib.request.urlopen(f"{self.url}/mock/stats", timeout=10) as resp:
            return json.loads(resp.read())

    def __exit__(self, *exc: Any) -> None:
        if self.proc:
            self.proc.terminate()
            try:
                self.proc.wait(timeout=10)
            except subprocess.TimeoutExpired:
                self.proc.kill()
