# The brain in chats with two repositories

The owner's main chats have two repositories attached: this one and the project. His auxiliary chats have only the project. This page says what Claude Code loads in each, how the brain makes up for what is missing, and what showed it. Checked with Claude Code 2.1.354 on 22 and 24 December 2026; the results of the 5 December trials are in the git history of this file and in `evals/runs/e21tworepo*.jsonl`.

## What loads

| Part | Only the project attached | Brain and project attached |
|---|---|---|
| `CLAUDE.md`, `.claude/rules/` | the project's | both |
| `.claude/skills/`, `.claude/agents/` | the project's | both |
| Hooks and `env` in `.claude/settings.json` | run | **do not run**, for either repository |
| Hooks in a skill's own header | run once the skill is used | **run once the skill is used** |
| Hooks in `~/.claude/settings.json` | run | run |

A skill's hooks: `UserPromptSubmit`, `Stop` and `PreToolUse` run from the moment the skill is used, and still after a compaction; for the calls of helpers they do not run. `SessionStart` and `PreCompact` are accepted there but never run. `/clear`, `/resume` and a container restart remove them until the skill is used again; after a restart the brain's next commands say so until one of them runs again, three times at most (one line can be lost to `| head` or `| tail`).

**A helper has no helpers of its own** in a cloud chat (`CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH=1`): the tool is not there, whatever the agent's file says. A finished helper can be woken with `SendMessage`; it still knows everything. Every trial that measures how the brain works sets the same limit.

## What must happen, and what makes it happen

| Step | Main chat (two repositories) | Auxiliary chat (project only) |
|---|---|---|
| His messages are saved, also those typed while Claude works | `boot`, `checkpoint` and `save` read them from the transcript; every turn once `brain-project` or `brain-create` is in use (its header hooks) | the project's own hook, `.brain/hooks/chat.py` |
| Unfinished work is pushed to `brain/wip/<session>` | every turn once `brain-project` or `brain-create` is in use; `save` after each call that writes; `checkpoint` | the service itself makes the chat commit and push at the end of a turn |
| Earlier work is found and brought back | `boot --restore` | not needed: it starts from the main chat's branch |
| After a compaction it goes on from the files | `CLAUDE.md` is read again and says `BRAIN resume` first | the project's hook reminds it of its brief |
| A newer brain and new standing rules reach a chat that stays open for days | `boot`, `resume` and `chats open` first bring its copy up to `main` and say what to read again (`engine/fresh.py`) | not needed: it lives for hours |
| Pictures, and somebody from outside who looks at them | the chat starts its `illustrator`s, the `eye`, the `guest` and the last `builder` itself and wakes them with `SendMessage`: a helper has no helpers in a cloud chat | the same, with the kinds in the project's `.claude/agents/` |
| A helper carries only the tools it needs | `named_helpers.py` in the skills' headers sends one without a kind back, once; the corrected workflow starts from the chat's own folder of scripts, the only place besides its working folders from which the tool takes a file | the same check as `.brain/hooks/named_helpers.py`, and `reader`, `eye`, `guest`, `builder`, `illustrator`, `reviewer` in the project's `.claude/agents/` |
| Costs and lessons are recorded | `close --push`; `boot` repairs a chat that was cut | its report, collected by `chats merge` |

## Hooks at user level (optional)

`python3 bin/brain hooks setup-script` prints lines for an environment's setup script. They put the brain's five hooks into the user's settings before a chat starts, so that they run from the first message. Nothing above needs them. They are safe in a chat without the brain: each command first looks whether its script exists (without that, Python's "no such file" error would block every message). `brain hooks status` says whether hooks ran in this chat.

## What showed it

- 22 December, live, with two repositories: three messages of a chat, one of them typed while it worked, were in the project's `.brain/REQUESTS.md` word for word, and `brain/wip/<session>` was pushed after each turn. After `/compact` the chat ran `brain resume` by itself, treated an older note as something to check, and went on with the right step.
- 24 December, live: in this chat a helper had no tool for starting helpers, though its file named one. A workflow without kinds was stopped once by the hook in a skill's header; the model wrote `agentType: 'reader'` into the kept script and started it. After a restart the hook was gone until the skill was used again.
- 5 December: a chat cut in its first turns, and a container lost in the middle, continued correctly 3 of 3 times each, with and without hooks. In those trials only the project was lost; the brain's copy and the transcripts stayed. Since 22 December a lost container in the trials takes them too, as in reality, so these figures are to be measured again before they are quoted. `evals/tworepo_e2e.py` grades a whole two-repository job after its last chat; `tests/test_tworepo_e2e.py` plays it with scripted chats.

- `evals/fleet/` plays a whole long project: a main chat, auxiliary chats at once, a lost container, a refused branch, and a new chat that finishes. It grades what ends in `main`.

A trap for trials: Claude Code does not load `CLAUDE.md` or `.claude/rules/` from a folder inside a session's scratchpad. Run live trials somewhere else and check that the text was loaded.
