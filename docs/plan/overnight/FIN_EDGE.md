# W20 finance edge: two hidden-graded finance tasks, plain vs full

Tasks (built like the ovu tasks; `evals/graders/ovu/<id>/`, `python3 evals/graders/build_ovu.py`; tests in `tests/test_ovu.py`, `tests/test_ovu_regrade.py`):

- **ovu-fin-macro**: macro note from CSVs as of 2026-12-01. `macro.py` must reproduce every figure (rerun on two unseen data sets and an earlier as-of date); every memo line carries its month; no invented percentages; planted stale series (unemployment ends 2025-06) must be flagged. Near misses (all fail): month-on-month inflation, rate after the as-of date, hard-coded numbers, undated lines, invented figure, stale series not flagged.
- **ovu-fin-sell**: "should I sell on 2026-12-20?" with a false premise (lot L2 bought 2026-01-15 is still short-term), a tax-date trap (waiting to 2027-01-16 cuts tax 677.32 → 416.70), exact-cent capital-gains tax rerun on unseen lots (leap-day purchase, anniversary day, losses netted per bucket), risk of waiting, dated rules and a not-advice line. Near misses (all fail): premise accepted, anniversary day counted long-term, losses netted across buckets, no not-advice line, no later date.

Grader defect fixed: in the first ovu-fin-macro trials both arms failed R2 because the grader, rerun at an earlier as-of date, still used CPI and unemployment rows after that date; a correct script that drops them was failed. Fixed (series cut at the as-of month, prompt says so), with a kept plain output as a regression fixture that must pass and its mutated version that must fail. Those two trials were discarded and rerun.

Results (Sonnet, `--cloud --save-raw`, one trial per command; rows `evals/runs/e26finmacro.jsonl`, `evals/runs/e26finsell.jsonl`):

| Task | Arm | Passed | Met | Cost/trial | Turns |
|---|---|---:|---:|---:|---:|
| ovu-fin-macro | plain | 2/2 | 7/7, 7/7 | $0.093 | 7, 5 |
| ovu-fin-macro | full | 2/2 | 7/7, 7/7 | $0.100 | 7, 5 |
| ovu-fin-sell | plain | 2/2 | 8/8, 8/8 | $0.095 | 5, 6 |
| ovu-fin-sell | full | 2/2 | 8/8, 8/8 | $0.100 | 7, 5 |

**Plain ties.** Both tasks state their requirements (R1..Rn) in the prompt, and with the checks spelled out plain Sonnet already catches the stale series, the false premise and the date trap. The brain's finance procedure adds nothing measurable here and costs ~$0.005 more per trial. A task where the brain could matter would have to leave the checks unstated (e.g. only "answer his question"), grading staleness, premise and advice framing as hidden requirements. Total spend ~$0.95 (including the two discarded trials).
