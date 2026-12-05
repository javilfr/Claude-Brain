---
name: brain-project
description: Long-project memory for Build and Continue: features list with pass flags, progress log, dead ends, checkpoint per feature, browser check for visual work, fresh review before done. Use whenever building or continuing a project or feature.
---

# Long-project memory (Build and Continue)

A chat can end at any moment and the next one sees only files. In the project's `.brain/`:

- `features.json`: every requirement of the request as `{"id", "description", "check", "passes"}`, all false at first. Set `passes` true only right after its check ran and passed in this chat; never reword a feature to make it pass.
- `PROGRESS.md`: one dated line per finished step; at the end of each chat, where things stand and what is next.
- `DEAD_ENDS.md`: what failed and why.

Per feature: implement, run its check, set `passes`, commit, `BRAIN checkpoint --push` (it also saves unfinished work to a side branch). Deployable work ends merged in `main` with `BRAIN release --run-gates --push`, which pushes only on a green gate and never forces. Never skip or disable a test to get green. Before the last message: update `PROGRESS.md`, then `BRAIN close`.

**Visual work** (game, web page, phone screen): done needs a short Playwright script (installed: `require('playwright')`, `chromium.launch()`) that loads the page at 390 px wide, checks it is not blank and has no sideways scroll, and drives the main interaction and sees the state change. Keep it as a gate.

**Fresh review before done** (Build, size of a whole deliverable): give the reviewer agent the request, `features.json` and the changed files; ask only which requirement is unmet or partly met. Fix what it finds and re-check.
