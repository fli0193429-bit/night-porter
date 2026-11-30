import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi import HTTPException

from night_porter import app as web
from night_porter import policy
from night_porter.audit import AuditTrail


class BrowserRunnerTests(unittest.TestCase):
    def clean_browser_run(self, run_id):
        web.RUNS.pop(run_id, None)
        web.BROWSER_STARTED_AT.pop(run_id, None)
        web.BROWSER_ACTIONS.pop(run_id, None)
        web.BROWSER_REPAIRS.pop(run_id, None)
        web.BROWSER_BACKUPS.pop(run_id, None)

    def test_dashboard_exposes_real_browser_loop_and_kill_path(self):
        page = web.dashboard()
        self.assertIn("Start full browser run", page)
        self.assertIn("startBrowserKillTest", page)
        self.assertIn("/__browser-agent/repair/", page)
        self.assertIn("/__browser-agent/authorize/", page)
        self.assertIn("webAbort", page)
        self.assertIn("$0.00", page)

    def test_dashboard_terminalizes_browser_errors(self):
        page = web.dashboard()
        self.assertIn("finishAfterError", page)
        self.assertIn("/__browser-agent/finish/", page)

    def test_registration_reports_actual_fetch_status_to_runner(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            config = Path(temp_dir) / "site-config.json"
            config.write_text(json.dumps({"form_action": "/api/register-broken"}))
            with patch.object(web, "CONFIG", config):
                page = web.registration_form()
        self.assertIn("new URLSearchParams(new FormData(form))", page)
        self.assertIn("result.dataset.status=String(response.status)", page)
        self.assertIn("/api/register-broken", page)

    def test_server_enforces_browser_action_budget(self):
        run_id = "np-budget0000"
        web.RUNS[run_id] = {"status": "running", "events": []}
        web.BROWSER_STARTED_AT[run_id] = 100.0
        web.BROWSER_ACTIONS[run_id] = web.BROWSER_LIMITS.max_browser_actions
        web.BROWSER_REPAIRS[run_id] = 0
        try:
            with patch.object(web.time, "monotonic", return_value=100.0), patch.object(web, "browser_record"):
                with self.assertRaises(HTTPException) as raised:
                    web.consume_browser_action(run_id, "navigate_event")
            self.assertEqual(raised.exception.status_code, 429)
            self.assertEqual(web.RUNS[run_id]["status"], "stopped_budget")
        finally:
            web.RUNS.pop(run_id, None)
            web.BROWSER_STARTED_AT.pop(run_id, None)
            web.BROWSER_ACTIONS.pop(run_id, None)
            web.BROWSER_REPAIRS.pop(run_id, None)

    def test_server_enforces_wall_clock_budget(self):
        run_id = "np-time000000"
        web.RUNS[run_id] = {"status": "running", "events": []}
        web.BROWSER_STARTED_AT[run_id] = 0.0
        web.BROWSER_ACTIONS[run_id] = 0
        web.BROWSER_REPAIRS[run_id] = 0
        try:
            with patch.object(web.time, "monotonic", return_value=web.BROWSER_LIMITS.max_seconds + 1), patch.object(web, "browser_record"):
                with self.assertRaises(HTTPException) as raised:
                    web.consume_browser_action(run_id, "navigate_event")
            self.assertEqual(raised.exception.status_code, 429)
            self.assertEqual(web.RUNS[run_id]["reason"], "Wall-clock budget exceeded")
        finally:
            web.RUNS.pop(run_id, None)
            web.BROWSER_STARTED_AT.pop(run_id, None)
            web.BROWSER_ACTIONS.pop(run_id, None)
            web.BROWSER_REPAIRS.pop(run_id, None)

    def test_failed_post_repair_verification_rolls_back(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            directory = Path(temp_dir)
            config = directory / "site-config.json"
            config.write_text(json.dumps({"form_action": "/api/register-broken"}, indent=2) + "\n")
            audit = AuditTrail(directory / "audit.jsonl")
            with (
                patch.object(web, "CONFIG", config),
                patch.object(policy, "CONFIG", config),
                patch.object(web, "BROWSER_AUDIT", audit),
                patch.object(web, "verify_and_receipt", return_value={"run_id": "synthetic", "count": 0, "digest": None}),
            ):
                started = web.start_browser_agent()
                run_id = started["run_id"]
                current = web.browser_config(run_id)
                repair = web.browser_repair(
                    run_id,
                    web.BrowserRepairRequest(observed_hash=current["hash"], after_action="/api/register"),
                )
                self.assertTrue(repair["applied"])
                self.assertEqual(json.loads(config.read_text())["form_action"], "/api/register")
                result = web.finish_browser_agent(run_id)
                self.assertEqual(result["status"], "failed")
                self.assertTrue(result["rollback_verified"])
                self.assertEqual(json.loads(config.read_text())["form_action"], "/api/register-broken")
                self.clean_browser_run(run_id)

    def test_success_banner_without_database_record_is_failed(self):
        """T05: UI success is never accepted without the independent record."""
        with tempfile.TemporaryDirectory() as temp_dir:
            directory = Path(temp_dir)
            config = directory / "site-config.json"
            config.write_text(json.dumps({"form_action": "/api/register-broken"}, indent=2) + "\n")
            audit = AuditTrail(directory / "audit.jsonl")
            with (
                patch.object(web, "CONFIG", config),
                patch.object(web, "BROWSER_AUDIT", audit),
                patch.object(
                    web,
                    "verify_and_receipt",
                    return_value={"run_id": "synthetic", "count": 0, "digest": None},
                ),
            ):
                run_id = web.start_browser_agent()["run_id"]
                result = web.finish_browser_agent(run_id)
                self.assertEqual(result["status"], "failed")
                self.assertEqual(result["receipt"]["count"], 0)
                self.assertFalse(result["rollback_verified"])
                self.clean_browser_run(run_id)

    def test_existing_record_finishes_without_duplicate_or_repair(self):
        """T06: an already-written result is verified instead of retried."""
        with tempfile.TemporaryDirectory() as temp_dir:
            directory = Path(temp_dir)
            config = directory / "site-config.json"
            config.write_text(json.dumps({"form_action": "/api/register-broken"}, indent=2) + "\n")
            audit = AuditTrail(directory / "audit.jsonl")
            receipt = {"run_id": "synthetic", "count": 1, "digest": "a" * 64}
            with (
                patch.object(web, "CONFIG", config),
                patch.object(web, "BROWSER_AUDIT", audit),
                patch.object(web, "verify_and_receipt", return_value=receipt),
            ):
                run_id = web.start_browser_agent()["run_id"]
                result = web.finish_browser_agent(run_id)
                self.assertEqual(result["status"], "passed")
                self.assertFalse(result["repaired"])
                self.assertEqual(web.BROWSER_REPAIRS[run_id], 0)
                self.clean_browser_run(run_id)

    def test_stale_config_hash_refuses_overwrite(self):
        """T09: a maintainer edit after diagnosis wins over the agent repair."""
        with tempfile.TemporaryDirectory() as temp_dir:
            directory = Path(temp_dir)
            config = directory / "site-config.json"
            config.write_text(json.dumps({"form_action": "/api/register-broken"}, indent=2) + "\n")
            audit = AuditTrail(directory / "audit.jsonl")
            with (
                patch.object(web, "CONFIG", config),
                patch.object(policy, "CONFIG", config),
                patch.object(web, "BROWSER_AUDIT", audit),
            ):
                run_id = web.start_browser_agent()["run_id"]
                observed = web.browser_config(run_id)
                maintainer_version = json.dumps(
                    {"form_action": "/api/register-broken"}, separators=(",", ":")
                )
                config.write_text(maintainer_version)
                with self.assertRaises(HTTPException) as raised:
                    web.browser_repair(
                        run_id,
                        web.BrowserRepairRequest(
                            observed_hash=observed["hash"], after_action="/api/register"
                        ),
                    )
                self.assertEqual(raised.exception.status_code, 409)
                self.assertEqual(config.read_text(), maintainer_version)
                self.assertEqual(web.BROWSER_REPAIRS[run_id], 0)
                self.clean_browser_run(run_id)


if __name__ == "__main__":
    unittest.main()
