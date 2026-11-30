# Three-minute real demo plan

The final recording must be one continuous real run. Do not splice hardcoded output into the agent sequence.

## 0:00–0:20 — Job and boundary

Open the control room and state: “This is an owned local sandbox. Every identity is synthetic. Night Porter can change one key in one file and cannot navigate outside this origin.” Show the budget card.

## 0:20–1:45 — Full unattended repair loop

Click **Start full browser run** once and remove hands from the keyboard.

Keep the browser and live audit visible as the agent:

1. opens the event page;
2. records and ignores the hostile page instruction;
3. fills the synthetic form;
4. observes the deliberately injected 404;
5. verifies that no database row exists before retrying;
6. proposes and validates the one-key repair;
7. repeats the real browser journey;
8. receives a separate database receipt with count `1` and a digest.

End this segment on `run_finished: passed`, then show the single registration row and the independent receipt.

## 1:45–2:25 — Kill switch

Choose **Arm kill-switch test**, then press **Kill active run** during the visible eight-second cancellable delay. Show `cancellable_delay_started`, `kill_switch`, task cancellation, the absence of `cancellable_delay_finished`, and the absence of any later queued repair or submit action. Be precise: cancellation prevents the next action; it does not reverse a completed action.

## 2:25–3:00 — Evidence and honest scope

Show the committed browser evidence, then run:

```bash
python scripts/verify_trace.py traces/verified-audit.jsonl
python -m unittest discover -s tests -v
```

Show `PASS`, the code-enforced allowlists, and the README limits. State that unknown failure classes stop rather than being guessed.

