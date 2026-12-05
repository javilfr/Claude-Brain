# Handover (5 Dec 2026, 05:25 UTC): brain overnight programme

The owner stopped the chat at 05:22 UTC to continue in a new lead chat. Everything below is committed on `claude/lucid-bohr-e7opun`.

## Read first
1. `docs/plan/overnight/PROGRAMME.md`: the overnight brief and milestones (v1 11:00 UTC, v2 and start building 13:00, v3 15:00).
2. `docs/plan/overnight/PLAN-v1.md`: the full draft plan (modes 3.1 to 3.8, build items, experiments). Placeholders left: `USES_RESULT` in §3.8, and the e16, e17 and e19 results.
3. `docs/plan/overnight/RESULTS.md`: every measured result so far, with run files in `evals/runs/`.
4. `docs/plan/uses/PLAN.md`: the 500 kinds plan, plus the owner's 05:25 addition (modes for everything, economy and investment).
5. `docs/research/uses/01-usage-evidence.md`: usage shares from published sources (done).

## Stopped mid-way (redo; nothing of these was written to disk)
- Helper building `evals/uses/kinds.jsonl` (500 kinds), `evals/uses/check.py`, `evals/uses/README.md`, `tests/test_uses.py`. Acceptance: `python3 evals/uses/check.py | head -40 && python3 -m unittest tests.test_uses -q`. The folder `evals/uses/` is empty.
- Helper building 9 hidden-graded tasks `ovu-*` (refactor, add tests, codebase question, performance, SQL, CI, Spanish email, decision memo, phone dashboard) with `evals/graders/build_ovu.py` and `tests/test_ovu.py`. Acceptance: `python3 evals/graders/build_ovu.py --check && python3 -m unittest tests.test_ovu -q`.
- Trial runs killed part-way; their finished trials are saved: `evals/runs/e16longA`, `e16longB`, `e17longopus` (long projects, Opus), `e19gateQ`, `e19gateR` (gate tasks). Next: `python3 evals/regrade_kept.py` where kept dirs survive (they were in /tmp and are gone in a new container, so use the saved rows), then `python3 bin/brain learn import-trials` and consolidate.

## Next, in order
1. Rebuild the 500 kinds list and checker (add an economy and investment family and its mode), then reweight from the evidence memo; run `check.py`; fill `USES_RESULT` in PLAN-v1 §3.8.
2. Build the 9 `ovu-*` tasks plus one economy/investment task; run plain vs `candidate` (variant in `evals/variants/`) with `evals/run_whole.py run <name> --split overnight --cloud --save-raw --keep`.
3. Summarise e16, e17 and e19 from `evals/runs/*.jsonl` into RESULTS.md and PLAN-v1.
4. PLAN v1 final pass and a phone page artifact (the earlier brochures: https://claude.ai/artifact/8NaBatLzXboW4qyPWy9Z2o and https://claude.ai/artifact/FJXy82VJE1r7iuvvVpDxJ7, the second to update with results).
5. v2 and build at 13:00 UTC; v3 at 15:00 UTC.

## Standing rules for this work
- Push only to `claude/lucid-bohr-e7opun`; no pull request unless he asks.
- At most 4 helpers at once; verify each helper's acceptance command yourself before committing.
- `memory/`, `owner/`, `stats/`, `playbooks/` change only through `brain learn`.
- Never run `evals/mutate.py` in the live checkout. Never skip a test to get green.
- The hourly heartbeat scheduled task (trig_01X2QU32tNK8zVPBkm7xMWsq) fires into the old chat; the new lead should delete it with delete_trigger and create its own if wanted.
