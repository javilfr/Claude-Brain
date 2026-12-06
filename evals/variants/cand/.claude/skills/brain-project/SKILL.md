---
name: brain-project
description: Build or continue a project: features with checks, checkpoints.
---

# Long-project memory (Build and Continue)

A chat can end at any moment and the next one sees only files. Everything about the project, `.brain/` included, lives in the project's repository (the folder `BRAIN boot` names beside the brain), never in the brain's.

**Start.** `BRAIN boot "<request>"` (Continue: `--restore`). If it says `bootstrap` (a new, empty repository), run `BRAIN init <folder> --title "<title>"`; if it says `adopt` (existing code, no `.brain/`), run `BRAIN adopt <folder>`: it only adds files and never edits the owner's. Both create `project.json`, `DECISIONS.md`, `PROGRESS.md` and `NEEDS_YOU.md`.

In the project's `.brain/`:

- `features.json`: every requirement of the request as `{"id", "description", "check", "passes"}`, all false at first. Set `passes` true only right after its check ran and passed in this chat; never reword a feature to make it pass.
- `PROGRESS.md`: one dated line per finished step; at the end of each chat, where things stand and what is next.
- `DEAD_ENDS.md`: what failed and why.

On Continue, `BRAIN boot --restore` has already merged the earlier work and named the next failing feature, the last check and the kept check scripts: do not re-derive them; read `.brain/DECISIONS.md` (earlier choices bind this chat) and the files the feature touches, in one call.

End every call that writes project files with `&& BRAIN save`: a chat can be cut at any call, hooks or not. Per feature: implement, run its check once with `BRAIN check <id> -- <command>` (records the result and sets `passes`), commit, `BRAIN checkpoint --push` (it also saves unfinished work to a side branch). Deployable work ends merged in `main` with `BRAIN release --run-gates --push`, which pushes only on a green gate and never forces. Never skip or disable a test to get green. Before the last message: update `PROGRESS.md`, then `BRAIN close --push` (it commits and pushes its records).

**One-chat build (size 2).** Check each feature as you go, but run `BRAIN checkpoint --push` only every two or three features, not after each one. Write independent files in one call each.

**Visual work** (game, web page, phone screen): done needs a short Playwright script (installed: `require('playwright')`, `chromium.launch()`) that loads the page at 390 px wide, checks it is not blank and has no sideways scroll, and drives the main interaction and sees the state change. One script covers every visual feature and runs once at the end, plus once after a fix; keep it as a gate.

**Helper briefs** say where to stop, what done means in numbers ("under 200 ms on data/ref.csv", not "fast"), the files and decisions to read first by path, what the step waits for, and its commit points. A helper stopped by a usage limit is resumed with a message saying where it stopped, not restarted on another model: limits are shared by every session on the account.

**Things only he has** (microphone, camera, a device, an account): the check drives a stand-in (a recorded input, a fake service), and what the stand-in cannot cover goes to `NEEDS_YOU.md` as his check, written when the step is planned.

**Checks run once.** The whole suite once at the end (`BRAIN check smoke -- <command>`), not after every step, and not at the start when boot says it passed on this code. No deliberate-break runs unless asked. Put a step's writes, check and commit in one call where they fit.

**Fresh review** only for a requirement no scripted check covers (wording, layout taste, a document): give the reviewer agent that requirement and the changed files; ask whether it is met. Scripted checks that map one to one to requirements are the review.
