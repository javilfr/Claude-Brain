# The brain in chats with two repositories

The owner's main chats have two repositories attached: this one and the project. His auxiliary chats have only the project. This page says what Claude Code loads in each, how the brain makes up for what is missing, and what showed it. Checked with Claude Code 2.1.354 on 22 December 2026; the results of the 5 December trials are in the git history of this file and in `evals/runs/e21tworepo*.jsonl`.

## What loads

| Part | Only the project attached | Brain and project attached |
|---|---|---|
| `CLAUDE.md`, `.claude/rules/` | the project's | both |
| `.claude/skills/`, `.claude/agents/` | the project's | both |
| Hooks and `env` in `.claude/settings.json` | run | **do not run**, for either repository |
| Hooks in a skill's own header | run once the skill is used | **run once the skill is used** |
| Hooks in `~/.claude/settings.json` | run | run |

A skill's hooks: `UserPromptSubmit` and `Stop` run from the moment the skill is used, and still after a compaction. `SessionStart` and `PreCompact` are accepted there but never run. `/clear`, `/resume` and a container restart remove them until the skill is used again.

## What must happen, and what makes it happen

| Step | Main chat (two repositories) | Auxiliary chat (project only) |
|---|---|---|
| His messages are saved, also those typed while Claude works | `boot`, `checkpoint` and `save` read them from the transcript; every turn once `brain-project` or `brain-create` is in use (its header hooks) | the project's own hook, `.brain/hooks/chat.py` |
| Unfinished work is pushed to `brain/wip/<session>` | every turn once `brain-project` or `brain-create` is in use; `save` after each call that writes; `checkpoint` | the service itself makes the chat commit and push at the end of a turn |
| Earlier work is found and brought back | `boot --restore` | not needed: it starts from the main chat's branch |
| After a compaction it goes on from the files | `CLAUDE.md` is read again and says `BRAIN resume` first | the project's hook reminds it of its brief |
| A newer brain and new standing rules reach a chat that stays open for days | `boot`, `resume` and `chats open` first bring its copy up to `main` and say what to read again (`engine/fresh.py`) | not needed: it lives for hours |
| Costs and lessons are recorded | `close --push`; `boot` repairs a chat that was cut | its report, collected by `chats merge` |

## Hooks at user level (optional)

`python3 bin/brain hooks setup-script` prints lines for an environment's setup script. They put the brain's four hooks into the user's settings before a chat starts, so that they run from the first message. Nothing above needs them. They are safe in a chat without the brain: each command first looks whether its script exists (without that, Python's "no such file" error would block every message). `brain hooks status` says whether hooks ran in this chat.

## What showed it

- 22 December, live, with two repositories: three messages of a chat, one of them typed while it worked, were in the project's `.brain/REQUESTS.md` word for word, and `brain/wip/<session>` was pushed after each turn. After `/compact` the chat ran `brain resume` by itself, treated an older note as something to check, and went on with the right step.
- 5 December: a chat cut in its first turns, and a container lost in the middle, continued correctly 3 of 3 times each, with and without hooks. In those trials only the project was lost; the brain's copy and the transcripts stayed. Since 22 December a lost container in the trials takes them too, as in reality, so these figures are to be measured again before they are quoted. `evals/tworepo_e2e.py` grades a whole two-repository job after its last chat; `tests/test_tworepo_e2e.py` plays it with scripted chats.

- `evals/fleet/` plays a whole long project: a main chat, auxiliary chats at once, a lost container, a refused branch, and a new chat that finishes. It grades what ends in `main`.

A trap for trials: Claude Code does not load `CLAUDE.md` or `.claude/rules/` from a folder inside a session's scratchpad. Run live trials somewhere else and check that the text was loaded.
