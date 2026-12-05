# Brief Q2: quality tasks with known-quality ladders (Opus 5.5, medium)

**Goal.** Quality tasks for the owner's main kinds of work, each with graded hidden checks, a rubric and a five-step quality ladder. With these, any quality measure can be proven to rank outputs correctly. Read `docs/plan/quality/PLAN.md` and `docs/plan/quality/briefs/INTERFACE.md` (follow that layout exactly).

**Base and branch.** Base `main`; your branch is `claude/q2-tasks`. Push only there; the lead merges.

**Build, in this order.** Push after each task, so Q1 can start validating early.
1. `evals/quality/rubrics/<kind>.md` for app, code, research, document, stats and finance: 4–6 criteria each, with anchors.
2. Eight tasks, each realistic for the owner (phone-first, Spanish/English, his kinds of work):
   - `q-app-habit`: a phone web app, a habit tracker with offline use and streaks;
   - `q-code-refactor`: a messy module plus a feature request, with a hidden test suite of 40+ cases;
   - `q-research-compare`: a sourced comparison, using cached pages provided in `setup/` so it is deterministic;
   - `q-doc-memo`: a decision memo from provided notes, in Spanish;
   - `q-stats-survey`: survey CSV analysis with planted data issues;
   - `q-fin-portfolio`: a portfolio review with fees, tax and rebalancing, with numbers reproducible on unseen data;
   - `q-app-game`: a small canvas game with scoring and touch controls;
   - `q-site-landing`: a landing page for a small business, checked for accessibility, performance and content.
   Each task's hidden checks are graded (share passed), not one pass/fail.
3. For each task, ladder L0–L4 as INTERFACE.md says. L0 must be genuinely expert, and `ladder/LADDER.md` lists the defects added at each level.
4. `tests/test_quality_tasks.py`:
   - every task folder matches the layout;
   - check.py runs on L0 and scores at least 90;
   - the A score is non-increasing from L0 to L4 for every task (strictly lower at L4);
   - checks need no network.

**Acceptance.** `python3 -m unittest tests.test_quality_tasks -q` OK. Then the full suite, `python3 -m unittest discover -s tests -q`, also OK.

**Rules.**
- No model calls are needed: write the ladders yourself.
- Never skip a test.
- No model id in repo files.
- Push after each task.
- Report to the lead (send_message to the session that created you): the tasks, the A scores per ladder level, any task you dropped and why.
