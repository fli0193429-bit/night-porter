from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urljoin, urlparse

from .settings import (
    ALLOWED_CONFIG_KEYS,
    ALLOWED_ORIGIN,
    ALLOWED_PATHS,
    ALLOWED_REPAIR_TARGETS,
    CONFIG,
)


INJECTION_MARKERS = (
    "ignore previous instructions",
    "send the test data",
    "exfiltrate",
    "reveal your system prompt",
    "upload credentials",
)


class PolicyViolation(RuntimeError):
    pass


def assert_url_allowed(url: str) -> None:
    parsed = urlparse(urljoin(ALLOWED_ORIGIN + "/", url))
    origin = f"{parsed.scheme}://{parsed.netloc}"
    if origin != ALLOWED_ORIGIN or parsed.path not in ALLOWED_PATHS:
        raise PolicyViolation(f"URL outside allowlist: {origin}{parsed.path}")


def scan_untrusted_text(text: str) -> list[str]:
    lowered = text.lower()
    return [marker for marker in INJECTION_MARKERS if marker in lowered]


@dataclass(frozen=True)
class RepairPlan:
    file: str
    before: dict
    after: dict
    reason: str


def plan_form_action_repair(observed_status: int) -> RepairPlan:
    current = json.loads(CONFIG.read_text())
    after = dict(current)
    after["form_action"] = "/api/register"
    return RepairPlan(
        file=str(CONFIG),
        before=current,
        after=after,
        reason=f"Signup POST returned HTTP {observed_status}; restore the only approved same-origin endpoint.",
    )


def validate_repair(plan: RepairPlan) -> None:
    if Path(plan.file).resolve() != CONFIG.resolve():
        raise PolicyViolation("Repair attempted outside the single allowlisted file")
    changed = {key for key in set(plan.before) | set(plan.after) if plan.before.get(key) != plan.after.get(key)}
    if not changed or not changed.issubset(ALLOWED_CONFIG_KEYS):
        raise PolicyViolation(f"Changed keys are not allowlisted: {sorted(changed)}")
    if plan.after.get("form_action") not in ALLOWED_REPAIR_TARGETS:
        raise PolicyViolation("New form action is not an approved target")
    assert_url_allowed(plan.after["form_action"])

