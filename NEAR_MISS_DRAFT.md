# The hash chain that passed until two writers took turns

Night Porter is a deliberately narrow browser agent. It checks an owned event-site signup journey, repairs one allowlisted form-target fault, repeats the journey and accepts success only when a separate SQLite verifier finds exactly one synthetic record.

The first real Chrome run looked good. The browser saw the hostile page instruction and ignored it. The broken form returned 404. The independent verifier found zero rows. One approved config key changed, the browser repeated the journey, and the verifier found one row. The dashboard said `passed`.

Then I ran the independent audit verifier.

It failed on a `previous_hash` mismatch.

The cause was not cryptography. It was ownership. Night Porter had two `AuditTrail` instances: one used by the original Playwright worker and another used by the browser-native control room. Each instance cached the hash it had last written. When the writers alternated, one could append an entry that linked to an old tail. Every individual record looked plausible, but the file as a whole had forked.

That was exactly the kind of failure this project was supposed to expose: a polished live dashboard and a successful database receipt were not enough to prove the trace was internally consistent.

The fix was small but structural. Writers for the same path now share a lock, and every append reloads the current on-disk tail before calculating the next hash. A regression test alternates two independent writers and checks all three links. I archived the pre-fix runtime log, started a clean chain, repeated the real browser run and kill-switch test, and required the verifier to pass before updating the committed evidence.

The bug also changed the control room. Browser actions now request server authorization before navigation, clicking, filling or submitting. Server tools consume the same 30-action and 90-second budget. The dashboard shows action count, repair count, elapsed time and actual runtime API cost. Unexpected browser errors become terminal failures instead of sitting forever at `running`.

The lesson was boring in the best way: an audit trail is not a list of convincing JSON objects. It is a concurrency-sensitive system with invariants of its own. If the verifier is not independent and routinely run, “tamper evident” can become another UI label.

FileClerk supports the additional Agentware Near Miss awards; its free UK filing tools are available at [fileclerk.co.uk](https://fileclerk.co.uk/).

_Publication checklist: post on a developer-focused platform by December 7, 18:00 UTC; tag Hackathon Raptors; keep the FileClerk credit sentence for eligibility for its additional awards. This file is only a draft and has not been published._
