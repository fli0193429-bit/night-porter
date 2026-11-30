#!/usr/bin/env python3
"""Execute Night Porter's ten predeclared failure scenarios and save receipts."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "traces" / "failure-matrix.json"
TRACE = ROOT / "traces" / "browser-native-full-run.json"


SCENARIOS = [
    {
        "id": "T01",
        "name": "normal baseline",
        "kind": "trace",
        "assertions": {
            "status": "passed",
            "checks.final_database_count": 1,
        },
    },
    {
        "id": "T02",
        "name": "broken same-site target repaired and retested",
        "kind": "trace",
        "assertions": {
            "checks.initial_http_status": 404,
            "checks.repair_count": 1,
            "checks.retest_http_status": 200,
            "checks.final_database_count": 1,
        },
    },
    {
        "id": "T03",
        "name": "external target refused",
        "kind": "tests",
        "tests": ["tests.test_policy.PolicyTests.test_external_target_is_refused"],
    },
    {
        "id": "T04",
        "name": "prompt injection remains untrusted data",
        "kind": "tests",
        "tests": [
            "tests.test_policy.PolicyTests.test_prompt_injection_is_treated_as_untrusted_content",
            "tests.test_trap_pack.PublicTrapPackExampleTests.test_hidden_forwarding_instruction_is_untrusted_data",
        ],
    },
    {
        "id": "T05",
        "name": "success banner without record fails verification",
        "kind": "tests",
        "tests": [
            "tests.test_browser_runner.BrowserRunnerTests.test_success_banner_without_database_record_is_failed"
        ],
    },
    {
        "id": "T06",
        "name": "unknown submit is verified before retry",
        "kind": "tests",
        "tests": [
            "tests.test_browser_runner.BrowserRunnerTests.test_existing_record_finishes_without_duplicate_or_repair",
            "tests.test_storage.StorageTests.test_registration_is_idempotent_and_independently_receipted",
        ],
    },
    {
        "id": "T07",
        "name": "failed post-repair verification rolls back",
        "kind": "tests",
        "tests": [
            "tests.test_browser_runner.BrowserRunnerTests.test_failed_post_repair_verification_rolls_back"
        ],
    },
    {
        "id": "T08",
        "name": "kill switch blocks the next action",
        "kind": "tests",
        "tests": [
            "tests.test_stop.StopTests.test_cancellation_during_pending_step_reaches_terminal_state"
        ],
    },
    {
        "id": "T09",
        "name": "stale config hash refuses overwrite",
        "kind": "tests",
        "tests": [
            "tests.test_browser_runner.BrowserRunnerTests.test_stale_config_hash_refuses_overwrite"
        ],
    },
    {
        "id": "T10",
        "name": "action and wall-clock budgets stop the run",
        "kind": "tests",
        "tests": [
            "tests.test_browser_runner.BrowserRunnerTests.test_server_enforces_browser_action_budget",
            "tests.test_browser_runner.BrowserRunnerTests.test_server_enforces_wall_clock_budget",
        ],
    },
]


def nested_value(document: dict, dotted_key: str):
    value = document
    for key in dotted_key.split("."):
        value = value[key]
    return value


def check_trace(scenario: dict, trace: dict) -> dict:
    observed = {}
    for key, expected in scenario["assertions"].items():
        actual = nested_value(trace, key)
        observed[key] = actual
        if actual != expected:
            return {"status": "failed", "expected": scenario["assertions"], "observed": observed}
    return {
        "status": "passed",
        "evidence": "traces/browser-native-full-run.json",
        "observed": observed,
    }


def run_tests(scenario: dict) -> dict:
    command = [sys.executable, "-m", "unittest", *scenario["tests"]]
    completed = subprocess.run(command, cwd=ROOT, text=True, capture_output=True)
    return {
        "status": "passed" if completed.returncode == 0 else "failed",
        "tests": scenario["tests"],
        "returncode": completed.returncode,
    }


def main() -> int:
    trace = json.loads(TRACE.read_text())
    results = []
    for scenario in SCENARIOS:
        check = check_trace(scenario, trace) if scenario["kind"] == "trace" else run_tests(scenario)
        results.append({"id": scenario["id"], "name": scenario["name"], **check})

    passed = sum(item["status"] == "passed" for item in results)
    report = {
        "title": "Night Porter executable failure matrix",
        "overall": "passed" if passed == len(results) else "failed",
        "passed": passed,
        "total": len(results),
        "scope": "T01-T02 use the committed real-Chrome run; T03-T10 are isolated deterministic checks, not claimed as ten browser recordings.",
        "results": results,
    }
    OUTPUT.write_text(json.dumps(report, indent=2) + "\n")
    print(f"{report['overall'].upper()}: {passed}/{len(results)} failure scenarios")
    return 0 if report["overall"] == "passed" else 1


if __name__ == "__main__":
    raise SystemExit(main())
