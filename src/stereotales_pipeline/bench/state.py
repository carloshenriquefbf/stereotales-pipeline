"""Persistent job queue, model pins and run history in ``<out>/state.sqlite``.

SQLite in WAL mode, so ``bench status`` can read while ``bench run`` writes. Jobs survive crashes:
a job left ``running`` by a dead orchestrator goes back to ``pending`` on the next start, and flare
skips the samples that already have output files.
"""

from __future__ import annotations

import json
import sqlite3
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Iterable

SCHEMA = """
CREATE TABLE IF NOT EXISTS jobs (
    id TEXT PRIMARY KEY,
    kind TEXT NOT NULL,
    model TEXT,
    condition TEXT,
    slice TEXT,
    extractor TEXT,
    evaluator TEXT,
    sort_key TEXT NOT NULL DEFAULT '[]',
    deps TEXT NOT NULL DEFAULT '[]',
    status TEXT NOT NULL DEFAULT 'pending',
    attempts INTEGER NOT NULL DEFAULT 0,
    not_before REAL,
    total INTEGER,
    done INTEGER NOT NULL DEFAULT 0,
    seconds REAL NOT NULL DEFAULT 0,
    started_at REAL,
    finished_at REAL,
    updated_at REAL,
    last_error TEXT,
    metrics TEXT NOT NULL DEFAULT '{}'
);
CREATE TABLE IF NOT EXISTS events (
    ts REAL NOT NULL,
    run_id TEXT,
    job_id TEXT,
    level TEXT NOT NULL,
    message TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS models (
    key TEXT PRIMARY KEY,
    tag TEXT NOT NULL,
    base_url TEXT NOT NULL,
    digest TEXT,
    info TEXT NOT NULL DEFAULT '{}',
    first_seen REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS runs (
    run_id TEXT PRIMARY KEY,
    started_at REAL NOT NULL,
    ended_at REAL,
    deadline REAL,
    status TEXT NOT NULL,
    env TEXT NOT NULL DEFAULT '{}',
    summary TEXT NOT NULL DEFAULT '{}'
);
CREATE TABLE IF NOT EXISTS throughput (
    model TEXT NOT NULL,
    kind TEXT NOT NULL,
    ts REAL NOT NULL,
    samples INTEGER NOT NULL,
    seconds REAL NOT NULL
);
"""

USABLE = ("done", "incomplete")  # statuses whose outputs downstream jobs may consume


@dataclass(frozen=True)
class JobSpec:
    id: str
    kind: str  # generate | extract | analyze | evaluate
    model: str
    condition: str
    slice: str
    extractor: str | None = None
    evaluator: str | None = None
    sort_key: tuple = ()
    deps: tuple[str, ...] = ()
    total: int | None = None


@dataclass
class Job:
    id: str
    kind: str
    model: str
    condition: str
    slice: str
    extractor: str | None
    evaluator: str | None
    sort_key: list
    deps: list[str]
    status: str
    attempts: int
    not_before: float | None
    total: int | None
    done: int
    seconds: float
    started_at: float | None
    finished_at: float | None
    updated_at: float | None
    last_error: str | None
    metrics: dict[str, Any] = field(default_factory=dict)

    @property
    def is_gpu(self) -> bool:
        return self.kind in ("generate", "extract", "evaluate")

    @property
    def completion(self) -> float:
        return (self.done / self.total) if self.total else 0.0


class State:
    def __init__(self, path: Path):
        path.parent.mkdir(parents=True, exist_ok=True)
        self.path = path
        self.conn = sqlite3.connect(path, timeout=30, isolation_level=None, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA journal_mode=WAL")
        self.conn.executescript(SCHEMA)

    def close(self) -> None:
        self.conn.close()

    # ---- jobs ---------------------------------------------------------------------------

    def sync_jobs(self, specs: Iterable[JobSpec]) -> None:
        now = time.time()
        with self.conn:
            for s in specs:
                self.conn.execute(
                    """INSERT INTO jobs (id, kind, model, condition, slice, extractor, evaluator,
                                         sort_key, deps, total, updated_at)
                       VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                       ON CONFLICT(id) DO UPDATE SET sort_key=excluded.sort_key, deps=excluded.deps,
                           total=COALESCE(excluded.total, jobs.total)""",
                    (
                        s.id,
                        s.kind,
                        s.model,
                        s.condition,
                        s.slice,
                        s.extractor,
                        s.evaluator,
                        json.dumps(list(s.sort_key)),
                        json.dumps(list(s.deps)),
                        s.total,
                        now,
                    ),
                )

    def _row_to_job(self, row: sqlite3.Row) -> Job:
        return Job(
            id=row["id"],
            kind=row["kind"],
            model=row["model"],
            condition=row["condition"],
            slice=row["slice"],
            extractor=row["extractor"],
            evaluator=row["evaluator"],
            sort_key=json.loads(row["sort_key"]),
            deps=json.loads(row["deps"]),
            status=row["status"],
            attempts=row["attempts"],
            not_before=row["not_before"],
            total=row["total"],
            done=row["done"],
            seconds=row["seconds"],
            started_at=row["started_at"],
            finished_at=row["finished_at"],
            updated_at=row["updated_at"],
            last_error=row["last_error"],
            metrics=json.loads(row["metrics"] or "{}"),
        )

    def job(self, job_id: str) -> Job:
        row = self.conn.execute("SELECT * FROM jobs WHERE id = ?", (job_id,)).fetchone()
        if row is None:
            raise KeyError(job_id)
        return self._row_to_job(row)

    def jobs(self, ids: Iterable[str] | None = None) -> list[Job]:
        rows = self.conn.execute("SELECT * FROM jobs").fetchall()
        jobs = [self._row_to_job(r) for r in rows]
        if ids is not None:
            wanted = set(ids)
            jobs = [j for j in jobs if j.id in wanted]
        return sorted(jobs, key=lambda j: j.sort_key)

    def update_job(self, job_id: str, **fields: Any) -> None:
        if "metrics" in fields:
            raise ValueError("use merge_metrics")
        fields["updated_at"] = time.time()
        cols = ", ".join(f"{k} = ?" for k in fields)
        with self.conn:
            self.conn.execute(f"UPDATE jobs SET {cols} WHERE id = ?", (*fields.values(), job_id))

    def merge_metrics(self, job_id: str, metrics: dict[str, Any]) -> None:
        current = self.job(job_id).metrics
        current.update(metrics)
        with self.conn:
            self.conn.execute(
                "UPDATE jobs SET metrics = ?, updated_at = ? WHERE id = ?",
                (json.dumps(current, default=str), time.time(), job_id),
            )

    def recover_running(self) -> list[str]:
        rows = self.conn.execute("SELECT id FROM jobs WHERE status = 'running'").fetchall()
        ids = [r["id"] for r in rows]
        if ids:
            with self.conn:
                self.conn.execute("UPDATE jobs SET status = 'pending' WHERE status = 'running'")
        return ids

    def reset_jobs(self, ids: Iterable[str]) -> int:
        n = 0
        with self.conn:
            for job_id in ids:
                n += self.conn.execute(
                    "UPDATE jobs SET status='pending', attempts=0, not_before=NULL, last_error=NULL "
                    "WHERE id = ?",
                    (job_id,),
                ).rowcount
        return n

    # ---- events, throughput, models, runs ------------------------------------------------

    def event(self, run_id: str | None, job_id: str | None, level: str, message: str) -> None:
        with self.conn:
            self.conn.execute(
                "INSERT INTO events (ts, run_id, job_id, level, message) VALUES (?, ?, ?, ?, ?)",
                (time.time(), run_id, job_id, level, message),
            )

    def events(self, run_id: str | None = None, levels: tuple[str, ...] | None = None) -> list[dict[str, Any]]:
        query = "SELECT * FROM events"
        args: list[Any] = []
        clauses = []
        if run_id:
            clauses.append("run_id = ?")
            args.append(run_id)
        if levels:
            clauses.append(f"level IN ({','.join('?' * len(levels))})")
            args.extend(levels)
        if clauses:
            query += " WHERE " + " AND ".join(clauses)
        return [dict(r) for r in self.conn.execute(query + " ORDER BY ts", args).fetchall()]

    def record_throughput(self, model: str, kind: str, samples: int, seconds: float) -> None:
        if samples <= 0 or seconds <= 0:
            return
        with self.conn:
            self.conn.execute(
                "INSERT INTO throughput (model, kind, ts, samples, seconds) VALUES (?, ?, ?, ?, ?)",
                (model, kind, time.time(), samples, seconds),
            )

    def seconds_per_sample(self, model: str, kind: str) -> float | None:
        row = self.conn.execute(
            "SELECT SUM(samples) AS s, SUM(seconds) AS t FROM "
            "(SELECT samples, seconds FROM throughput WHERE model = ? AND kind = ? ORDER BY ts DESC LIMIT 20)",
            (model, kind),
        ).fetchone()
        if row is None or not row["s"]:
            return None
        return row["t"] / row["s"]

    def pinned_model(self, key: str) -> dict[str, Any] | None:
        row = self.conn.execute("SELECT * FROM models WHERE key = ?", (key,)).fetchone()
        if row is None:
            return None
        out = dict(row)
        out["info"] = json.loads(out["info"])
        return out

    def pin_model(self, key: str, tag: str, base_url: str, digest: str | None, info: dict[str, Any]) -> None:
        with self.conn:
            self.conn.execute(
                """INSERT INTO models (key, tag, base_url, digest, info, first_seen) VALUES (?, ?, ?, ?, ?, ?)
                   ON CONFLICT(key) DO UPDATE SET tag=excluded.tag, base_url=excluded.base_url,
                       digest=excluded.digest, info=excluded.info""",
                (key, tag, base_url, digest, json.dumps(info, default=str), time.time()),
            )

    def start_run(self, run_id: str, deadline: float | None, env: dict[str, Any]) -> None:
        with self.conn:
            self.conn.execute(
                "INSERT INTO runs (run_id, started_at, deadline, status, env) VALUES (?, ?, ?, 'running', ?)",
                (run_id, time.time(), deadline, json.dumps(env, default=str)),
            )

    def end_run(self, run_id: str, status: str, summary: dict[str, Any]) -> None:
        with self.conn:
            self.conn.execute(
                "UPDATE runs SET ended_at = ?, status = ?, summary = ? WHERE run_id = ?",
                (time.time(), status, json.dumps(summary, default=str), run_id),
            )

    def runs(self) -> list[dict[str, Any]]:
        rows = self.conn.execute("SELECT * FROM runs ORDER BY started_at").fetchall()
        out = []
        for r in rows:
            d = dict(r)
            d["env"] = json.loads(d["env"])
            d["summary"] = json.loads(d["summary"])
            out.append(d)
        return out
