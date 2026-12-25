# Claude Brain

A repository that sits beside a project in a Claude Code chat and holds how the owner wants long work done: how one main chat leads many others, how nothing gets lost between them, how work is checked, looked at and released, and what earlier projects taught. The project keeps its own state in a small `.brain/` folder. The brain is public and never holds a project's content.

If you are the owner, read **[OWNER_GUIDE.md](OWNER_GUIDE.md)**. Why things are as they are: **[docs/DECISIONS.md](docs/DECISIONS.md)**.

## What a chat uses

`CLAUDE.md` (loaded in every chat) picks one of sixteen kinds of work; a skill loads only when its kind of work comes up. `python3 bin/brain <command>` does by script what must not depend on memory:

| Moment | Commands |
|---|---|
| A chat starts, was compacted, or has grown past 30% | `boot`, `resume`, `compact` |
| He asks for something he will look at | `limit` (what it may cost, named before it starts; the brain counts along) |
| While it works | `check`, `checkpoint`, `save`, `branches`, `req`, `run`, `gate`, `lesson`, `lessons`, `recall` |
| Other chats build parts | `chats` (`new`, `open`, `opened`, `wait`, `answer`, `pictures`, `merge`, `close`, `audit`), `week` (what is left of the week's allowance) |
| He says how he wants things from now on | `rule` |
| Work is finished | `release`, `status`, `ledger`, `close`, `handover` |
| What was learned | `learn` |
| Setting a project up | `init`, `adopt`, `validate`, `hooks` |
| The brain itself is changed or checked | `doctor`, `lint`, `guard` |

Everything else is an add-on that runs only when he asks or a skill calls it: `hr` (helper templates and wages), `plan` (parallel schedules), `radar` (news from official sources), `budget` (the size of the texts every chat loads), `eval` (trials of the brain), `jobs` (job search), `items` (the form of what the memory holds). They left the normal path because trials did not support them (D-18).

## Layout

| Path | What it holds |
|---|---|
| `CLAUDE.md`, `.claude/rules/owner.md` | The text every chat loads, and his standing rules (written by `brain rule`) |
| `.claude/skills/`, `.claude/agents/` | How each kind of work is done; nine helpers with a set model and effort |
| `.claude/hooks/` | Saving his messages and unfinished work. In a chat with two repositories they start with the `brain-project` or `brain-create` skill ([docs/TWO_REPOS.md](docs/TWO_REPOS.md)) |
| `contract/template/` | What a project gets: the block in its `CLAUDE.md`, the brief every auxiliary chat reads, the merge rules, a small hook |
| `bin/brain`, `engine/` | The commands (Python standard library only) |
| `kits/` | Tools a skill hands to a project: what the model draws every time and conditions against it, photographs of the real things, looking at pages, choosing among pictures, games, job search |
| `method/` | The reasons: models and prices, efficiency; `clicksteps/` has the clicks only he can do; `dod/` says when each kind of work is done |
| `memory/`, `owner/`, `playbooks/`, `stats/`, `learning/` | What was learned. Written only by `brain learn` and `brain rule`; hand edits are caught by a replay |
| `hr/`, `site/` | The helper templates; the public page about the brain |
| `evals/`, `tests/` | Trials of the brain itself, and its tests |
| `docs/` | Decisions, and the plans and research of each round (history, not instructions) |

## Changing the brain

Work on a branch, run `python3 -m unittest` on the tests of what you touched and `python3 bin/brain lint`, then `python3 bin/brain release --run-gates --push`: it tests the result on top of the newest `main` and pushes it there. GitHub runs the whole suite again on every push. Text that every chat loads has a size limit (`brain budget`): add a sentence only for something that went wrong without it, and take one out.
