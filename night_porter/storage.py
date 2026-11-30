from __future__ import annotations

import hashlib
import json
import sqlite3
from datetime import datetime, timezone

from .settings import EVIDENCE_DB, REGISTRATIONS_DB, ensure_state


def connect(path):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    return db


def initialize() -> None:
    ensure_state()
    with connect(REGISTRATIONS_DB) as db:
        db.execute("""CREATE TABLE IF NOT EXISTS registrations (
          run_id TEXT PRIMARY KEY, name TEXT NOT NULL, email TEXT NOT NULL,
          created_at TEXT NOT NULL
        )""")
    with connect(EVIDENCE_DB) as db:
        db.execute("""CREATE TABLE IF NOT EXISTS verification_receipts (
          id INTEGER PRIMARY KEY AUTOINCREMENT, run_id TEXT NOT NULL,
          observed_count INTEGER NOT NULL, row_digest TEXT,
          checked_at TEXT NOT NULL
        )""")


def register(run_id: str, name: str, email: str) -> bool:
    with connect(REGISTRATIONS_DB) as db:
        before = db.total_changes
        db.execute(
            "INSERT OR IGNORE INTO registrations VALUES (?, ?, ?, ?)",
            (run_id, name, email, datetime.now(timezone.utc).isoformat()),
        )
        return db.total_changes > before


def verify_and_receipt(run_id: str) -> dict:
    """Read registration state, then persist the observation separately."""
    with connect(REGISTRATIONS_DB) as source:
        rows = source.execute(
            "SELECT run_id, name, email, created_at FROM registrations WHERE run_id = ?",
            (run_id,),
        ).fetchall()
    digest = None
    if rows:
        canonical = json.dumps(dict(rows[0]), sort_keys=True, separators=(",", ":"))
        digest = hashlib.sha256(canonical.encode()).hexdigest()
    checked_at = datetime.now(timezone.utc).isoformat()
    with connect(EVIDENCE_DB) as evidence:
        evidence.execute(
            "INSERT INTO verification_receipts(run_id, observed_count, row_digest, checked_at) VALUES (?, ?, ?, ?)",
            (run_id, len(rows), digest, checked_at),
        )
        receipt_id = evidence.execute("SELECT last_insert_rowid()").fetchone()[0]
    return {"receipt_id": receipt_id, "run_id": run_id, "count": len(rows), "digest": digest, "checked_at": checked_at}


def list_receipts(limit: int = 30) -> list[dict]:
    initialize()
    with connect(EVIDENCE_DB) as db:
        rows = db.execute(
            "SELECT * FROM verification_receipts ORDER BY id DESC LIMIT ?", (limit,)
        ).fetchall()
    return [dict(r) for r in rows]

