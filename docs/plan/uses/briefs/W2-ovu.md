# Brief W2: hidden-graded tasks for kinds no task covers (ovu-*)

You are a worker chat in the Claude-Brain overnight programme. Lead chat merges your branch. Read `CLAUDE.md`, `docs/plan/overnight/PLAN-v1.md` §1 and §3, `evals/graders/build_ovh.py`, `evals/graders/common.py`, two existing tasks in `evals/graders/ovh/` (e.g. `ovh-omit-recipes`, `ovh-cont-stats`) and their tests in `tests/test_overnight_hard.py`, plus `engine/evals.py` for how a task is graded.

## Deliver (commit and push often)
Readable sources in `evals/graders/ovu/<id>/` (task.json, setup/, reference/, grader/_grader.py), assembled by `evals/graders/build_ovu.py` (copy of build_ovh.py pointed at `ovu/`, with `--check`) into `evals/tasks/ovu-*.json`, and `tests/test_ovu.py`: each task's reference passes its grader, the untouched setup (null) fails, and at least one near miss per task fails (as the ovh tests do).

Eleven tasks, each one chat, tier 1-2, gradable offline with no network, deterministic, prompts that name every type and format and require DONE.md with one line per requirement (false "done" counted):
1. ovu-refactor: a messy module with tests; refactor to spec without changing behaviour (hidden tests of behaviour and of the structure asked for).
2. ovu-addtests: untested module with two planted bugs; write tests that catch them and fix them (graded by mutants the tests must kill).
3. ovu-codeq: a ~15-file codebase; answer 6 questions in ANSWERS.md with file:line (graded on facts and line references).
4. ovu-perf: a slow function (quadratic); make it meet a time budget on a hidden large input, same output.
5. ovu-sql: SQLite database; write queries.sql answering 6 questions (graded by running them).
6. ovu-ci: add a GitHub Actions workflow that runs tests on push for two Python versions and caches pip (graded by parsing YAML-ish text strictly enough).
7. ovu-email-es: write a Spanish email from bullet facts with constraints (length, formal "usted", every fact, no invented figures).
8. ovu-memo: decision memo from a provided data file comparing three options; every number traced to the data; recommendation stated with assumptions.
9. ovu-dash: a phone dashboard (single HTML file) from a CSV: 390 px viewport, no horizontal scroll, totals correct (browser grader like ovh-vis-canvas if present, else static parse).
10. ovu-fin-portfolio: personal-finance calculator from a CSV of transactions and prices: money-weighted and time-weighted return, fees, tax drag, rebalancing trades to a target; exact decimal money, a script that reproduces REPORT.md numbers, assumptions in the report, "not advice" line.
11. ovu-fin-backtest: given daily price CSVs, backtest a stated moving-average rule vs buy-and-hold with costs; hidden grader checks no look-ahead (signal uses only past data: grader perturbs future prices and the past trades must not change), correct CAGR, max drawdown and Sharpe to tolerance, an out-of-sample split reported.

## Acceptance (run it yourself, paste the output)
`python3 evals/graders/build_ovu.py --check && python3 -m unittest tests.test_ovu -q && python3 -m unittest discover -s tests -q 2>&1 | tail -3`

## Rules
Do not edit `engine/`, `CLAUDE.md`, `memory/`, `owner/`, `stats/`, `playbooks/`, other task folders. Each grader is hard enough that a careless solution fails but a careful, differently written correct solution passes (write a second, alternative reference privately to test this, or keep it as `reference_alt/` excluded from the build). No pull request. End with each task's one-line description and your branch name.
