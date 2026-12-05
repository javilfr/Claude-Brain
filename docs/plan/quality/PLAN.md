# Quality programme: measure the quality of the output, then make the brain win on it

Owner's request, 5 Dec 2026 (17:00 UTC): measure the quality of the output accurately, not task completion.

The brain must produce much higher quality than plain Claude Code. Failing that, it must produce the same quality considerably faster, for example by working in parallel. It may cost a little more than plain, not much more. His lead chat runs Opus 5.5 at medium or high effort, long projects included. He picks Fable only when he has spare usage or a project is extremely comprehensive, and the brain may recommend Fable for a lead chat. Trials run on Opus 5.5 at medium and high; a Fable run is an optional extra check.

## 1. Targets (what "done" means)

Per kind of work, against plain Claude Code on the same model and effort:

| Measure | Target |
|---|---|
| Quality score (0–100, §2) | brain ≥ plain + 10 points, with the 90% interval above zero |
| or, at equal quality (within 3 points) | wall-clock time ≤ 0.7× plain |
| Blind pairwise preference | brain preferred in ≥ 65% of decided pairs |
| Cost | ≤ 1.3× plain per task (never required to be cheaper) |

Kinds measured first are the owner's main uses: long projects (game, phone app, website, statistics), one-chat builds, research, documents and memos, finance analysis, fixes in real code.

## 2. How quality is measured

A single judge's opinion is not accurate enough, so quality is three independent measures. Each is validated before it is trusted.

**A. Graded hidden checks (objective, 0–100).** Each task gets many hidden checks instead of one pass/fail, weighted by importance:
- **Code:** a large hidden test suite including edge cases, rerun on unseen inputs; the score is the share passed.
- **Apps:** a scripted browser session (features, phone width, offline), accessibility (axe), performance and console errors.
- **Statistics and finance:** every number reproduced from the saved script; tolerance on unseen data.
- **Research:** claims checked against their sources by the claim checker; accuracy and completeness against a reference claim list.

**B. Rubric judge (0–10 per criterion).** A per-kind rubric, written before any trial:
- correctness;
- completeness against the request, including what a careful expert would add unasked;
- depth and insight;
- robustness and edge cases;
- clarity and usefulness for him (phone-first, key point first);
- craft (code quality, design, writing).

Three judges score each output blind: Opus at high effort, run three times with different seeds and criteria orders. The score is the median. The judge sees the request, the files and, for apps, screenshots at 390 px; it never sees the arm name.

**C. Blind pairwise comparison.** Brain and plain outputs of the same task are judged side by side, in both orders. A side wins only if it wins in both orders. This is the most sensitive measure of "better".

**The quality score** is 0.5 × A + 0.3 × B (scaled) + 0.2 × the pairwise result. The weights are fixed before trials and reported with each part shown separately.

## 3. Validating the measure before trusting it

1. **Quality ladders.** For each task, build five versions of known, decreasing quality: the reference, then four with controlled defects (missing edge cases, a shallow analysis, weak design, a wrong number, worse writing). The measure must rank the ladder correctly; the target is a Spearman correlation of at least 0.9 per task.
2. **Judge bias checks.**
   - Position bias: does the order of the pair change verdicts?
   - Length bias: pad an output with fluff; its score must not rise.
   - Self-preference: compare an Opus judge with a Fable judge on a sample.
3. **Agreement.** Repeat-judge agreement, measured with Krippendorff's α ≥ 0.7. Criteria that the judges cannot agree on are dropped.
4. **His taste (optional, five minutes).** A phone page shows ten blind pairs. His picks calibrate the weights; the measure must agree with him on at least 8 of 10. Only if he wants to: it never blocks the work.

## 4. Speed

Wall-clock time is recorded per task: first message to the last commit pushed. Ideas the brain tests:
- parallel helpers for independent parts (each with its own check);
- boot hand-over instead of re-reading;
- one-call checks;
- plans that split work into parallel streams.

The gate: equal quality, less time, cost ≤ 1.3×.

## 5. Steps, in order

| # | Step | Done when |
|---|---|---|
| Q1 | Quality harness: graded checks, rubric judge, pairwise judge, quality score, wall-clock in `run_whole` (`--score quality`) | tests; works on kept outputs |
| Q2 | Quality tasks: richer versions of the owner's main kinds, each with graded hidden checks, a rubric and a five-step quality ladder | each ladder ranked correctly (ρ ≥ 0.9) |
| Q3 | Judge validation: position, length and self-preference bias; agreement | report with numbers; failing criteria dropped |
| Q4 | Baseline: plain vs today's brain on Opus 5.5 medium and high, long projects included, 3 trials each (a Fable check on one long project only if the budget allows) | table: quality, preference, time, cost per kind |
| Q5 | Improve: changes aimed at the weakest kinds, from the baseline's judge reasons | each change passes the quality gate on Opus |
| Q6 | Quality gate replaces the pass/fail gate for any change to the brain | `run_whole gate --score quality` |

Budget: Q1–Q3 about $15 in judge calls; Q4 about $60–90 on Opus (the largest part is long projects); Q5 as needed, reported before each round. Every result goes to `docs/plan/quality/RESULTS.md`; every finished step merges into `main`.
