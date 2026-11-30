from __future__ import annotations

import json
import os
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STATE = ROOT / "state"
CONFIG = STATE / "site-config.json"
REGISTRATIONS_DB = STATE / "registrations.sqlite"
EVIDENCE_DB = STATE / "evidence.sqlite"
AUDIT_LOG = STATE / "audit.jsonl"


@dataclass(frozen=True)
class Limits:
    max_seconds: int = int(os.getenv("NP_MAX_SECONDS", "90"))
    max_browser_actions: int = int(os.getenv("NP_MAX_BROWSER_ACTIONS", "30"))
    max_repairs: int = int(os.getenv("NP_MAX_REPAIRS", "1"))


BASE_URL = os.getenv("NP_BASE_URL", "http://127.0.0.1:8765").rstrip("/")
ALLOWED_ORIGIN = BASE_URL
ALLOWED_PATHS = {"/", "/event", "/register", "/api/register", "/api/register-broken"}
ALLOWED_CONFIG_KEYS = {"form_action"}
ALLOWED_REPAIR_TARGETS = {"/api/register"}


def ensure_state() -> None:
    STATE.mkdir(parents=True, exist_ok=True)
    if not CONFIG.exists():
        CONFIG.write_text(json.dumps({"form_action": "/api/register-broken"}, indent=2) + "\n")

