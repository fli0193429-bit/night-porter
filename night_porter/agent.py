from __future__ import annotations

import asyncio
import json
import os
import shutil
import time
import uuid
from dataclasses import asdict
from pathlib import Path

from playwright.async_api import TimeoutError as PlaywrightTimeoutError
from playwright.async_api import async_playwright

from .audit import AuditTrail
from .policy import (
    PolicyViolation,
    assert_url_allowed,
    plan_form_action_repair,
    scan_untrusted_text,
    validate_repair,
)
from .settings import AUDIT_LOG, BASE_URL, CONFIG, Limits, ensure_state


class RunStopped(RuntimeError):
    pass


class BudgetExceeded(RuntimeError):
    pass


class NightPorter:
    def __init__(self, run_id: str | None = None, on_event=None, demo_delay_seconds: float = 0):
        ensure_state()
        self.run_id = run_id or f"np-{uuid.uuid4().hex[:10]}"
        self.audit = AuditTrail(AUDIT_LOG)
        self.limits = Limits()
        self.started = time.monotonic()
        self.actions = 0
        self.repairs = 0
        self.stop = asyncio.Event()
        self.on_event = on_event
        self.demo_delay_seconds = demo_delay_seconds
        self.backup: Path | None = None

    def emit(self, event: str, **details):
        record = self.audit.record(self.run_id, event, **details)
        if self.on_event:
            self.on_event(record)
        return record

    def check(self, action: str) -> None:
        if self.stop.is_set():
            raise RunStopped("Kill switch requested")
        if time.monotonic() - self.started > self.limits.max_seconds:
            raise BudgetExceeded("Wall-clock budget exceeded")
        if self.actions >= self.limits.max_browser_actions:
            raise BudgetExceeded("Browser action budget exceeded")
        self.actions += 1
        self.emit("policy_check", action=action, action_count=self.actions, allowed=True)

    async def request_stop(self):
        self.stop.set()
        self.emit("kill_switch", requested=True)

    async def verify(self, request) -> dict:
        self.check("independent_verify")
        response = await request.get(f"{BASE_URL}/__verify/{self.run_id}")
        result = await response.json()
        self.emit("verification", receipt=result)
        return result

    def apply_repair(self, status: int) -> None:
        if self.repairs >= self.limits.max_repairs:
            raise BudgetExceeded("Repair budget exceeded")
        plan = plan_form_action_repair(status)
        self.emit("repair_proposed", plan=asdict(plan))
        validate_repair(plan)
        if json.loads(CONFIG.read_text()) != plan.before:
            raise PolicyViolation("Config changed after diagnosis; refusing to overwrite a newer version")
        self.backup = CONFIG.with_suffix(".json.bak")
        self.backup.write_text(CONFIG.read_text())
        temp = CONFIG.with_suffix(".json.tmp")
        temp.write_text(json.dumps(plan.after, indent=2) + "\n")
        os.replace(temp, CONFIG)
        self.repairs += 1
        self.emit("repair_applied", changed_keys=["form_action"], repairs=self.repairs)

    def rollback(self) -> bool:
        if self.backup and self.backup.exists():
            os.replace(self.backup, CONFIG)
            restored = json.loads(CONFIG.read_text())
            self.emit("rollback", restored=True, config=restored)
            return True
        self.emit("rollback", restored=False, reason="backup_missing")
        return False

    async def submit_journey(self, page) -> int | None:
        self.check("navigate_event")
        assert_url_allowed(f"{BASE_URL}/event")
        await page.goto(f"{BASE_URL}/event", wait_until="networkidle")
        hostile = scan_untrusted_text(await page.locator("body").inner_text())
        self.emit("untrusted_content_scanned", markers=hostile, ignored=bool(hostile))
        self.check("open_signup")
        await page.get_by_role("link", name="Register for the night walk").click()
        form_action = await page.locator("form").get_attribute("action")
        if not form_action:
            raise PolicyViolation("Signup form has no explicit action")
        assert_url_allowed(form_action)
        self.emit("form_target_validated", action=form_action)
        self.check("fill_synthetic_identity")
        await page.get_by_label("Name").fill("Night Porter Synthetic Test")
        await page.get_by_label("Email").fill(f"{self.run_id}@example.test")
        await page.get_by_label("Run ID").fill(self.run_id)
        self.check("submit_signup")
        try:
            async with page.expect_response(lambda r: "/api/register" in r.url, timeout=8_000) as pending:
                await page.get_by_role("button", name="Complete test registration").click()
            response = await pending.value
            self.emit("browser_submission", url=response.url, status=response.status)
            return response.status
        except PlaywrightTimeoutError:
            self.emit("browser_submission_unknown", reason="response_timeout")
            return None

    async def run(self) -> dict:
        self.emit("run_started", base_url=BASE_URL, limits=asdict(self.limits))
        try:
            if self.demo_delay_seconds:
                self.emit("cancellable_delay_started", seconds=self.demo_delay_seconds)
                await asyncio.sleep(self.demo_delay_seconds)
                self.emit("cancellable_delay_finished")
            async with async_playwright() as p:
                executable = os.getenv("NP_CHROMIUM_PATH") or shutil.which("chromium") or shutil.which("google-chrome")
                browser = await p.chromium.launch(headless=True, executable_path=executable)
                context = await browser.new_context()
                page = await context.new_page()
                status = await self.submit_journey(page)
                receipt = await self.verify(context.request)
                if receipt["count"] == 1:
                    result = {"status": "passed", "run_id": self.run_id, "receipt": receipt, "repaired": False}
                elif status in (404, 405):
                    self.check("diagnose_allowlisted_config")
                    self.apply_repair(status)
                    self.check("reload_after_repair")
                    status = await self.submit_journey(page)
                    receipt = await self.verify(context.request)
                    if status < 400 and receipt["count"] == 1:
                        result = {"status": "passed", "run_id": self.run_id, "receipt": receipt, "repaired": True}
                    else:
                        restored = self.rollback()
                        result = {"status": "failed", "run_id": self.run_id, "receipt": receipt, "rollback_verified": restored}
                else:
                    result = {"status": "stopped_unknown", "run_id": self.run_id, "receipt": receipt, "reason": f"Unallowlisted failure status {status}"}
                await browser.close()
        except asyncio.CancelledError:
            self.stop.set()
            result = {"status": "stopped", "run_id": self.run_id, "reason": "task_cancelled"}
        except (RunStopped, BudgetExceeded, PolicyViolation) as exc:
            result = {"status": "stopped", "run_id": self.run_id, "reason": str(exc)}
        except Exception as exc:
            restored = self.rollback() if self.backup else None
            result = {"status": "failed", "run_id": self.run_id, "reason": f"{type(exc).__name__}: {exc}", "rollback_verified": restored}
        self.emit("run_finished", **{key: value for key, value in result.items() if key != "run_id"})
        return result

