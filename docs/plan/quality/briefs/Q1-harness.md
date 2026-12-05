# Brief Q1: the quality harness (Opus 5.5, medium)

**Goal.** Score the quality of an output (0–100) and record wall-clock time, so brain and plain can be compared on quality rather than pass/fail. Read `docs/plan/quality/PLAN.md` §1–§3 and `INTERFACE.md`.

**Base and branch.** Base `main`; your branch is `claude/q1-harness`. Push only there; the lead merges.

**Build.**
1. `evals/quality/score.py`:
   - `A(task, out)`: runs the task's checks/check.py in a subprocess with a timeout.
   - `B(task, out, judge="opus", effort="high", n=3)`: a rubric judge through headless `claude -p`. It sees the request, the output files (text, with a size cap) and, for apps, a 390 px screenshot made with Playwright. Each criterion gets 0–10 and one sentence. The criteria order is shuffled per run, the score is the median of n, and arm names are never visible.
   - `C(task, outA, outB)`: a pairwise judge that runs both orders; a side wins only if it wins in both (extend `evals/judge_pair.py`'s approach to any kind).
   - `quality = 0.5·A + 0.3·(10·mean B) + 0.2·pairwise points`, where pairwise is 100 for a win, 50 for a tie and 0 for a loss. Each part is kept separately in the row.
   - Judge prompts tell the judge that length is not a virtue and to judge what an expert owner would want.
2. `evals/run_whole.py`:
   - default model `opus`, default effort `medium` (owner's setup), with `--model`/`--effort` overrides;
   - a `wall_s` field (first call to the last commit);
   - `--score quality`, which runs A and B per trial and C per matched pair after the run;
   - `evals/quality` excluded from the brain copy;
   - a `report --quality` table per kind and arm: mean quality, its 90% bootstrap interval, the pairwise win rate, wall time and cost.
3. `evals/quality/validate.py`:
   - the ladder check: score each L0–L4 and compute Spearman ρ against the known order;
   - a position-bias check: pairwise verdicts flipped by order;
   - a length-bias check: pad an output with neutral filler, and its B score must not rise;
   - judge agreement: Krippendorff's α across the n runs per criterion.
4. Tests, `tests/test_quality.py`:
   - parsing of check output, weighting and aggregation;
   - bootstrap interval;
   - a fake judge with deterministic replies to test the order-swap logic and the median;
   - the exclusion from the brain copy;
   - the defaults.
   No real model calls in tests.

**Acceptance.** `python3 -m unittest tests.test_quality tests.test_gate tests.test_trial_copy -q` OK. Then the full suite, `python3 -m unittest discover -s tests -q`, also OK. Finally, one real run of `validate.py` on one ladder that Q2 has pushed (fetch `claude/q2-tasks`), with ρ reported, spending at most $3.

**Rules.**
- Never run `evals/mutate.py` in the live checkout.
- Never skip a test.
- No model id in repo files.
- Run long work one command at a time, and push after each, because restarts kill background runs.
- Report to the lead (send_message to the session that created you): what you built, the acceptance output, the cost.
