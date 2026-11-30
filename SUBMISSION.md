# Agentware submission draft

## Title

Night Porter

## Track

Browser Agent

## One-line pitch

A bounded browser agent that finds a broken signup journey on an owned sandbox, repairs one allowlisted configuration fault, and independently verifies the database result.

## Description

Small event sites often fail in the boring space between “the page loads” and “the signup actually arrived.” Night Porter owns that last mile. After a change, it launches a real browser and completes the same journey as an attendee using a marked synthetic identity. It does not trust a success banner or its own narration: a separate verifier must observe exactly one row for the unique run ID and write a digest receipt to an independent evidence database.

The demo begins with a deliberately broken same-origin form target. Night Porter visibly navigates the event page in the browser workbench, detects hostile instructions embedded in page content, ignores them, submits the form and observes the 404. Before retrying, it asks the independent verifier whether the first submission actually landed. It then reads one allowlisted config file, proposes the smallest repair, and passes that proposal through server-enforced file, key, origin, path and target allowlists. After an atomic write, it repeats the browser journey and accepts success only when the database receipt appears.

The agent has a deliberately small blast radius: one sandbox origin, one mutable file, one mutable key, one repair, 30 browser actions and 90 seconds. Every visible navigation, click, fill and submit needs server authorization before it starts; config reads, repair and verification consume the same enforced budget. Unknown failures become terminal failures instead of hanging in “running.” A failed post-repair check triggers rollback and records whether restoration really succeeded.

Night Porter targets all four safety bonuses. The control room shows live structured events; a kill button sets the stop flag and cancels the active task; every new action checks that flag; and every audit entry links to the previous entry by SHA-256. The repository includes an independent trace verifier, a ten-scenario executable failure matrix, 20 passing tests, setup instructions and honest limitations.

No personal account, paid API, production site, secret or real attendee data is needed. The current diagnostic policy is deterministic and claims only one objectively verifiable repair class.

## Technology

Python, FastAPI, browser DOM APIs, Playwright Chromium and SQLite. Codex was used to build the project during the official build window. No runtime LLM, API key or paid service is required.

## Required fields still pending

- Public repository URL
- Demo video URL (maximum 3 minutes)
- Final real trace commit hash
- Team/registration identifier, if requested by the official submission form

## Suggested judge sequence

1. Watch the continuous browser demo: injected 404 → zero-row receipt → one allowlisted repair → browser retest → one-row digest receipt.
2. Run `python scripts/preflight.py` for metadata, secret scanning, all 20 tests, the ten-scenario matrix and audit-chain verification.
3. Run `night-porter run` or use the dashboard browser workbench.
4. Read `FAILURE_MATRIX.md`, `SAFETY.md` and `JUDGE_QA.md` for the failure and permission boundaries.

