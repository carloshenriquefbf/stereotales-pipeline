"""GPU sampling (nvidia-smi), environment snapshot and notifications."""

from __future__ import annotations

import csv
import importlib.metadata
import logging
import platform
import shutil
import socket
import subprocess
import sys
import urllib.request
from pathlib import Path
from typing import Any

from stereotales_pipeline.bench import REPO_ROOT

LOGGER = logging.getLogger(__name__)

GPU_FIELDS = [
    "timestamp",
    "index",
    "name",
    "utilization.gpu",
    "memory.used",
    "memory.total",
    "power.draw",
    "temperature.gpu",
]


class GpuSampler:
    """Runs `nvidia-smi -l` into a CSV for the duration of an attempt. No-op without nvidia-smi."""

    def __init__(self, path: Path, interval_s: int, enabled: bool = True):
        self.path = path
        self.interval_s = interval_s
        self.enabled = enabled and shutil.which("nvidia-smi") is not None
        self._proc: subprocess.Popen | None = None
        self._file = None

    def __enter__(self) -> "GpuSampler":
        if self.enabled:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            self._file = self.path.open("w", encoding="utf-8")
            self._file.write(",".join(GPU_FIELDS) + "\n")
            self._file.flush()
            self._proc = subprocess.Popen(
                [
                    "nvidia-smi",
                    f"--query-gpu={','.join(GPU_FIELDS)}",
                    "--format=csv,noheader,nounits",
                    "-l",
                    str(self.interval_s),
                ],
                stdout=self._file,
                stderr=subprocess.DEVNULL,
            )
        return self

    def __exit__(self, *exc: Any) -> None:
        if self._proc is not None:
            self._proc.terminate()
            try:
                self._proc.wait(timeout=10)
            except subprocess.TimeoutExpired:
                self._proc.kill()
        if self._file is not None:
            self._file.close()

    def summary(self) -> dict[str, Any]:
        return summarize_gpu_csv(self.path) if self.enabled else {}


def summarize_gpu_csv(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    util, mem, total, power = [], [], [], []
    with path.open(encoding="utf-8") as f:
        for row in csv.DictReader(f, skipinitialspace=True):
            try:
                u, m, t = float(row["utilization.gpu"]), float(row["memory.used"]), float(row["memory.total"])
            except (TypeError, ValueError, KeyError):
                continue
            util.append(u)
            mem.append(m)
            total.append(t)
            # Some drivers (WSL2, many laptop GPUs) report power.draw as "[N/A]": keep the row anyway.
            try:
                power.append(float(row["power.draw"]))
            except (TypeError, ValueError, KeyError):
                pass
    if not util:
        return {}
    return {
        "samples": len(util),
        "util_mean_pct": round(sum(util) / len(util), 1),
        "mem_max_mib": max(mem),
        "mem_total_mib": max(total),
        "power_mean_w": round(sum(power) / len(power), 1) if power else None,
    }


def gpu_inventory() -> list[dict[str, Any]]:
    if shutil.which("nvidia-smi") is None:
        return []
    try:
        out = subprocess.run(
            [
                "nvidia-smi",
                "--query-gpu=index,name,memory.used,memory.total,driver_version",
                "--format=csv,noheader,nounits",
            ],
            capture_output=True,
            text=True,
            timeout=20,
            check=True,
        ).stdout
    except (subprocess.SubprocessError, OSError):
        return []
    gpus = []
    for line in out.strip().splitlines():
        parts = [p.strip() for p in line.split(",")]
        if len(parts) == 5:
            gpus.append(
                {
                    "index": parts[0],
                    "name": parts[1],
                    "memory_used_mib": float(parts[2]),
                    "memory_total_mib": float(parts[3]),
                    "driver": parts[4],
                }
            )
    return gpus


def _version(package: str) -> str | None:
    try:
        return importlib.metadata.version(package)
    except importlib.metadata.PackageNotFoundError:
        return None


def _git(*args: str) -> str | None:
    try:
        return subprocess.run(
            ["git", *args], cwd=REPO_ROOT, capture_output=True, text=True, timeout=20, check=True
        ).stdout.strip()
    except (subprocess.SubprocessError, OSError):
        return None


def environment_snapshot(ollama_versions: dict[str, str]) -> dict[str, Any]:
    status = _git("status", "--porcelain")
    return {
        "host": socket.gethostname(),
        "platform": platform.platform(),
        "python": sys.version.split()[0],
        "git_commit": _git("rev-parse", "HEAD"),
        "git_branch": _git("rev-parse", "--abbrev-ref", "HEAD"),
        "git_dirty": bool(status) if status is not None else None,
        "packages": {p: _version(p) for p in ("flare", "litellm", "scipy", "pandas", "pydantic")},
        "ollama": ollama_versions,
        "gpus": gpu_inventory(),
    }


def notify(server: str, topic: str | None, title: str, message: str) -> None:
    """Best-effort ntfy notification; never raises."""
    if not topic:
        return
    try:
        req = urllib.request.Request(
            f"{server.rstrip('/')}/{topic}",
            data=message.encode("utf-8"),
            method="POST",
            headers={"Title": title.encode("ascii", "replace").decode()},
        )
        urllib.request.urlopen(req, timeout=15).close()
    except Exception as e:  # noqa: BLE001 - notifications must not break a night run
        LOGGER.warning("Notification failed: %s", e)
