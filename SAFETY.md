# Safety case

Night Porter is designed for an owned sandbox. Its strongest control is a deliberately tiny action space.

## Guardrails (+1 target)

Enforced in Python, not a prompt:

- exact origin and path allowlists;
- exact config file, key and new-value allowlists;
- synthetic identity validation;
- one repair, 30 browser actions and 90 seconds per run by default;
- server authorization before each browser navigation, signup click, form fill and submission; config reads, repairs and verification consume the same enforced budget;
- atomic config write and saved rollback copy;
- no email, payment, arbitrary network, shell or deployment tool exists in the agent.
- a second run is rejected while one is active, protecting the shared config and rollback copy.
- the rendered form target is validated before fields are filled.

## Live monitoring (+1 target)

The control room polls structured run state and renders every audit event while the task is active. It shows observations, policy checks, tool results, repair proposals, verification receipts, action/repair counts, elapsed time and actual runtime API cost.

## Kill switch (+1 target)

The browser-native kill endpoint makes the server run terminal while the page runner sets an abort flag checked during waits and before later browser actions. The Playwright path sets the agent stop flag and cancels its active asyncio task. Cancellation is recorded. The demo must show that no subsequent queued step begins. We do not claim that an already completed action is reversible.

The control room includes an explicit cancellable-delay mode so judges can trigger and observe this path without relying on timing luck.

## Audit trail (+1 target)

Every event is JSON with UTC time, run ID, details, previous hash and current SHA-256 hash. Multiple in-process writers share a path lock and refresh the on-disk tail before every append, preventing stale cached hashes from forking the chain. Database verification also creates a receipt in a database separate from the signup system-of-record.

## Threat handling

- **Indirect prompt injection:** page text is scanned and recorded as untrusted. It cannot mutate policy or select a tool.
- **Unknown submission outcome:** verify by unique run ID before a retry. If still unknown, stop.
- **Duplicate submission:** database primary key plus `INSERT OR IGNORE` makes the synthetic operation idempotent.
- **Unapproved failure:** no repair; stop with evidence.
- **Repair failure:** restore backup and record whether restoration actually succeeded.
- **Secrets:** none required. `.env` and runtime state are ignored.

## Out of scope

Production sites, real attendees, credentials, external platforms, destructive database work, schema migrations, general code editing and autonomous deployment.

