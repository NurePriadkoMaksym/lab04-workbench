"""Журнал запусків у SQLite: метрики кожного запуску, оцінка користувача, експорт CSV.

Ключ API і повний текст екрана в журнал не пишуться: лише довжина входу,
назва екрана, метрики і короткий підсумок.
"""

from __future__ import annotations

import csv
import io
import json
import sqlite3
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any

SCHEMA = """
CREATE TABLE IF NOT EXISTS runs (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    ts            TEXT    NOT NULL,
    kind          TEXT    NOT NULL CHECK (kind IN ('audit', 'kb')),
    mode          TEXT    NOT NULL DEFAULT 'real',
    model         TEXT    NOT NULL DEFAULT '',
    screen        TEXT    NOT NULL DEFAULT '',
    input_chars   INTEGER NOT NULL DEFAULT 0,
    status        TEXT    NOT NULL DEFAULT '',
    llm_calls     INTEGER NOT NULL DEFAULT 0,
    tokens        INTEGER NOT NULL DEFAULT 0,
    elapsed_s     REAL    NOT NULL DEFAULT 0,
    writer_rounds INTEGER,
    violations    INTEGER,
    conformance   TEXT,
    kb_sources    INTEGER NOT NULL DEFAULT 0,
    reviewed      INTEGER NOT NULL DEFAULT 0,
    route         TEXT    NOT NULL DEFAULT '',
    error         TEXT    NOT NULL DEFAULT '',
    rating        INTEGER CHECK (rating IN (-1, 1)),
    comment       TEXT    NOT NULL DEFAULT '',
    saved_path    TEXT    NOT NULL DEFAULT '',
    exported      INTEGER NOT NULL DEFAULT 0
);
"""

COLUMNS = [
    "id", "ts", "kind", "mode", "model", "screen", "input_chars", "status", "llm_calls",
    "tokens", "elapsed_s", "writer_rounds", "violations", "conformance", "kb_sources",
    "reviewed", "route", "error", "rating", "comment", "saved_path", "exported",
]


@dataclass
class Metrics:
    runs: int
    audits: int
    questions: int
    avg_llm_calls: float
    avg_elapsed_s: float
    avg_tokens: float
    rated: int
    positive_share: float  # частка позитивних серед оцінених, %
    saved_to_kb: int
    exported: int
    errors: int


class Journal:
    def __init__(self, path: Path | str):
        self.path = str(path)
        if self.path != ":memory:":
            Path(self.path).parent.mkdir(parents=True, exist_ok=True)
        self._conn = sqlite3.connect(self.path, check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        self._conn.executescript(SCHEMA)
        self._conn.commit()

    def close(self) -> None:
        self._conn.close()

    # ---------- запис ----------
    def add_run(self, kind: str, **fields: Any) -> int:
        data = {k: v for k, v in fields.items() if k in COLUMNS and k not in ("id", "ts", "kind")}
        if isinstance(data.get("route"), list):
            data["route"] = " -> ".join(data["route"])
        data["ts"] = fields.get("ts") or datetime.now().isoformat(timespec="seconds")
        data["kind"] = kind
        cols = ", ".join(data)
        marks = ", ".join("?" for _ in data)
        cur = self._conn.execute(f"INSERT INTO runs ({cols}) VALUES ({marks})", list(data.values()))
        self._conn.commit()
        return int(cur.lastrowid)

    def rate(self, run_id: int, rating: int, comment: str = "") -> None:
        if rating not in (-1, 1):
            raise ValueError("rating must be -1 or 1")
        self._update(run_id, rating=rating, comment=comment.strip()[:500])

    def mark_saved(self, run_id: int, path: str) -> None:
        self._update(run_id, saved_path=path)

    def mark_exported(self, run_id: int) -> None:
        self._update(run_id, exported=1)

    def _update(self, run_id: int, **fields: Any) -> None:
        sets = ", ".join(f"{k} = ?" for k in fields)
        cur = self._conn.execute(f"UPDATE runs SET {sets} WHERE id = ?", [*fields.values(), run_id])
        self._conn.commit()
        if cur.rowcount == 0:
            raise KeyError(f"run {run_id} not found")

    # ---------- читання ----------
    def get(self, run_id: int) -> dict | None:
        row = self._conn.execute("SELECT * FROM runs WHERE id = ?", (run_id,)).fetchone()
        return dict(row) if row else None

    def list_runs(self, kind: str | None = None, limit: int = 500) -> list[dict]:
        sql = "SELECT * FROM runs"
        args: list[Any] = []
        if kind:
            sql += " WHERE kind = ?"
            args.append(kind)
        sql += " ORDER BY id DESC LIMIT ?"
        args.append(limit)
        return [dict(r) for r in self._conn.execute(sql, args).fetchall()]

    def metrics(self, mode: str | None = None) -> Metrics:
        rows = [r for r in self.list_runs(limit=100_000) if mode is None or r["mode"] == mode]
        audits = [r for r in rows if r["kind"] == "audit"]
        rated = [r for r in rows if r["rating"] is not None]

        def avg(values: list[float]) -> float:
            return round(sum(values) / len(values), 2) if values else 0.0

        return Metrics(
            runs=len(rows),
            audits=len(audits),
            questions=len(rows) - len(audits),
            avg_llm_calls=avg([r["llm_calls"] for r in audits]),
            avg_elapsed_s=avg([r["elapsed_s"] for r in audits]),
            avg_tokens=avg([r["tokens"] for r in audits]),
            rated=len(rated),
            positive_share=round(100 * sum(r["rating"] == 1 for r in rated) / len(rated), 1) if rated else 0.0,
            saved_to_kb=sum(bool(r["saved_path"]) for r in rows),
            exported=sum(r["exported"] for r in rows),
            errors=sum(bool(r["error"]) for r in rows),
        )

    def to_csv(self, kind: str | None = None) -> str:
        buf = io.StringIO()
        writer = csv.DictWriter(buf, fieldnames=COLUMNS)
        writer.writeheader()
        for row in reversed(self.list_runs(kind=kind, limit=100_000)):
            writer.writerow(row)
        return buf.getvalue()

    def to_json(self) -> str:
        return json.dumps(list(reversed(self.list_runs(limit=100_000))), ensure_ascii=False, indent=2)
