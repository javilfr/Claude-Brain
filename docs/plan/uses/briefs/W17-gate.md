# Brief W17: the eval suite as a regression gate (plan item G1; Opus, low effort)

Base: `claude/zen-heisenberg-dcu68j`. Read `docs/plan/overnight/PLAN-v1.md` §6 item G1, `evals/run_whole.py`, `evals/README.md`, `evals/replay_weekly.py` (W9), task list in `evals/tasks/` (splits), `docs/plan/overnight/RESULTS.md` for which tasks separate the arms (long projects, owner fit, container loss, cut chat, research) and which are cheap ties (quick, ovu).

## Deliver (push to `claude/ovn-w17-gate`)
1. A `gate` profile: `evals/run_whole.py gate --candidate <variant> [--baseline <variant>|full] [--dry-run]` runs a fixed sample (about 20 trials: 2 long projects in short form if possible or the container-loss and cut-chat tasks, 4 owner-fit, 4 quick, 3 research, 3 ovu, 2 finance), both arms, Sonnet, `--cloud`, and prints a verdict table per kind of work: candidate passes ≥ baseline on every kind (ties allowed), cost ratio, and exits 0 only if no kind lost. Estimated cost and time printed in `--dry-run` (target under $8 and 25 minutes; parallelism of 3 trial processes if run_whole can; if not, add a `--jobs N` option with a test).
2. `evals/README.md` section "Gate before merging brain text" with the command and how to read it.
3. Tests in `tests/test_whole.py` or a new `tests/test_gate.py` (sample selection deterministic, verdict logic: a lost kind fails, a tie passes, infra errors re-run not counted), no Claude calls.
4. Run `--dry-run` only. Do NOT run the live gate (the lead runs it).

Acceptance: `python3 evals/run_whole.py gate --candidate candidate2 --dry-run | tail -15 && python3 -m unittest tests.test_gate -q && python3 -m unittest discover -s tests -q 2>&1 | tail -3`. Do not edit `CLAUDE.md`, `memory/`, `owner/`, `stats/`, `playbooks/`. No pull request.
