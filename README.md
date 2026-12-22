# Claude Brain

A permanent repository that sits beside any project repository in a Claude Code chat and makes Claude build that project well, at low token cost. It holds method, helpers, scripts and memory; the project holds its own state, plan and output in a small `.brain/` folder. The brain never contains a project's content, and it changes itself only through its learning pipeline, as small tracked changes that can be reverted.

If you are the owner, start with **[OWNER_GUIDE.md](OWNER_GUIDE.md)**: how to start a chat, what to type, and the three files to read. The full design, with the research behind it, is in **[docs/MASTER_PLAN.md](docs/MASTER_PLAN.md)**.

## Core path and add-ons

A working session uses a small core: `boot`, `checkpoint`, `resume`, `status`, `handover`, `req`, `run`, `gate`, `release`, `recall`, `close`, `learn note` and `doctor`, plus project setup (`detect`, `init`, `adopt`, `validate`, `migrate`). Helpers are the six agents in `.claude/agents/`, given a short brief (goal, files, acceptance command).

Everything else is an add-on: installed, tested and working, but used only when the owner asks or a skill calls for it. These are `hr` (templates and wages), `ml` (model and effort suggestions), `radar` (news from official sources; it runs at boot only when `BRAIN_RADAR=1`), `route`, `plan` (parallel schedules for size-3 work), `map`, `timebox`, `budget`, `ablate`, `eval`, `jobs`, `lint` and `skill-audit`. They left the default path because the evidence did not support them: in the only fair comparison, briefs built on automatically chosen templates passed 6 of 8 tasks against 8 of 8 for plain briefs and used 80% more tokens; the model learner has 79 outcomes, nearly all on one model and effort, and expects no saving yet; and the radar used the network and wrote files into the brain at every boot. See D-18 in `docs/DECISIONS.md`.

## Layout

| Path | What it holds |
|---|---|
| `CLAUDE.md` | The short always-loaded core: request sizing, core rules, pointers |
| `.claude/agents/` | Six helper agents (scout, researcher, builder, writer, reviewer, redteam), each with a set model and effort |
| `.claude/skills/` | Eleven skills loaded on demand: start, new, plan, build, verify, research, create, handover, learn, status, and career (the job-search add-on) |
| `.claude/hooks/`, `.claude/settings.json`, `.claude-plugin/` | Hooks and a plugin manifest. Repository hooks do not load in a two-repository cloud chat: install them at user level with `brain hooks install --user` (the cloud setup-script lines come from `brain hooks setup-script`); without them, boot and checkpoint do the must-happen steps (docs/TWO_REPOS.md) |
| `bin/brain`, `engine/` | The command-line engine (Python standard library only) |
| `method/` | The reasons behind the rules (models and prices, efficiency, quality), and `dod/` definitions of done, read on demand |
| `playbooks/` | Practice per family of work (`.jsonl` items, with generated `.md` views) |
| `hr/` | Add-on: the rack of 100 agent templates (`rack/*.jsonl`), their schema and writing guidelines. `brain hr hire` writes a brief with a model, effort, token wage and timebox when that record is wanted; it is not on the default path |
| `contract/` | The versioned `.brain/` schema, project template and migrations |
| `memory/`, `owner/`, `stats/`, `learning/` | The learned zone: rules, facts, model data and radar sources, the owner's standing instructions, the token ledger, the learning inbox and radar state |
| `evals/`, `tests/` | Evaluation tasks, seeded defects, recall and routing sets, contract fixtures and unit tests |
| `.github/workflows/ci.yml` | The check named **brain**: tests, self-test, lint, item and eval checks on every push and pull request |
| `docs/` | The master plan, execution plan, engine spec, decisions, tickets and research reports |

The learned zone (`memory/`, `owner/`, `stats/`, `playbooks/`, `learning/`) is written only by `bin/brain learn`. On every pull request CI runs `brain guard diff` and `brain learn verify`, which detect hand edits; until the learned zone is locked at version 1.0 the replay only warns, and the check blocks a merge only once the owner makes it required in the branch settings. Changes to everything else are engineering changes that need the owner's approval.
