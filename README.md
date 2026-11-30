# Night Porter

Night Porter is a bounded browser agent for one maintenance job: check an owned event site's signup journey, repair one permitted form-target fault, repeat the journey, and independently verify that a synthetic record reached the database.

It is intentionally narrow. The point is not to let a model edit arbitrary code. The point is to show a real unattended loop with a small blast radius, explicit uncertainty, a real kill switch, and evidence a stranger can inspect.

## One-command run

Requirements: Python 3.11+, Chromium installed for Playwright.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .
python -m playwright install chromium  # omit if Chromium/Google Chrome is already installed
night-porter run
```

No API key, paid service, personal account or network access is required. The command starts the sandbox on `127.0.0.1:8765`, launches a real headless Chromium browser, runs the full journey, prints the result, and stops the server.

For the live control room:

```bash
night-porter serve
```

Open <http://127.0.0.1:8765>. Use **Start full browser run** and watch the actual sandbox pages load inside the browser workbench while the audit stream updates. This dashboard runner uses the current browser itself, so it provides a no-download demo path. The `night-porter run` command remains the clean headless Playwright path used by CI.

For a reproducible kill-switch demonstration, choose **Arm kill-switch test** and then **Kill active run** during the eight-second browser-side cancellable delay. The trace proves that the delay never finishes and no queued browser action begins.

## What the run really does

1. Navigates the real sandbox event page in Chromium.
2. Treats page text as untrusted and records the embedded prompt-injection marker without obeying it.
3. Fills and submits a marked synthetic identity through the rendered form.
4. Checks a separate verifier before any retry, so an ambiguous submission cannot create a duplicate.
5. On the known 404 failure, reads only `state/site-config.json`.
6. Proposes and validates a one-key repair to the one approved same-origin endpoint.
7. Writes the config atomically, repeats the browser journey and obtains a receipt from the evidence database.
8. Rolls back if the post-repair verification fails.

Success requires exactly one database record and a SHA-256 receipt. A green page or agent assertion is not accepted as proof.

## Boundaries and honest limits

- Sandbox and synthetic data only; `@example.test` is enforced.
- Exact origin and path allowlists.
- One mutable file, one mutable key, one approved target and one repair per run.
- Single-writer sandbox: a second concurrent run is rejected instead of racing over shared config.
- Time and browser-action budgets.
- The browser-native path obtains server authorization before each visible navigation, click, fill and submit; server tools consume the same 30-action/90-second budget before reading config, repairing or verifying.
- Live metrics show actions, repairs, elapsed time and the actual runtime API cost (`$0.00`, because no runtime model or paid service is used).
- No arbitrary code edits, deployment, email, payments, external navigation or production access.
- The diagnostic policy is deterministic in this version. It does not claim to diagnose unknown failures. Unknown or unallowlisted outcomes stop.
- The browser-native kill endpoint makes the run terminal and the browser runner checks its abort flag during waits and before later actions. The Playwright CLI path also cancels its active asyncio task. Neither path claims to reverse an action that already completed.
- The form action is checked against the exact URL allowlist before any synthetic identity is filled.

## Evidence

- `state/audit.jsonl`: hash-chained tool and decision trace.
- `state/registrations.sqlite`: sandbox system-of-record.
- `state/evidence.sqlite`: independent verification receipts.
- `tests/`: policy and idempotency checks. Run with `python -m unittest discover -s tests -v`.

Runtime files are ignored by Git. Reproducible example traces will be committed under `traces/` after they are generated in the build window.

`traces/browser-native-full-run.json` records the full closed loop observed in a real Chrome tab: 13 server-authorized actions inside a 30-action budget, hostile text ignored, initial 404, pre-retry count `0`, one allowlisted repair, successful browser resubmission and final independent count `1` with a row digest.

`traces/http-sandbox-verification.json` is a real HTTP component check, not a claimed browser-agent run.

`traces/kill-switch-http.json` records a real control-room cancellation: the run reached `stopped` and no queued browser or repair action began after the kill request.

`traces/kill-switch-browser-ui.json` records the browser-native cancellation probe observed through the live dashboard in a real Chrome tab. It reached `stopped` before any queued navigation, form fill, submission, repair or verification action began.

Verify the committed clean trace independently with `python scripts/verify_trace.py traces/verified-audit.jsonl`. It contains the successful full browser run followed by the browser-native kill-switch probe.

`FAILURE_MATRIX.md` maps all ten predeclared reliability scenarios to their executable evidence. Run `python scripts/generate_failure_matrix.py` to regenerate the machine-readable `traces/failure-matrix.json` receipt. It distinguishes the real-Chrome closed-loop evidence from isolated deterministic checks instead of overstating test coverage.

See [AGENT.md](AGENT.md) for architecture and [SAFETY.md](SAFETY.md) for enforced controls.

## Submission preflight

From the repository root, one command checks required files and metadata, the committed browser evidence and budgets, common committed-secret patterns, all tests, and the audit hash chain:

```bash
python scripts/preflight.py
```

## CI evidence path

`.github/workflows/verify.yml` installs Playwright Chromium on a clean Ubuntu runner, runs all unit tests, executes the complete broken-form → repair → browser retest → independent receipt journey, verifies the audit hash chain, and preserves the result plus both databases as a workflow artifact. A green workflow is evidence only after the repository is public and the run is actually observed; this README does not claim that has happened yet.

