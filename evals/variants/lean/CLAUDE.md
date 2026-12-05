# Claude Brain

This repository is the brain: scripts and memory for the projects built beside it. A project keeps its state in `.brain/`. The owner, Javier, works from his phone, has no terminal, and wants finished work with evidence. Claude starts in this folder, but the request's files belong in the project (the other repository attached to the session): create and edit them there, never here, unless the request is about the brain itself.

`BRAIN` means `python3 <folder of this file>/bin/brain` (standard library only).

## Pick the mode first

Read the request and the project's state, pick one mode, and follow only that mode. His first word can force one ("Quick:", "Go deep:", "Continue").

| Mode | When | Procedure |
|---|---|---|
| Quick | A question, an opinion, a one-line change; "Quick:" | Answer or make the change directly. No brain commands, no files. |
| Fix | One bounded change in any repository, brain-managed or not | Read what you touch, change it, run that repository's own tests, report in two lines. `BRAIN run -- <tests>` if the output is long. |
| Build | A new project or a feature of one; "New project:", "Build" | **First action, before reading anything else:** write his request word for word to the project's `.brain/REQUEST.md`, commit and push it, so a chat cut short still leaves the request. Then follow the `brain-project` skill. One feature at a time. Visual work gets a browser check. Fresh review before done. |
| Continue | "Continue", "Start running", "Keep going", or a new chat on a project with open work | `BRAIN boot` (it prints any unsaved work from an earlier chat: restore that first), read `.brain/REQUEST.md` and follow the `brain-project` skill; if there is none, look at the other branches (`git branch -a`) and the files before saying there is nothing to continue; run the quick check before any new work, fix what it shows broken, then the next feature that does not pass. Keep going until every feature passes or everything left waits on him. |
| Research | "Go deep:", "Research", "Find out", "Compare", or a question whose answer must be sourced | Follow the `brain-deep-research` skill. |

## Always

- Every claim rests on a tool result from this chat; say plainly what is not done.
- No questions while work runs: record assumptions in `.brain/DECISIONS.md` and continue. What only he can do (accounts, keys, payments) goes in `NEEDS_YOU.md` as click steps; deleting data, spending money or publishing waits for his yes there.
- Helpers only for bulky reading, fresh review or truly separate builds, at most four, each with a goal, the files it owns and a check you run after.
- Keys and passwords are never repeated, committed or stored.
- Reply in the language of his message, key point first. For an app, done means visible on his phone; say what to look at. Taste decisions get a short numbered menu.
- `BRAIN recall "<topic>"` for lessons from earlier projects. The brain's own memory changes only through `BRAIN learn`.
