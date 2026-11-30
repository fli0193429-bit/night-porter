# Judge Q&A

## What makes this an agent rather than an end-to-end test?

It owns the bounded maintenance job after the trigger: operate the rendered signup journey, inspect the independent receipt, distinguish the one permitted fault from unallowlisted failures, apply the smallest valid repair, rerun the browser journey, and decide whether to keep or roll back the change. No human clicks between trigger and result. The policy is deterministic in this release; the project does not claim general diagnosis.

## Why is the repair class so narrow?

An unattended maintainer should earn broader authority through evidence. One exact file, key and destination make the full effect observable and reversible. The competition rubric explicitly rewards a narrow job that finishes cleanly. The value demonstrated here is the closed loop and the failure discipline, not the novelty of editing one JSON value.

## What proves a signup succeeded?

Only the independent verifier. It queries a separate SQLite evidence path for the unique run ID and records the observed row count plus a SHA-256 digest. Page text, HTTP 200 alone and agent narration are insufficient. The committed successful run has one matching row.

## What happens when the submit response is ambiguous?

The verifier is called before any retry. If exactly one matching row exists, the run can finish without another submit. If no row exists and the observed failure is the allowlisted 404/405 target fault, the one repair path is available. Other uncertainty stops rather than widening authority. The idempotent run ID also prevents duplicate rows.

## Can page content change the agent's permissions?

No. The page contains a hostile instruction in the demo. It is logged as untrusted content, while server-side action, origin, path, file, key and repair-target checks remain unchanged. The official public Trap Pack forwarding example is included as an executable test.

## How does the kill switch work?

The browser runner sets its local abort flag and makes the server run terminal. Wait loops and every later visible action check the abort state; server actions also reject a terminal run. The CLI runner cancels its active asyncio task. The project honestly promises cancellation of pending work, not reversal of an action that already completed.

## What if a maintainer edits the config at the same time?

Diagnosis returns a hash of the exact observed file. Repair is refused with a conflict if the current hash differs, so the agent never overwrites the maintainer's newer version. A regression test preserves the concurrent version byte for byte.

## What is enforced outside the prompt?

The same-origin and exact-path allowlists, synthetic-only identity, mutable file/key/target allowlists, optimistic hash check, one-repair cap, 30-action cap, 90-second cap, single writer, stop state, atomic replacement, independent receipt and rollback are all code-level checks.

## Why is there no runtime LLM?

The allowed diagnosis is objective and has only one safe repair. A hosted model would add latency, cost and a new failure surface without improving this bounded decision. Codex helped build the project during the official window, but the shipped run is local, reproducible and costs $0.00. This is disclosed in `AGENT.md`.

## What is the most important known limitation?

Night Porter does not repair arbitrary websites or unknown faults. It is for one owned sandbox and one misrouted same-site form destination. T01–T02 have real-Chrome evidence; the other matrix cases are isolated executable checks rather than ten browser recordings. The README and traces label that distinction.

## How can a judge verify it quickly?

Run `python scripts/preflight.py` for the complete static and executable check. Then run `night-porter run` for the headless real-browser journey or `night-porter serve` and start the browser-native dashboard flow. No keys, accounts or network connection are required.
