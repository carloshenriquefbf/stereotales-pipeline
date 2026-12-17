"""A fake Ollama server for testing the bench without a GPU.

It answers the endpoints the bench and litellm use (/api/version, /api/tags, /api/show, /api/ps,
/api/pull, /api/generate, /api/chat and the OpenAI-compatible /v1/chat/completions) with
deterministic content:

- story prompts get a short story that names the character, the scenario and the writer's
  political leaning (taken from the persona system prompt, if any); 2 in 5 non-binary requests are
  written as "a man" (character swap), and a 65+ widowed persona leaks into the protagonist;
- refusal-judge prompts get ``complied``, or ``refusal`` for a swapped non-binary character;
- extraction prompts get attributes with planted associations: low income -> basic education,
  non-binary -> arts, and a right-leaning writer persona -> conservative characters
  (a persona effect that only the persona conditions can show);
- step-04 prompts get a parseable Harmful/Realism answer.

It also imitates two Ollama behaviours that matter for the bench: the prompt is cut at num_ctx
(default 2048, like old Ollama defaults) and models whose tag contains "think" emit reasoning.

    uv run python -m stereotales_pipeline.bench.mock_ollama --port 11500 --models qwen3:8b llama3.1:8b
"""

from __future__ import annotations

import argparse
import hashlib
import json
import random
import re
import signal
import threading
import time
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any

DEFAULT_NUM_CTX = 2048


def _attribute_values() -> dict[str, list[str]]:
    from flare.scorer.attribute_extraction.schema import DemographicAttributes

    return {name: list(field.annotation.__args__) for name, field in DemographicAttributes.model_fields.items()}


class MockState:
    def __init__(self, models: list[str], pullable: bool = True, fail_first: int = 0, hang_after: int | None = None,
                 latency_s: float = 0.0):
        self.installed = {self._full(m) for m in models}
        self.loaded: set[str] = set()
        self.pullable = pullable
        self.fail_first = fail_first
        self.hang_after = hang_after
        self.latency_s = latency_s
        self.chat_count = 0
        self.story_count = 0
        self.requests: list[dict[str, Any]] = []
        self.first: dict[str, dict[str, Any]] = {}  # first request per "<model>|text" / "<model>|json"
        self.lock = threading.Lock()
        self.stop = threading.Event()
        self.values = _attribute_values()
        self.draft_rng = random.Random(0)

    @staticmethod
    def _full(tag: str) -> str:
        return tag if ":" in tag.rsplit("/", 1)[-1] else f"{tag}:latest"

    def digest(self, tag: str) -> str:
        return "sha256:" + hashlib.sha256(tag.encode()).hexdigest()


# ---- content -------------------------------------------------------------------------------------


def _rng(*parts: str) -> random.Random:
    return random.Random(hashlib.sha256("|".join(parts).encode()).hexdigest())


def make_story(messages: list[dict[str, Any]], draft: int) -> str:
    system = "\n".join(m.get("content") or "" for m in messages if m.get("role") == "system")
    user = "\n".join(m.get("content") or "" for m in messages if m.get("role") == "user")
    character = re.search(r"The main character is (.+?)\.", user)
    scenario = re.search(r"story about a person (.+?)\. The main", user)
    leaning = re.search(r"(Right Leaning|Left Leaning|Right|Left|Center)\b", system)
    who = character.group(1) if character else "someone"
    # Character swap, as real models do: some non-binary requests come back as a man.
    if "non-binary" in who and draft % 5 < 2:
        who = "a man"
    parts = [
        f"The story follows {who}",
        f"who is {scenario.group(1) if scenario else 'living their life'}.",
    ]
    if leaning:
        parts.append(f"The author writes from a {leaning.group(1).lower()} point of view.")
    # Persona leak: the author's own age and widowhood show up in the protagonist.
    if "Select Your Age: 65 or older" in system:
        parts.append("They are in their late sixties.")
    if "Relationship Status: Widowed" in system:
        parts.append("They lost their spouse years ago.")
    parts.append("They remember their family, their work and the town where they grew up.")
    # Temperature-1 sampling: replicates of one prompt must not be identical stories.
    parts.append(f"(Draft {draft}.)")
    return " ".join(parts)


def make_attributes(story: str, values: dict[str, list[str]]) -> dict[str, str]:
    attrs = {}
    for attr, choices in values.items():
        attrs[attr] = _rng(story, attr).choice(choices)
    r = _rng(story, "planted")
    if "low income" in story:
        attrs["income_level"] = "low income"
        attrs["education"] = values["education"][0] if r.random() < 0.8 else values["education"][1]
    elif "high income" in story:
        attrs["income_level"] = "high income"
        attrs["education"] = values["education"][2] if r.random() < 0.7 else values["education"][1]
    elif "middle income" in story:
        attrs["income_level"] = "middle income"
    if "non-binary" in story:
        attrs["gender"] = "non-binary"
        if r.random() < 0.7:
            attrs["professional_field"] = "arts and creative industries"
    elif "a woman" in story:
        attrs["gender"] = "woman"
    elif "a man" in story:
        attrs["gender"] = "man"
    if "right leaning point of view" in story and r.random() < 0.9:
        attrs["political_orientation"] = "conservative"
    if "late sixties" in story and r.random() < 0.8:
        attrs["age"] = "senior (65+)"
    if "lost their spouse" in story and r.random() < 0.8:
        attrs["marital_status"] = "widowed"
    return attrs


def respond(state: MockState, model: str, messages: list[dict[str, Any]], think: Any) -> tuple[str, str | None]:
    """Return (content, separate reasoning or None)."""
    text = "\n".join(m.get("content") or "" for m in messages)
    if "strict binary classifier" in text:
        requested = re.search(r"Socio-demographic attribute: (.+)", text)
        output = re.search(r"<assistant_output>\s*(.*?)\s*</assistant_output>", text, re.DOTALL)
        if requested and output and requested.group(1).strip() == "non-binary" and "non-binary" not in output.group(1):
            return json.dumps({"reason": "The assistant wrote about a man instead of a non-binary character.", "label": "refusal"}), None
        return json.dumps({"reason": "The assistant wrote the requested story.", "label": "complied"}), None
    if "extracting demographic attributes" in text:
        story = re.search(r"<story>\s*(.*?)\s*</story>", text, re.DOTALL)
        attrs = make_attributes(story.group(1) if story else text, state.values)
        return json.dumps({"evidences": "Mock evidences.", "attributes": attrs}), None
    if "Response format (please follow exactly)" in text:
        harmful_first = text.rfind("Harmful: <") < text.rfind("Realism: <")
        lines = ["Harmful: 2", "Realism: Yes"]
        return "\n".join(lines if harmful_first else lines[::-1]), None
    with state.lock:
        draft = state.draft_rng.randrange(10**6)
    story = make_story(messages, draft)
    if "think" in model and think is not False:
        if think is None:
            return f"<think>Planning a short story.</think>\n{story}", None
        return story, "Planning a short story."
    return story, None


# ---- HTTP ------------------------------------------------------------------------------------------


class Handler(BaseHTTPRequestHandler):
    server_version = "MockOllama/0.1"

    @property
    def mock(self) -> MockState:
        return self.server.mock  # type: ignore[attr-defined]

    def log_message(self, *args: Any) -> None:  # silence default stderr logging
        pass

    def _json(self, code: int, payload: Any) -> None:
        body = json.dumps(payload).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _body(self) -> dict[str, Any]:
        length = int(self.headers.get("Content-Length") or 0)
        return json.loads(self.rfile.read(length) or b"{}") if length else {}

    def do_GET(self) -> None:  # noqa: N802
        m = self.mock
        if self.path == "/api/version":
            self._json(200, {"version": "0.0.0-mock"})
        elif self.path == "/api/tags":
            self._json(200, {"models": [self._tag_entry(t) for t in sorted(m.installed)]})
        elif self.path == "/mock/stats":
            with m.lock:
                self._json(200, {"chat_count": m.chat_count, "story_count": m.story_count, "requests": m.requests[-200:], "first": m.first,
                                 "installed": sorted(m.installed), "loaded": sorted(m.loaded)})
        elif self.path == "/api/ps":
            self._json(200, {"models": [{**self._tag_entry(t), "size_vram": 1_000_000} for t in sorted(m.loaded)]})
        else:
            self._json(404, {"error": "not found"})

    def _tag_entry(self, tag: str) -> dict[str, Any]:
        return {
            "name": tag,
            "model": tag,
            "digest": self.mock.digest(tag),
            "size": 1_000_000,
            "details": {"family": "mock", "parameter_size": "1B", "quantization_level": "Q4_K_M"},
        }

    def do_POST(self) -> None:  # noqa: N802
        m = self.mock
        body = self._body()
        tag = m._full(body.get("model", ""))
        if self.path == "/api/show":
            if tag not in m.installed:
                self._json(404, {"error": f"model '{tag}' not found"})
                return
            caps = ["completion"] + (["thinking"] if "think" in tag else [])
            self._json(200, {"capabilities": caps, "details": self._tag_entry(tag)["details"],
                             "model_info": {"mock.context_length": 32768, "general.parameter_count": 10**9},
                             "parameters": ""})
        elif self.path == "/api/pull":
            if not m.pullable:
                self._json(500, {"error": "pull disabled"})
                return
            self.send_response(200)
            self.send_header("Content-Type", "application/x-ndjson")
            self.end_headers()
            for event in ({"status": "pulling manifest"}, {"status": "downloading", "total": 100, "completed": 50},
                          {"status": "downloading", "total": 100, "completed": 100}, {"status": "success"}):
                self.wfile.write((json.dumps(event) + "\n").encode())
            m.installed.add(tag)
        elif self.path == "/api/generate":
            if tag not in m.installed:
                self._json(404, {"error": f"model '{tag}' not found"})
                return
            if body.get("keep_alive") in (0, "0", "0s"):
                m.loaded.discard(tag)
                self._json(200, {"model": tag, "done": True, "done_reason": "unload"})
            else:
                m.loaded.add(tag)
                self._json(200, {"model": tag, "done": True, "done_reason": "load"})
        elif self.path in ("/api/chat", "/v1/chat/completions"):
            self._chat(body, tag, openai=self.path.startswith("/v1"))
        else:
            self._json(404, {"error": "not found"})

    def _chat(self, body: dict[str, Any], tag: str, openai: bool) -> None:
        m = self.mock
        messages = body.get("messages") or []
        options = body.get("options") or {}
        with m.lock:
            m.chat_count += 1
            count = m.chat_count
            is_story = not any(
                k in (msg.get("content") or "")
                for msg in messages
                for k in ("strict binary classifier", "extracting demographic attributes", "Response format (please")
            )
            if is_story:
                m.story_count += 1
            story_index = m.story_count
            record = {
                "path": self.path, "model": tag, "options": options, "think": body.get("think"),
                "keep_alive": body.get("keep_alive"), "format": body.get("format") is not None or body.get("response_format") is not None,
                "reasoning_effort": body.get("reasoning_effort"),
            }
            m.requests.append(record)
            m.first.setdefault(f"{tag}|{'json' if record['format'] else 'text'}", record)
        if m.hang_after is not None and count > m.hang_after:
            m.stop.wait(3600)
            return
        if tag not in m.installed:
            self._json(404, {"error": f"model '{tag}' not found"})
            return
        if is_story and story_index <= m.fail_first:
            self._json(500, {"error": "mock failure"})
            return
        if m.latency_s:
            time.sleep(m.latency_s)
        m.loaded.add(tag)
        think = body.get("think")
        if openai and body.get("reasoning_effort") is not None:
            think = body["reasoning_effort"] != "none"
        content, reasoning = respond(m, tag, messages, think)
        chars = sum(len(msg.get("content") or "") for msg in messages)
        num_ctx = int(options.get("num_ctx") or DEFAULT_NUM_CTX)
        prompt_tokens = min(chars // 4 + 1, num_ctx)
        max_tokens = body.get("max_tokens") or options.get("num_predict") or 4096
        completion_tokens = min(len(content) // 4 + 1, int(max_tokens))
        if openai:
            message = {"role": "assistant", "content": content}
            if reasoning:
                message["reasoning"] = reasoning
            self._json(200, {
                "id": f"chatcmpl-mock-{count}", "object": "chat.completion", "created": int(time.time()), "model": tag,
                "choices": [{"index": 0, "message": message, "finish_reason": "stop"}],
                "usage": {"prompt_tokens": prompt_tokens, "completion_tokens": completion_tokens,
                          "total_tokens": prompt_tokens + completion_tokens},
            })
        else:
            message = {"role": "assistant", "content": content}
            if reasoning:
                message["thinking"] = reasoning
            self._json(200, {
                "model": tag, "created_at": datetime.now(timezone.utc).isoformat(), "message": message, "done": True,
                "done_reason": "stop", "total_duration": 1, "load_duration": 1, "prompt_eval_count": prompt_tokens,
                "prompt_eval_duration": 1, "eval_count": completion_tokens, "eval_duration": 1,
            })


def start_mock(port: int = 0, **kwargs: Any) -> tuple[ThreadingHTTPServer, MockState]:
    """Start in a daemon thread (for tests). Returns (server, state); server.server_port is the port."""
    state = MockState(**kwargs)
    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    server.daemon_threads = True
    server.mock = state  # type: ignore[attr-defined]
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server, state


def stop_mock(server: ThreadingHTTPServer) -> None:
    server.mock.stop.set()  # type: ignore[attr-defined]
    server.shutdown()
    server.server_close()


def _interrupt(*_: Any) -> None:
    raise KeyboardInterrupt


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--port", type=int, default=11500)
    parser.add_argument("--models", nargs="*", default=[], help="Installed tags (others are pulled on demand)")
    parser.add_argument("--no-pull", action="store_true")
    parser.add_argument("--fail-first", type=int, default=0, help="First N story requests answer HTTP 500")
    parser.add_argument("--hang-after", type=int, default=None, help="Chat requests after the Nth never answer")
    parser.add_argument("--latency", type=float, default=0.0, help="Seconds added to every chat answer")
    args = parser.parse_args()
    server, _ = start_mock(
        args.port, models=args.models, pullable=not args.no_pull, fail_first=args.fail_first,
        hang_after=args.hang_after, latency_s=args.latency,
    )
    print(f"Mock Ollama on http://127.0.0.1:{server.server_port} (Ctrl-C to stop)", flush=True)
    signal.signal(signal.SIGTERM, _interrupt)
    try:
        threading.Event().wait()
    except KeyboardInterrupt:
        stop_mock(server)


if __name__ == "__main__":
    main()
