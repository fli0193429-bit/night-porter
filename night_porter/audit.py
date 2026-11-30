from __future__ import annotations

import hashlib
import json
import threading
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


class AuditTrail:
    """Append-only JSONL with a simple hash chain for tamper evidence."""

    _locks_guard = threading.Lock()
    _path_locks: dict[str, threading.Lock] = {}

    def __init__(self, path: Path):
        self.path = path
        key = str(path.resolve())
        with self._locks_guard:
            self._lock = self._path_locks.setdefault(key, threading.Lock())

    def _latest_hash(self) -> str:
        if not self.path.exists():
            return "0" * 64
        lines = [line for line in self.path.read_text().splitlines() if line.strip()]
        return json.loads(lines[-1])["hash"] if lines else "0" * 64

    def record(self, run_id: str, event: str, **details: Any) -> dict[str, Any]:
        with self._lock:
            previous = self._latest_hash()
            body = {
                "ts": datetime.now(timezone.utc).isoformat(),
                "run_id": run_id,
                "event": event,
                "details": details,
                "previous_hash": previous,
            }
            canonical = json.dumps(body, sort_keys=True, separators=(",", ":"))
            body["hash"] = hashlib.sha256(canonical.encode()).hexdigest()
            self.path.parent.mkdir(parents=True, exist_ok=True)
            with self.path.open("a", encoding="utf-8") as stream:
                stream.write(json.dumps(body, sort_keys=True) + "\n")
            return body

