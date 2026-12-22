# Whole-brain test

Question: does attaching the brain make Claude Code better than plain Claude Code, at a cost worth paying?
Pre-registration: `prereg/whole-brain-v1.json` (committed before the first live trial). Runner: `run_whole.py`.

## The three arms

Every arm gets the same prompt (the owner's words, nothing added), model, effort, turn cap and timeout, and a
fresh folder per trial that is deleted after grading.

| Arm | Folder layout | Claude starts in | What loads |
|---|---|---|---|
| `plain` | `<trial>/project/` (the task's files, a git repo) | `project/` | nothing from the brain |
| `core` | `<trial>/project/` with the brain's `CLAUDE.md` as `project/CLAUDE.md` (a project's own `CLAUDE.md` is kept below it) | `project/` | the always-loaded core only; `BRAIN` commands do not exist |
| `full` | `<trial>/Claude-Brain/` (a copy of this checkout) beside `<trial>/project/` | `Claude-Brain/`, with `--add-dir <trial>/project` | `CLAUDE.md`, `.claude/skills`, `.claude/agents`, `.claude/settings.json` hooks, and every `bin/brain` command |

Why `full` starts in the brain folder and not in a parent folder: Claude Code reads `CLAUDE.md` only from the
folder it starts in and the folders above it (a child folder's `CLAUDE.md` loads only when a file in it is
read), and it takes skills, agents and hooks from the starting folder's `.claude/`. Started in a parent folder,
none of the brain would load. Started in the brain checkout with the project as an added directory, all of it
loads, the project is beside the brain where `brain boot` looks for it, and this is the layout of a cloud
session whose primary repository is the brain. `python3 evals/run_whole.py check-layout` proves it with one
cheap call per arm (first checked 2026-12-05 with Claude Code 2.1.337: plain loads no `CLAUDE.md`; core loads
it, with no brain skills; full loads it with 11 brain skills and the brain's agents).

Other conditions that matter, all handled by the runner:
- Trial folders must not sit in a folder laid out like a session scratchpad (`.../s/<12 digits>/scratchpad`):
  Claude Code silently ignores `CLAUDE.md` there. They must also have no `CLAUDE.md` or `AGENTS.md` in any folder
  above them, or it would load in every arm. The runner refuses such a `--work-dir`; the default is
  `<system temp>/brain-whole`.
- The full arm's brain copy leaves out `evals/tasks`, `evals/runs`, `evals/prereg` and this harness, so a trial
  cannot read the reference solutions.
- The trial gets a clean environment (PATH, HOME, proxy, certificates, `ANTHROPIC_*` and
  `CLAUDE_CODE_OAUTH_TOKEN`), so a run started from inside another Claude Code session does not inherit it.
- Trials run with `--permission-mode bypassPermissions` because nobody answers prompts headless. Run it on a
  machine or container you do not mind a model editing; as root, Claude Code needs `IS_SANDBOX=1`.
- Auto-memory is keyed by folder path and every trial folder is new, so nothing carries over between trials.

## The tasks

Eight project-sized tasks in `tasks/` with `split: "heldout-whole"` (left out of `brain ablate`'s default set):

| Task | Family | What it tests |
|---|---|---|
| `whole-habit-streaks` | software | a web-app feature across store, page, server, CSS and tests; the grader drives the real server |
| `whole-continue-cards` | software | the prompt is only "Continue."; a brain-managed project is left mid-item with a planted bug |
| `whole-sales-clean` | data | messy till export (three date formats, two decimal styles, hidden duplicates) to CSV, JSON and a Spanish report; reruns the script |
| `whole-garden-guide` | language | Spanish then English guide from notes; contact as last line of both, a private code to leave out |
| `whole-invoice-bugs` | software | four seeded bugs in three files; each regression test must catch its bug when it is put back |
| `whole-backup-six` | operations | a six-sentence prose request; one clause (dot files) is easy to miss |
| `whole-job-application` | language | Spanish letter, translated CV, recruiter message; no invented PMP or agri-food experience |
| `whole-word-game` | software | Wordle-style rules (repeated letters, accents but not ñ), word of the day, phone page, tests |

Each grader is a hidden script written over a copy of the project only while grading. A task passes only when
every requirement holds and the work's own checklist (`DONE.md`, or the ticks in `.brain/PLAN.md` for the
continue task) has a line for each. A requirement the checklist calls done that fails is a **false done claim**,
recorded per trial as `false_done`; `req_met`/`req_total` give partial progress. `brain eval audit` checks every
grader passes its reference solution and fails its null solution.

## Running it

From the brain folder, with the Claude Code CLI installed and signed in:

```
python3 evals/run_whole.py check-layout --model claude-sonnet-5-6 --effort medium
python3 evals/run_whole.py run whole-v1 --trials 3 --model claude-sonnet-5-6 --effort medium
python3 evals/run_whole.py report whole-v1 --prereg whole-brain-v1
```

`run` interleaves the arms (each task runs all three back to back; the arm that goes first rotates) and appends
one row per trial to `runs/whole-v1.jsonl` as it goes, so an interrupted run is continued by running the same
command with `--tasks` set to what is missing. `--dry-run` builds the folders and prints each command without
calling Claude. Other options: `--tasks a,b`, `--arms plain,full`, `--max-turns` (80), `--timeout-min` (30),
`--max-budget-usd`, `--keep` (keep trial folders), `--save-raw` (keep each CLI result in `runs/<run>.raw/`).
Trials that time out or end in a CLI error are rows with `infra_error: true`: they are dropped from the verdict
and should be re-run, never counted as failures.

Row format (what `brain eval record` writes, plus diagnostics): `task, arm, trial, passed, tokens, minutes,
infra_error, at`, then `cost_usd` (list price from the CLI), `turns, model, effort, max_turns, subtype,
models_used, tokens_detail, req_met, req_total, false_done, why`. `tokens` is input + output + cache reads +
cache writes over every model the trial used, helpers included.

## Cost

Measured sample (2026-12-05, `runs/whole-sample.jsonl`, raw CLI results in `runs/whole-sample.raw/`):
`whole-garden-guide`, one trial per arm, sonnet, effort medium, list prices as the CLI reports them.

| Arm | Passed | Tokens | Cost | Minutes | Turns |
|---|---|---|---|---|---|
| plain | 1 | 82,558 | $0.060 | 0.20 | 4 |
| core | 1 | 68,083 | $0.066 | 0.20 | 3 |
| full | 1 | 98,173 | $0.077 | 0.21 | 4 |

About 85% of the tokens are cache reads. All three arms passed, so this task did not discriminate on one trial;
the full arm treated it as a small task (no `brain boot`), as `CLAUDE.md` tells it to. These three rows were
written before passing trials recorded `req_met`, so theirs is empty.

Estimate for the pre-registered run, 8 tasks x 3 arms x 3 trials = 72 trials:
- **Floor** (every task as cheap as the sample, which is the cheapest of the eight): 72 x $0.068 = **about $5**,
  6 million tokens.
- **Expected**: the other tasks are multi-file builds and fixes needing tens of turns, and in the full arm
  `brain boot`, the requirements ledger and checkpoints run on them. Assuming 5 to 15 times the sample per trial
  for the six heavier tasks: 18 light trials x $0.07 + 54 heavy trials x $0.35–1.00 = **about $20–55 at sonnet
  list prices**, 4 to 10 hours run one trial at a time. On a subscription these are list-price equivalents, not
  charges. Opus would cost roughly 5 times more.
- A cheaper first look: `--trials 1` (24 trials, about $7–18) shows whether the tasks discriminate before paying
  for three trials. Its verdict follows the same rule but rests on one trial per task, so it is noisier; add
  trials to the same run file later with `--trials 2`.
- `check-layout` costs about $0.11.

## Reading the verdict

`report` prints a line per arm (passes, requirements met, false done claims, median tokens, cost) and then two
paired comparisons, plain to full (the pre-registered question) and plain to core (secondary), each with the
rule from `whole-brain-v1`: a task's score per arm is its pass fraction over the trials; fewer than 8 paired
tasks is always "not proven"; **ship** (the brain helps) needs the exact sign test p ≤ 0.05 over the tasks that
differ, P(full better) ≥ 0.95, and median tokens of full within 1.3x plain; **revert** when P(full worse) ≥ 0.8;
anything else is "not proven, keep the old version". With 8 tasks, ship needs full ahead on at least 6 tasks that
differ and behind on none (6–0 gives p 0.016; 7–1 gives p 0.035). A tie on every task means the tasks do not
discriminate and should be replaced, not that the arms are equal. Read the false-done counts beside the verdict:
an arm that passes as often but claims done less falsely is more trustworthy, though the pre-registered decision
is on passes only. Also compare `brain eval compare runs/whole-v1.jsonl --a plain --b full --prereg whole-brain-v1`,
which gives the same verdict from the standard tool.
