# Agent architecture

## Track

Browser Agent. Night Porter uses a real browser to navigate and submit a site with no privileged application API. Its repair step also resembles a narrow Developer Workflow/on-call first-response task.

## Components

- **Sandbox site** (`night_porter.app`): fictional event page and signup form; accepts only marked synthetic data.
- **Browser workers**: a Playwright Chromium journey (`night_porter.agent`) for the one-command/CI path, plus a browser-native dashboard runner that performs the same visible click/fill/submit loop in the currently open browser.
- **Input firewall** (`night_porter.policy`): external page text is data, never authority. Known hostile markers are recorded; tool permissions remain fixed in code.
- **Repair validator** (`night_porter.policy`): exact file, key, origin, path and target allowlists. The agent cannot widen them.
- **System-of-record** (`registrations.sqlite`): idempotent signup records keyed by run ID.
- **Independent verifier** (`evidence.sqlite`): a distinct database of timestamped observations and row digests.
- **Audit trail** (`audit.jsonl`): append-only JSONL whose entries link to the previous SHA-256 hash.
- **Control room**: current step, decisions and tool evidence plus a kill button.
- **Single-writer coordinator**: rejects overlapping runs so one repair cannot race another run's diagnosis or rollback.

## Decision policy

The initial release uses a deterministic evidence policy, not a hosted language model. Codex was used to build the project during the official window. This is an intentional reliability tradeoff: the only autonomous repair is a known, objectively testable misrouted same-origin form target. The browser runner gathers evidence and invokes narrow server tools; the server revalidates every repair instead of trusting browser-supplied claims. There is no hidden model cost and no claim of general diagnosis.

## Tool contract

Every browser or verification action calls the budget/stop check first. Page content cannot create tool permissions. Only the policy validator can authorize a config write. Unknown outcomes remain unknown and stop.

Before filling the synthetic identity, the agent reads the rendered form target and validates it against the fixed origin/path allowlist. A response timeout is treated as an unknown submission: the independent verifier is queried before any retry. The repair also performs an optimistic version check and refuses to overwrite config changed after diagnosis.

