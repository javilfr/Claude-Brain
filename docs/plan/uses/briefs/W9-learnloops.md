# Brief W9: learning loops (L1) and faster CI (T2)

Worker chat (Opus, low effort). Read `CLAUDE.md`, `docs/plan/overnight/PLAN-v1.md` §5 and §6 items L1 and T2, `evals/run_whole.py`, `engine/learn.py` (`import-trials`, consolidate, verify), `tests/test_trials.py`, `.github/workflows/`, and the two slowest test files (find them: `python3 -m unittest discover -s tests -v 2>&1` with timing, or time each file).

## Deliver (commit and push often)
1. L1: `run_whole.py run ... --import` imports the run's rows and consolidates after the run (calling the same code as `brain learn import-trials`); harness tools can set `BRAIN_NO_CAPTURE=1` so the Stop hook does not log their `claude -p` calls as sessions (find where the Stop hook captures and honour it); `evals/replay_weekly.py --dry-run` prints the fixed sample it would run (about 20 trials across kinds of work, current brain vs best challenger from `brain ml variants`) and its cost estimate (must be under $6), without calling Claude. Tests in `tests/test_trials.py`.
2. T2: make CI faster: the slow test files run in parallel jobs or are cached by task hash; target under 12 minutes. Do not skip or disable any test. Show before and after local timings.
3. Do NOT run `brain learn import-trials` on the real `evals/runs` (the lead does that once, to avoid conflicts in `stats/`).

## Acceptance (run, paste output)
`python3 -m unittest tests.test_trials -q && python3 evals/replay_weekly.py --dry-run | tail -5 && python3 -m unittest discover -s tests -q 2>&1 | tail -3`

Do not edit `CLAUDE.md`, `memory/`, `owner/`, `stats/`, `playbooks/`. No pull request. End with your branch name.
