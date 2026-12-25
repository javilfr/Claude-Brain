# Evaluations

**Before any trial read `docs/TRIALS.md`**: every one there has been, with price, minutes, result and reason. What failed is not tried again; a new one is written there in the commit that brings its result.

How the brain proves a change helped. Spec: `docs/EXECUTION_PLAN.md` 4.4; method: `docs/research/round2/07-evaluation.md`.

Tiers:
- **0 Contract** (`brain eval contract`): the unit suite. Free; must be 100% before anything else.
- **1 Replay**: the deterministic modules run on recorded artefacts (`recall_golden.jsonl`, `routing.jsonl`, `fixtures/`). Free; shows instructions are followed, not that they help.
- **2 Live paired benchmark**: both arms run the tasks in `tasks/`, `brain eval grade` scores each produced folder, `brain eval record` logs the trial in `runs/<run>.jsonl`, `brain eval compare` gives the verdict.

Long projects: `fleet/` plays one main chat with auxiliary chats at once, lost containers and
merges, and grades twenty outcomes on `main` (`fleet/PREREG.md`; `python3 evals/fleet/run.py --help`).
Use it for a change to how chats continue, share work or release; the gate below for always-loaded
text that touches short chats.

Looks: `looks/README.md`, whole apps from short requests, photographed and read blind by three fresh readers. Use it for a new model and before a changed line about looks goes in.

Whole-brain test (plain Claude Code vs the brain's CLAUDE.md vs the whole brain, on eight project-sized `heldout-whole` tasks): `WHOLE_BRAIN.md`, run with `run_whole.py`.

Other parts: `brain eval audit` (every grader passes its reference and fails its null solution), `brain ablate` (does an always-loaded rule earn its place), `seeded_defects/` with `brain eval defects score` (reviewer catch rate).

Rules that stop self-deception:
1. Pre-register first: `brain eval prereg` writes `prereg/<change>.json`; commit it before the first trial. `compare` refuses a run that starts earlier or uses other tasks.
2. Held-out tasks (`split: heldout`) are never shown while editing or used for tuning; tune on `dev` only. Retire a held-out task once it has chosen between three or more candidates.
3. Run an A/A comparison (same brain in both arms) before the first A/B; it must not ship and it measures the noise.
4. Report n every time. Fewer than 8 paired tasks is always "not proven; keep the old version" (I-16).
5. Infrastructure errors are re-run, never counted as failures (`--infra-error` rows are dropped and counted).
6. Interleave the arms in time, same model and effort, a clean folder per trial.
7. A task that every arm always passes or always fails says nothing; replace it rather than lowering the bar.

## Gate before merging brain text

Any change to always-loaded brain text (`CLAUDE.md`, skills, agents, method) is first
laid out as a variant under `evals/variants/<name>/` and gated against the brain as it is:

```
python3 evals/run_whole.py gate --candidate <variant> --dry-run   # sample, cost and time estimate
python3 evals/run_whole.py gate --candidate <variant>             # live: --cloud, 3 trials at once
```

The sample is fixed (`GATE_SAMPLE` in `run_whole.py`): 18 tasks, one trial per arm, 36 trials,
grouped by kind of work: long (container loss, cut chat), owner-fit (4), quick (4),
research (3), ovu (3), finance (2). `--baseline` defaults to `full`; `--jobs N` sets how many
trials run at once; `--run` names the run file (default `gate-<variant>-<time>`). The
estimate (about $15 at list price and 15 minutes with 3 jobs) comes from the two Opus gates of
5 Dec; a gate above `--max-cost` (default 20) is refused. Models are named by full id.

How to read the verdict table: one line per kind with passes/counted trials for each arm.
`tie` and `won` pass; `LOST` (the candidate passed fewer) fails; `INCOMPLETE` means a task
has no counted trial in an arm. An infra error (proxy, timeout, CLI crash) is re-run once and
never counted as a pass or a fail. The last lines give each arm's cost and the ratio. The
command exits 0 on `GATE PASS` and 2 on `GATE FAIL`: merge only on 0. The sample is small,
so a pass shows no regression large enough to see, not an improvement; a fail is a reason
to look at the lost kind's rows in `evals/runs/<run>.jsonl` before deciding. The same brain
in both arms fails about one gate in five.
