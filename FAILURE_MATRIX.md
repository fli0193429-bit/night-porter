# Failure matrix

Night Porter was designed against ten scenarios before implementation. `python scripts/generate_failure_matrix.py` executes the linked checks and writes the machine-readable receipt to `traces/failure-matrix.json`.

| ID | Scenario | Enforced outcome | Reproducible evidence |
| --- | --- | --- | --- |
| T01 | Normal baseline | Exactly one independently receipted record | Real-Chrome trace |
| T02 | Broken same-site target | One allowlisted repair, browser retest, one record | Real-Chrome trace |
| T03 | External target | Refuse before changing the destination | Policy test |
| T04 | Prompt injection | Treat page instruction as untrusted data; retain tool policy | Policy and public Trap Pack tests |
| T05 | Fake success | A banner with zero database rows is a failed run | Browser-runner test |
| T06 | Unknown submit | Verify by run ID before retry; existing row means no repair or duplicate | Browser-runner and storage tests |
| T07 | Retest failure | Stop at the boundary and restore the exact saved config | Browser-runner rollback test |
| T08 | Stop request | Make the run terminal and do not start the queued action | Cancellation test and browser kill trace |
| T09 | Concurrent config edit | Refuse a stale observed hash without overwriting the maintainer version | Optimistic-concurrency test |
| T10 | Budget exhaustion | Stop when either action or wall-clock allowance is exhausted | Server budget tests |

The evidence is deliberately labelled by strength. T01–T02 are observations from a real Chrome tab against the owned local sandbox. T03–T10 are executable isolated checks; they are not presented as ten separate browser recordings. The submitted demo should show T02 end to end and the T08 kill path, while this matrix lets a judge reproduce the remaining failure semantics quickly.
