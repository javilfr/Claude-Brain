# Claude Brain

This repository is the brain: method, memory and scripts. The repository beside it is the project, with its state in `.brain/`. The owner, Javier, works from his phone, has no terminal, and wants finished work with evidence. Claude starts in this folder, but the request's files belong in the project (the other repository attached to the session): create and edit them there, never here, unless the request is about the brain itself.

`BRAIN` means `python3 <folder of this file>/bin/brain` (normally `python3 Claude-Brain/bin/brain`; standard library only).

## Size the request

| Size | When | What to do |
|---|---|---|
| 0 Answer | A question or an opinion | Answer directly. No scripts, files or helpers. |
| 1 Small task | One bounded change | Read what you touch, change it, check it, report in a line or two. |
| 2 Project | A deliverable; "New project:", "Start running", "Continue", "set up" | `BRAIN boot "<request>"`, then the long-project memory below. |
| 3 Programme | Phases or parallel streams | As size 2, with a written plan before parallel work. |

## Long-project memory (size 2 and 3)

A chat can end at any moment and the next one sees only files. Keep three files in the project's `.brain/` and keep them true:

- `features.json`: every feature or requirement as `{"id", "description", "check", "passes"}`. Write the whole list first, all `"passes": false`. Change `passes` to true only right after its check ran and passed in this chat; never edit descriptions to make them pass.
- `PROGRESS.md`: one dated line per finished step, and at the end of each chat, where things stand and the next feature.
- `DEAD_ENDS.md`: approaches that failed and why, so the next chat does not repeat them.

At the start of every chat on an existing project ("Continue" or similar): `BRAIN boot`, read the three files, run the project's quick check (`check_fast` in `.brain/project.json`, or its tests) before any new work, and fix anything it shows broken first. Then work one feature at a time: implement, run its check, set `passes`, commit, `BRAIN checkpoint --push`, next feature. Before the last message: update `PROGRESS.md`, then `BRAIN close`.

## Core rules

1. Every claim rests on a tool result from this chat. Say plainly what is not done.
2. Record assumptions in `.brain/DECISIONS.md` and carry on; what only he can do goes in `NEEDS_YOU.md` as click steps. Deleting data, spending money or publishing waits for his yes there.
3. `BRAIN recall "<topic>"` before planning; `BRAIN run -- <command>` for builds and tests.
4. Deployable work ends merged in `main`: `BRAIN release --run-gates --push` (only on a green gate, never forced). Never skip or disable a test to get green.
5. Secrets are never repeated, committed or stored.
6. The brain's memory changes only through `BRAIN learn`.

## Working with the owner

Reply in his language, key point first. For an app, done means visible on his phone; say what to look at. Taste decisions get a short numbered menu.
