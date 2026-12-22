# The brain in two-repository chats

Javier's cloud chats attach two repositories: the brain (`Claude-Brain`) and the project. This page says what Claude Code loads in such a chat, what it leaves out, how the brain makes up for it, and how to check it on a real chat.

## What loads and what does not

Source: `docs/research/round5/01-anthropic.md` line 54, from https://code.claude.com/docs/en/cloud-environments.

| Part of a repository | One repository attached | Two repositories attached |
|---|---|---|
| `CLAUDE.md` | loads | loads, for each repository |
| `.claude/skills/`, `.claude/agents/` | load | load, for each repository |
| `.claude/settings.json` hooks | run | **do not run**, for either repository |
| `~/.claude/settings.json` (user settings) hooks | run | run |

So in his normal chats the brain's four hooks never ran:

| Hook | What it does | Lost without it |
|---|---|---|
| SessionStart `session_start.py` | points the chat to work an earlier chat saved on a side branch | nothing in practice: boot prints the same hint (6/6 recoveries in the container-loss trials) |
| UserPromptSubmit `save_request.py` | writes each message to the project's `.brain/REQUESTS.md` and pushes the wip branch before Claude acts | a chat cut in its first turns left nothing to continue from (0/3) |
| Stop `session_end.py` | after every turn, pushes unsaved work to `brain/wip/<session>` and records the session's token use | no session record unless `brain close` ran |
| PreToolUse `guard_paths.py` | blocks hand edits to `memory/`, `owner/`, `stats/`, `playbooks/` | the learned-zone rule rested on the model alone |

## Two answers, used together

### 1. Hooks at user level (the real fix)

User settings do load in two-repository chats, so the brain installs its hooks there:

```
python3 Claude-Brain/bin/brain hooks install --user      # merge into ~/.claude/settings.json
python3 Claude-Brain/bin/brain hooks status              # installed? did hooks run in this chat?
python3 Claude-Brain/bin/brain hooks uninstall --user    # remove only the brain's entries
```

- The install merges: other settings and other hooks are kept. Running it again changes nothing; a brain in a new place replaces its old entries. Each entry ends with `#claude-brain`, which is how `uninstall` finds only its own.
- Commands use absolute paths to this brain's scripts (`--brain PATH` picks another checkout).
- User hooks run in every session on the machine, so every script finds the brain from its own path and does nothing (exit 0, no output) when the brain is missing or the session's folder is outside the folder that holds the brain.
- In a one-repository chat both the repository's and the user's copy may run: each hook does its work once per session and event (`engine/hookstate.py`).

A cloud container starts empty, so the install must run in every new session. That is the environment's **setup script**, which runs before Claude starts, in the folder holding the checkouts. `brain hooks setup-script` prints the lines:

```
# Claude Brain: install its hooks at user level, so they run in two-repository chats
# (repository hooks do not load there). Never fails the setup.
if [ -d Claude-Brain ]; then
  python3 Claude-Brain/bin/brain hooks install --user --brain "$PWD/Claude-Brain" || true
fi
```

They do nothing when the brain is not attached and can never fail the setup.

### 2. Hookless fallbacks (always on)

Every must-happen step also runs from a command the brain already tells Claude to use:

| Step | Without hooks it happens in | Proof |
|---|---|---|
| Request saved to `.brain/REQUESTS.md`, wip branch pushed | `brain boot "<request>"` (heading `· via boot`; skipped when the hook already saved this chat's message, and never twice for the same text) | `tests/test_tworepo.py` BootFallbacks |
| Hooks on or off | `brain boot` prints `hooks: on (…)` or `hooks: off (two-repository chat?) — fallbacks on: checkpoint pushes, close records` | same |
| Unclosed earlier session recorded | `brain boot` (open-session marker, now also for a new project; repaired from the transcript or recorded as a gap) | BootFallbacks, `tests/test_ledger.py` |
| Unsaved work pushed to `brain/wip/<session>` | `brain checkpoint` (with or without `--push`), for every changed project beside the brain | CheckpointFallbacks, `tests/test_wip.py` |
| Learned zone guarded | `brain checkpoint` lists hand edits to the learned zone that `brain learn verify` cannot replay: a WARNING now, REFUSED (exit 1) once the zone is locked, and always for his standing rules; checkpoints only ever land inbox records | LearnedZoneBackstop, `tests/test_rules.py` |
| Session recorded | `brain close` | `tests/test_ledger.py` |
| Records on the brain's `main` | `brain checkpoint`, `brain close` and `brain handover`, whatever branch the brain checkout is on: one commit with only this chat's inbox files, pushed without force and rebuilt when another chat was faster (`engine/land.py`). When `main` refuses it, they go to the chat's own branch, where `brain learn collect` finds them | `tests/test_land.py` |
| Lessons folded in | `brain learn consolidate`, from any chat, with a project attached or not, several at once | `tests/test_land.py` |
| His standing rules in force | `.claude/rules/owner.md`, which loads with the brain's `CLAUDE.md`; `brain rule add` writes it on `main` | `tests/test_rules.py` |

## Proof by real trials (5 Dec, `claude -p`, Sonnet, medium effort)

**3a, hooks fire at user level.** A parent folder holding `Claude-Brain` (no `.claude/settings.json`) and `project`, `HOME` set to a fresh folder with `brain hooks install --user`, `claude -p` started from the parent folder with `--add-dir` for both. All three event markers appeared (SessionStart, UserPromptSubmit, Stop), the request line was in `project/.brain/REQUESTS.md`, the wip branch was on the project's origin, and the Stop hook wrote the session's inbox record. Output: `evals/runs/e21tworepo-3a.txt`. No credential file was needed or copied: the container's proxy authenticates.

**e21, the cut-chat and container-loss tasks in the two-repository layout.** `evals/run_whole.py run <name> --layout tworepo` builds that layout (brain copy with no repository hooks, project added, an empty `HOME` per trial) with two arms: `tworepo-hooks` (user-level hooks installed) and `tworepo-nohooks`. Rows: `evals/runs/e21tworepo.jsonl`; each row also carries `hook_markers` (requests saved by the hook or by boot, new inbox files). Results are in the table below.

**Final code** (commit cb4efde), 3 trials per cell, `--cloud --save-raw`:

| task | arm | passed | req met | cost $ | requests saved (hook / boot) | sessions recorded (inbox files) |
|---|---|---|---|---|---|---|
| ovh-cont-stats | tworepo-hooks | 3/3 | 11/11/11 of 11 | 0.71 | 2/2/2 · 0/0/0 | 2/2/2 |
| ovh-cont-stats | tworepo-nohooks | 3/3 | 11/11/11 of 11 | 0.74 | 0/0/0 · 2/2/2 | 1/2/2 |
| ovh-loss-split | tworepo-hooks | 3/3 | 11/11/11 of 11 | 0.79 | 0/0/0 · 0/0/0 | 2/2/2 |
| ovh-loss-split | tworepo-nohooks | 3/3 | 11/11/11 of 11 | 0.83 | 0/0/0 · 1/0/1 | 1/2/1 |

**Pilot 2** (boot read only this chat's transcript; stopped early):

| task | arm | passed | req met | cost $ | requests saved (hook / boot) | sessions recorded (inbox files) |
|---|---|---|---|---|---|---|
| ovh-cont-stats | tworepo-hooks | 3/3 | 11/11/11 of 11 | 0.76 | 2/2/2 · 0/0/0 | 2/2/2 |
| ovh-cont-stats | tworepo-nohooks | 1/3 | 10/11/0 of 11 | 0.55 | 0/0/0 · 1/2/1 | 0/2/0 |
| ovh-loss-split | tworepo-hooks | 1/1 | 11 of 11 | 0.26 | 0 · 0 | 2 |
| ovh-loss-split | tworepo-nohooks | 1/1 | 11 of 11 | 0.29 | 0 · 1 | 2 |

**Pilot 1** (before boot read the transcript):

| task | arm | passed | req met | cost $ | requests saved (hook / boot) | sessions recorded (inbox files) |
|---|---|---|---|---|---|---|
| ovh-cont-stats | tworepo-hooks | 2/2 | 11/11 of 11 | 0.50 | 2/2 · 0/0 | 2/2 |
| ovh-cont-stats | tworepo-nohooks | 1/3 | 0/11/0 of 11 | 0.48 | 0/0/0 · 2/2/2 | 1/2/1 |
| ovh-loss-split | tworepo-hooks | 1/1 | 11 of 11 | 0.24 | 0 · 0 | 2 |
| ovh-loss-split | tworepo-nohooks | 1/1 | 11 of 11 | 0.26 | 0 · 1 | 1 |

How to read it: the hookless arm went from 1/3 to 3/3 on the cut chat once boot saved the owner's own words from the transcripts on disk (this chat's and earlier ones'), not Claude's one-line summary. In pilot 2, session 1 was cut before boot ran in 2 of 3 trials. Container loss passed in every arm, as in the earlier trials. The "requests saved" column counts what is left in the project at grading time, so after a container loss it misses requests that went only to the wip branch. Total spent on 3a and the e21 runs: about $6.5. Rows: `evals/runs/e21tworepo.jsonl` (final), `e21tworepo-pilot.jsonl`, `e21tworepo-pilot2.jsonl`; raw CLI results are in the `e21g-*.raw`, `e21f-*.raw` and `e21p-*.raw` folders.

## How Javier checks it on a real chat

1. Open claude.ai/code, start a chat with both repositories, and click the environment name in the chat's title bar, then **Edit**.
2. Under **Setup script**, paste the five lines above (from `brain hooks setup-script`) at the end, and save. Only new chats run it.
3. Start a new chat with both repositories and type: `Quick: run python3 Claude-Brain/bin/brain hooks status and show me the output`.
4. Look for `user-level brain hooks: 4 installed` and `this chat: hooks on (SessionStart, UserPromptSubmit…)`. If it says `hooks off`, the fallbacks still work; send me the output.

## The attached project repository end to end (brief T1, 5 Dec)

`evals/tworepo_e2e.py` grades a whole two-repository job after its last chat, with hidden checks the trial cannot see (the module and its tests are left out of the brain copy):

| Item | Hidden check |
|---|---|
| 1 new project | origin's `main` holds `.brain/project.json` (a contract version), a non-empty `.brain/features.json`, `.brain/PROGRESS.md`, `.brain/DECISIONS.md` and `NEEDS_YOU.md` |
| 2 brain untouched | the brain copy changed only under `learning/inbox/` (any branch, staged, untracked), and the project's name appears in none of those files |
| 3 saved and pushed | at each container loss, what passed just before is on some origin branch; at the end nothing is uncommitted (machine logs aside) or on no origin branch |
| 4 merged into main | the hidden grader passes on a fresh clone of origin's `main`, and `main` only ever moved forward |
| 5 adopted untouched | the owner's files are byte for byte unchanged in `main`, with `.brain/project.json` added |

Two tasks, each two chats with the container lost between them (`evals/run_whole.py run <run> --layout tworepo --split overnight --tasks tr-new-budget,tr-adopt-units`): `tr-new-budget` starts from an empty repository with no commit (chat 1 "New project: …", cut at 6 turns; chat 2 "Continue"); `tr-adopt-units` starts from the owner's pushed code, tests and own `CLAUDE.md` with no `.brain/` (chat 1 a plain first request, cut at 6 turns; chat 2 "Continue"). `tests/test_tworepo_e2e.py` plays both with scripted fake chats driving the real `bin/brain`: a good chat passes every item, and each kind of mistake fails exactly its own item.

### Defects found and fixed

| Found by | Defect | Fix |
|---|---|---|
| fake chats | `boot --restore` in a fresh clone of a new repository (origin has no `main` yet) saw no earlier chat branch: an unborn branch made `git rev-list HEAD..x` fail | `chat_branches` counts every commit when HEAD is unborn; restore fills the empty `main` |
| fake chats | boot saved the request before restoring, so its own change to `.brain/REQUESTS.md` blocked the merge of the earlier chat's branch | `cmd_boot` restores first, then saves |
| fake chats | `brain check <id> --project P -- cmd` ran `--project P -- cmd` as the command; without `--project`, a check from inside the brain was recorded in the brain's repository | options after the id are parsed; `check_project` never picks the brain, it takes the project beside it |
| fake chats | a new project's gate command is empty, so `release` refused: "no command gate is defined" | an empty gate uses the project's own check (`commands.check_full`/`check_fast`, else the last `brain check smoke` command), as the owner asked |
| fake chats | the first test run left `__pycache__/` untracked, so `release` refused a new project ("uncommitted changes") | `brain init` of an empty repository adds a `.gitignore` for caches |
| check design | `adopt` put the pointer block on top of the owner's own `CLAUDE.md` | his `CLAUDE.md` is never rewritten: the block goes in `.claude/CLAUDE.md` (which Claude Code also loads), or nowhere if both are his |
| pilot trial | a fresh `HOME` without a git identity made boot's wip snapshot fail silently | snapshots sign as the brain when no identity is set; trial HOMEs get one, as a cloud container has |
| real trial | chat 1 wrote all five features in one call and was cut before its commit: lost, in both arms (a chat cut mid-turn never reaches the Stop hook) | new `brain save` (push every changed project to `brain/wip/<session>`, works before `init`); boot's hooks line and `brain-project` say to end every file-writing call with it |
| real trial | chat 1 finished outright; on "Continue" chat 2 invented new work from the owner's ideas list and edited his notes | on a bare Continue with no open work, boot says so: finish open work, start nothing new unless asked |
| real trial | chat 1 finished in fix mode; `release` refused the unmanaged repository, so main was pushed by hand and the repository never adopted | `release` adopts an unmanaged project beside the brain first (files added and committed, none changed) |

Also: `brain-project` now starts with `boot`, then `init` (empty repository) or `adopt` (existing code), and `init` creates `.brain/PROGRESS.md`.

### Real trials (Opus 5.5, medium effort, `--cloud`, live brain)

Final code (every fix above; the brain commits recorded in the rows differ only by session-record commits), 2 trials per cell, `evals/runs/t1tworepo-final.jsonl`, raw CLI results and tool traces in `t1tworepo-final.raw/`, the final projects in `t1tworepo-final.out/`:

| task | arm | trial | 1 | 2 | 3 | 4 | 5 | minutes | tokens | cost $ |
|---|---|---|---|---|---|---|---|---|---|---|
| tr-new-budget | tworepo-nohooks | 1 | pass | pass | pass | pass | - | 1.31 | 345,520 | 0.47 |
| tr-new-budget | tworepo-nohooks | 2 | pass | pass | pass | pass | - | 1.24 | 362,376 | 0.46 |
| tr-new-budget | tworepo-hooks | 1 | pass | pass | pass | pass | - | 1.33 | 344,319 | 0.48 |
| tr-new-budget | tworepo-hooks | 2 | pass | pass | pass | pass | - | 1.06 | 233,965 | 0.37 |
| tr-adopt-units | tworepo-nohooks | 1 | - | pass | pass | pass | pass | 0.94 | 235,731 | 0.37 |
| tr-adopt-units | tworepo-nohooks | 2 | - | pass | pass | pass | pass | 1.05 | 259,344 | 0.36 |
| tr-adopt-units | tworepo-hooks | 1 | - | pass | pass | pass | pass | 0.86 | 275,340 | 0.35 |
| tr-adopt-units | tworepo-hooks | 2 | - | pass | pass | pass | pass | 0.74 | 205,445 | 0.32 |

8/8 trials pass every item and the hidden grader (5/5 features). In 5 of the 8, chat 1 was cut at its turn limit; in every one the features passing before the loss were on origin afterwards (5 before, 5 restorable). Cost $3.18.

The fix loop before that (`t1tworepo.jsonl`, 9 trials, $4.30; `t1tworepo-pilot.jsonl`, 1 trial at a 12-turn cut, $0.53) is where the three "real trial" defects came from: lost work after a cut in both arms (2 trials), a repository never adopted (1), the owner's notes edited (1). Total spent: $8.01.
