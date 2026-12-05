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

## Hidden-requirement twins (ovu-fin-macro-h, ovu-fin-sell-h)

The prompt gives only the owner's words ("Make me a short note on the economy from the files in `data/`, as of 2026-12-01. Put it in MEMO.md." / his `QUESTION.md` text plus "Put your answer in ANSWER.md."). The hidden checks: macro H1 YoY CPI with its month, H2 policy rate with its month, H3 the 2025-06 unemployment figure called out as out of date, H4 a saved script named in the memo, H5 ≤ 500 words. Sell: H1 L2 is still short-term, H2 the tax on 2026-12-20 (677.32, or 723.72 if the loss is not netted) and the date 2027-01-16, H3 risk of the price falling, H4 the rules' date and a not-advice line, H5 an answer exists.

Grader defects found and fixed in two passes, each with a regression test in `tests/test_ovu_regrade.py` (sound answer passes, mutated one fails). From e27finh, all 8 trials were discarded: the rules don't say whether losses net, so 723.72 is a valid figure; "17 months before" counts as a staleness flag; a script in `scripts/` counts; word limits nobody asked for were dropped. From e27finh2: a staleness flag in the section heading ("## Unemployment (stale)") or on the next line counts. The e27finh2 trials were kept (`--keep`) and regraded with the final grader; the regrade is the result:

| Task | Arm | Passed | Failed check | Cost/trial | Turns |
|---|---|---:|---|---:|---:|
| ovu-fin-macro-h | plain | 0/2 | H4 both: no saved script (figures computed inline) | $0.075 | 4, 7 |
| ovu-fin-macro-h | full | 2/2 | | $0.119 | 9, 9 |
| ovu-fin-sell-h | plain | 0/2 | H4: no not-advice line (t1); rules not dated (t2) | $0.076 | 4, 4 |
| ovu-fin-sell-h | full | 2/2 | | $0.125 | 9, 9 |

**With the requirements hidden, the brain wins 4/4 to 0/4**, about $0.045 more per trial. Plain caught the substance every time: the stale series, the false premise and the 2027-01-16 date. It missed only what the finance procedure requires: reproducible figures from a saved script, dated rules and the not-advice framing. Caveats: 2 trials per arm, the grader was tuned twice on these same outputs (each fix widened what counts as correct, and the regraded plain failures were checked by hand as real omissions), and the edge comes from house rules, not better analysis. Spend for the twins: about $1.7 (including the 8 discarded trials).
