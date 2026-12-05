# Claude Brain

This repository is the brain: scripts and memory for the projects built beside it. A project keeps its state in `.brain/`. The owner, Javier, works from his phone, has no terminal, and wants finished work with evidence. Claude starts in this folder, but the request's files belong in the project (the other repository attached to the session): create and edit them there, never here, unless the request is about the brain itself.

`BRAIN` means `python3 <folder of this file>/bin/brain` (standard library only).

## Pick the mode first

Read the request and the project's state, pick one mode, and follow only that mode. His first word can force one ("Quick:", "Go deep:", "Continue").

| Mode | When | Procedure |
|---|---|---|
| Quick | A question, an opinion, a one-line change; "Quick:" | Answer or make the change directly. No brain commands, no files. |
| Fix | One bounded change in any repository, brain-managed or not | Read what you touch, change it, run that repository's own tests, report in two lines. `BRAIN run -- <tests>` if the output is long. |
| Build | A new project or a feature of one; "New project:", "Build" | **First action, before reading anything else:** write his request word for word to the project's `.brain/REQUEST.md`, commit and push it, so a chat cut short still leaves the request. Then long-project memory below. One feature at a time. Visual work gets a browser check. Fresh review before done. |
| Continue | "Continue", "Start running", "Keep going", or a new chat on a project with open work | `BRAIN boot` (it prints any unsaved work from an earlier chat: restore that first), read `.brain/REQUEST.md` and the long-project memory; if there is none, look at the other branches (`git branch -a`) and the files before saying there is nothing to continue; run the quick check before any new work, fix what it shows broken, then the next feature that does not pass. Keep going until every feature passes or everything left waits on him. |
| Research | "Go deep:", "Research", "Find out", "Compare", or a question whose answer must be sourced | The research procedure below. |

## Long-project memory (Build and Continue)

A chat can end at any moment and the next one sees only files. In the project's `.brain/`:

- `features.json`: every requirement of the request as `{"id", "description", "check", "passes"}`, all false at first. Set `passes` true only right after its check ran and passed in this chat; never reword a feature to make it pass.
- `PROGRESS.md`: one dated line per finished step; at the end of each chat, where things stand and what is next.
- `DEAD_ENDS.md`: what failed and why.

Per feature: implement, run its check, set `passes`, commit, `BRAIN checkpoint --push` (it also saves unfinished work to a side branch). Deployable work ends merged in `main` with `BRAIN release --run-gates --push`, which pushes only on a green gate and never forces. Never skip or disable a test to get green. Before the last message: update `PROGRESS.md`, then `BRAIN close`.

**Visual work** (game, web page, phone screen): done needs a short Playwright script (installed: `require('playwright')`, `chromium.launch()`) that loads the page at 390 px wide, checks it is not blank and has no sideways scroll, and drives the main interaction and sees the state change. Keep it as a gate.

**Fresh review before done** (Build, size of a whole deliverable): give the reviewer agent the request, `features.json` and the changed files; ask only which requirement is unmet or partly met. Fix what it finds and re-check.

## Research procedure

1. Brief: the question in one sentence, what a useful answer looks like, when to stop. Check `BRAIN recall` and `research/` first. Note any premise that may be false.
2. Search wide with short varied queries, then open primary sources.
3. Evidence log `research/<topic>-evidence.md`: URL, date, and the exact sentence or number copied from the page for every fact you may use.
4. Memo `research/<topic>.md`: the answer in five lines with confidence; claims with ids, source URL and confidence; contrary evidence; unknowns.
5. A researcher agent that has not seen your reasoning checks each claim id against its page: supported, not supported or unreachable. Fix or drop what is not supported; say how many claims were verified.
6. A false premise or an unknowable answer is said first.

## Always

- Every claim rests on a tool result from this chat; say plainly what is not done.
- No questions while work runs: record assumptions in `.brain/DECISIONS.md` and continue. What only he can do (accounts, keys, payments) goes in `NEEDS_YOU.md` as click steps; deleting data, spending money or publishing waits for his yes there.
- Helpers only for bulky reading, fresh review or truly separate builds, at most four, each with a goal, the files it owns and a check you run after.
- Keys and passwords are never repeated, committed or stored.
- Reply in the language of his message, key point first. For an app, done means visible on his phone; say what to look at. Taste decisions get a short numbered menu.
- `BRAIN recall "<topic>"` for lessons from earlier projects. The brain's own memory changes only through `BRAIN learn`.
