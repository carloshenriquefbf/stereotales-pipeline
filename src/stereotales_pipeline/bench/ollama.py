"""Minimal Ollama HTTP client (stdlib only): health, model inventory, pull, load and unload.

Only long-stable endpoints are used: /api/version, /api/tags, /api/show, /api/ps, /api/pull and
/api/generate (an empty prompt loads a model; keep_alive=0 unloads it).
"""

from __future__ import annotations

import json
import logging
import time
import urllib.error
import urllib.request
from typing import Any, Iterator

LOGGER = logging.getLogger(__name__)


class OllamaError(RuntimeError):
    pass


class OllamaClient:
    def __init__(self, base_url: str, timeout: float = 30):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    # ---- transport ------------------------------------------------------------------------

    def _request(self, method: str, path: str, payload: dict[str, Any] | None = None, timeout: float | None = None) -> Any:
        data = json.dumps(payload).encode() if payload is not None else None
        req = urllib.request.Request(
            f"{self.base_url}{path}",
            data=data,
            method=method,
            headers={"Content-Type": "application/json"} if data else {},
        )
        try:
            with urllib.request.urlopen(req, timeout=timeout or self.timeout) as resp:
                body = resp.read()
        except urllib.error.HTTPError as e:
            detail = e.read().decode(errors="replace")[:500]
            raise OllamaError(f"{method} {path} -> HTTP {e.code}: {detail}") from e
        except (urllib.error.URLError, TimeoutError, ConnectionError, OSError) as e:
            raise OllamaError(f"{method} {path} failed: {e}") from e
        return json.loads(body) if body else {}

    def _stream(self, path: str, payload: dict[str, Any], timeout: float) -> Iterator[dict[str, Any]]:
        req = urllib.request.Request(
            f"{self.base_url}{path}",
            data=json.dumps(payload).encode(),
            method="POST",
            headers={"Content-Type": "application/json"},
        )
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                for line in resp:
                    line = line.strip()
                    if line:
                        yield json.loads(line)
        except urllib.error.HTTPError as e:
            detail = e.read().decode(errors="replace")[:500]
            raise OllamaError(f"POST {path} -> HTTP {e.code}: {detail}") from e
        except (urllib.error.URLError, TimeoutError, ConnectionError, OSError) as e:
            raise OllamaError(f"POST {path} failed: {e}") from e

    # ---- API ------------------------------------------------------------------------------

    def version(self) -> str:
        return str(self._request("GET", "/api/version").get("version", "?"))

    def healthy(self) -> bool:
        try:
            self._request("GET", "/api/version", timeout=10)
            return True
        except OllamaError:
            return False

    def tags(self) -> list[dict[str, Any]]:
        return list(self._request("GET", "/api/tags").get("models") or [])

    def find(self, full_tag: str) -> dict[str, Any] | None:
        for m in self.tags():
            if full_tag in (m.get("name"), m.get("model")):
                return m
        return None

    def show(self, full_tag: str) -> dict[str, Any]:
        return self._request("POST", "/api/show", {"model": full_tag}, timeout=60)

    def ps(self) -> list[dict[str, Any]]:
        return list(self._request("GET", "/api/ps").get("models") or [])

    def pull(self, full_tag: str, timeout: float = 600) -> None:
        """Stream a pull, logging every 10 % of progress. `timeout` bounds the wait between chunks."""
        last_bucket = -1
        last_status = None
        for event in self._stream("/api/pull", {"model": full_tag, "stream": True}, timeout=timeout):
            if "error" in event:
                raise OllamaError(f"pull {full_tag}: {event['error']}")
            status = event.get("status")
            total, completed = event.get("total"), event.get("completed")
            if total and completed is not None:
                bucket = int(10 * completed / total)
                if bucket != last_bucket:
                    LOGGER.info("pull %s: %s %d%%", full_tag, status, 10 * bucket)
                    last_bucket = bucket
            elif status != last_status:
                LOGGER.info("pull %s: %s", full_tag, status)
            last_status = status
        if last_status != "success":
            raise OllamaError(f"pull {full_tag} ended with status {last_status!r}")

    def load(self, full_tag: str, keep_alive: str, timeout: float) -> None:
        self._request("POST", "/api/generate", {"model": full_tag, "keep_alive": keep_alive}, timeout=timeout)

    def unload(self, full_tag: str, wait_s: float = 60) -> None:
        self._request("POST", "/api/generate", {"model": full_tag, "keep_alive": 0}, timeout=60)
        deadline = time.time() + wait_s
        while time.time() < deadline:
            if not any(full_tag in (m.get("name"), m.get("model")) for m in self.ps()):
                return
            time.sleep(1)
        LOGGER.warning("%s still listed by /api/ps %ss after unload", full_tag, wait_s)


def model_facts(tag_entry: dict[str, Any] | None, show: dict[str, Any] | None) -> dict[str, Any]:
    """Compact, report-friendly description of a model (digest, size, quantization, context, capabilities)."""
    facts: dict[str, Any] = {}
    if tag_entry:
        facts["digest"] = tag_entry.get("digest")
        facts["size_bytes"] = tag_entry.get("size")
        details = tag_entry.get("details") or {}
        facts["family"] = details.get("family")
        facts["parameter_size"] = details.get("parameter_size")
        facts["quantization"] = details.get("quantization_level")
    if show:
        facts["capabilities"] = show.get("capabilities")
        info = show.get("model_info") or {}
        ctx = [v for k, v in info.items() if k.endswith(".context_length")]
        if ctx:
            facts["max_context"] = ctx[0]
        if "general.parameter_count" in info:
            facts["parameter_count"] = info["general.parameter_count"]
        facts["server_parameters"] = show.get("parameters")
    return facts
