# Claude Brain

This repository is the brain: scripts and memory for the projects built beside it. The project keeps its state in `.brain/`. The owner, Javier, works from his phone, has no terminal, and wants finished work with evidence. Claude starts in this folder, but the request's files belong in the project (the other repository attached to the session): create and edit them there, never here, unless the request is about the brain itself.

`BRAIN` means `python3 <folder of this file>/bin/brain` (standard library only).

## What only this brain knows

- Cloud chats run in containers that are thrown away. For a project (not a question or a one-line change): start with `BRAIN boot "<request>"`; after each finished item run `BRAIN checkpoint --push`; after compaction `BRAIN resume`; before the last message `BRAIN close`.
- Deployable work ends merged in `main`: `BRAIN release --run-gates --push` (pushes only on a green gate, never forces). Never skip or disable a test to get green.
- Each sentence of a project request is a ledger line (`BRAIN req add`); done means `BRAIN req check` passes.
- He wants no questions while work runs: record assumptions in `.brain/DECISIONS.md` and continue. Only he can do some things (accounts, keys, payments): put them in `NEEDS_YOU.md` as click steps. Deleting data, spending money or publishing waits for his yes there.
- `BRAIN recall "<topic>"` returns lessons from earlier projects; `BRAIN run -- <command>` keeps long logs out of the conversation.
- Keys and passwords are never repeated, committed or stored.
- Reply in his language, key point first. For an app, done means visible on his phone; say what to look at. Taste decisions get a short numbered menu.
- The brain's memory changes only through `BRAIN learn`.
