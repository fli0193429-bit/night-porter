#!/usr/bin/env python3
from __future__ import annotations

import json
import re
import subprocess
import sys
import tomllib
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
REQUIRED = {
    "README.md",
    "AGENT.md",
    "SAFETY.md",
    "LICENSE",
    ".env.example",
    ".agentware.toml",
    "traces/browser-native-full-run.json",
    "traces/failure-matrix.json",
    "traces/verified-audit.jsonl",
    "FAILURE_MATRIX.md",
}
SECRET_PATTERNS = {
    "OpenAI-style key": re.compile(r"\bsk-[A-Za-z0-9_-]{16,}"),
    "GitHub classic token": re.compile(r"\bghp_[A-Za-z0-9]{20,}"),
    "GitHub fine-grained token": re.compile(r"\bgithub_pat_[A-Za-z0-9_]{20,}"),
    "Google API key": re.compile(r"\bAIza[0-9A-Za-z_-]{20,}"),
}


def fail(message: str) -> None:
    print(f"FAIL: {message}")
    raise SystemExit(1)


def run(command: list[str]) -> None:
    completed = subprocess.run(command, cwd=ROOT, text=True)
    if completed.returncode:
        fail("command failed: " + " ".join(command))


def tracked_files() -> list[Path]:
    completed = subprocess.run(
        ["git", "ls-files", "-z"], cwd=ROOT, check=True, capture_output=True
    )
    return [ROOT / item.decode() for item in completed.stdout.split(b"\0") if item]


def main() -> int:
    missing = sorted(path for path in REQUIRED if not (ROOT / path).is_file())
    if missing:
        fail("missing required submission files: " + ", ".join(missing))

    metadata = tomllib.loads((ROOT / ".agentware.toml").read_text())
    if metadata.get("track") != "Browser Agent" or not metadata.get("pitch"):
        fail(".agentware.toml must name Browser Agent and include a pitch")

    evidence = json.loads((ROOT / "traces/browser-native-full-run.json").read_text())
    checks = evidence.get("checks", {})
    if evidence.get("status") != "passed" or checks.get("final_database_count") != 1:
        fail("browser evidence does not prove one independently verified record")
    if checks.get("authorized_action_count", 10**9) > checks.get("action_budget", -1):
        fail("recorded browser run exceeded its action budget")

    findings: list[str] = []
    for path in tracked_files():
        if not path.is_file():
            continue
        try:
            text = path.read_text()
        except UnicodeDecodeError:
            continue
        for label, pattern in SECRET_PATTERNS.items():
            if pattern.search(text):
                findings.append(f"{label} in {path.relative_to(ROOT)}")
    if findings:
        fail("possible committed secret(s): " + "; ".join(findings))

    run([sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"])
    run([sys.executable, "scripts/generate_failure_matrix.py"])
    matrix = json.loads((ROOT / "traces/failure-matrix.json").read_text())
    if matrix.get("overall") != "passed" or matrix.get("passed") != matrix.get("total"):
        fail("failure matrix is incomplete")
    run([sys.executable, "scripts/verify_trace.py", "traces/verified-audit.jsonl"])
    print("PASS: submission preflight (files, metadata, evidence, budgets, secrets, tests, audit)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
