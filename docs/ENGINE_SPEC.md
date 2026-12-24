# Engine: what spans its modules

The engine is the set of scripts behind `bin/brain`. **Each module says at its top what it does and why; that text is its specification.** This page holds only what several modules share. Rewritten on 22 December 2026; the longer first version is in the git history.

## Rules for every module

- Python standard library only, Python 3.10 or later. `kits/` may use Node and Playwright, which the chats have.
- Shared helpers come from `engine/common.py`: files, time, sessions, transcripts, secrets, the project beside the brain, git.
- `register(sub)` adds the commands and sets `func`; `func(args)` returns the exit code. `bin/brain` loads the modules named in `engine/__init__.py`; one that fails to load must not take the others down.
- A command prints what the chat needs next, usually under 15 lines. Every line is paid for by the chat that reads it, and by every later call of that chat.
- A wrong input prints one line that says what is wrong and what to do, and returns a code other than 0. No tracebacks for expected errors. A command never claims what it has not read back.
- Several chats and containers run the same command at the same moment, and any of them can die in the middle. What one chat writes must merge with what another wrote (`MERGE_RULES` in `engine/contract.py`), and nothing is locked by a file that a dead chat can leave behind.
- Time comes from `common.now()` (`BRAIN_NOW` overrides it), the brain's folder from `common.BRAIN_ROOT`; functions that write take the root as an argument, so that tests never touch the real store.
- Tests: `tests/test_<module>.py`, `unittest`, temporary folders, local bare repositories as remotes, no network.

## The parts

| Part | Modules |
|---|---|
| Where the work is, and bringing it back | `branches` (what a branch holds, compared by content), `orient` (the continue block, `check`), `detect` (`boot`), `state` (`save`, `checkpoint`, `resume`, `status`, `handover`) |
| His words | `said` (from the transcript into `.brain/REQUESTS.md`), `req` (the ledger of requirements), `rules` (standing rules) |
| Other chats | `chats` (brief, open, follow, answer, merge, account for) |
| Proof and release | `gate` (`run`, `gate`, `release`), `timebox` (time limits for everything except release gates; no command of its own) |
| Learning | `lessons` (in the project), `learn` (in the brain), `land` (onto the brain's `main`), `ledger` (use and cost, `close`), `items`, `recall` |
| The project's files | `contract` (`init`, `adopt`, `validate`, bringing the brain's texts in a project up to date) |
| The brain's own health | `doctor`, `lint`, `budget`, `guard`, `hooks`, `hookstate` |
| Used by other modules, no command of their own | `route` (the size of a request), `mlearn` (the statistics of what was learned) |
| Add-ons no chat loads by itself | `hr`, `outcomes`, `schedule`, `radar`, `evals`, `jobs`, `jobfeeds`, `mddocx` |

## Who may write what in the brain

| Files | Written by |
|---|---|
| `memory/*.jsonl`, `owner/*.jsonl`, `playbooks/*`, `stats/*`, `learning/manifest.jsonl`, `learning/deltas/`, `learning/CHANGELOG.md` | `learn` only, as one list of small operations (a delta) that can be replayed. `brain learn verify` replays all of them; a hand edit fails it |
| `.claude/rules/owner.md` | `rules`, generated from `owner/standing.jsonl` |
| `learning/inbox/*.jsonl` | any chat, append only, one file for each session |
| `learning/radar/` | `radar` |
| `memory/models.json`, `memory/ml_config.json`, `memory/radar_sources.json`, `learning/PROMOTION_RULES.md` | by hand, like code |
| everything else | by hand, on a branch, released with `brain release` |

Everything goes to `main` by one of two ways: `release` for code and texts (gates first), `land` for records and lessons (replay first). Both build on the newest `main`, push once without force, and try again when another chat was faster.

A gate in `.brain/project.json` may name under `files` what it looks at: files, folders, patterns (`apps/birds`, `packages`, `apps/*/data/*.json`). It stays green as long as none of these has changed, and no file that no gate names. With `"parallel": true` beside it several such gates run at the same time. A long check for a whole project becomes one gate for each part this way, and a release runs only the parts that its change touches; when one gate takes more than five minutes for every change, the release says so.

## Records in the inbox

One JSON object per line with `kind`, `session`, `at` and an `id` made from the content, so the same event recorded twice counts once. Kinds: `ledger` (what a chat used and cost), `outcome` (whether checked work passed the first time), `note` (a lesson), `correction` (he corrected something), `review` (what two reviewers found), `hire` (a helper of the HR add-on), `lead` (radar). A line that cannot be read costs that line only.

**Nothing in the brain names a project, a person, a path or a commit, or quotes a file.** The repository is public. A note that does is refused when it is written (`learn note`), and again when notes from other branches are collected.

A lesson must say what to do, rest on something that ran or on his typed words, be new, and hold beyond one project; then it is in use at once. What he said ranks above what a chat observed, and only his words change it. The definitions of the statistics are in `docs/EXECUTION_PLAN.md`, 4.1 and 4.2.
