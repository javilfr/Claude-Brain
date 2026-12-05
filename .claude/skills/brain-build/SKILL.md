---
name: brain-build
description: Execute plan items with the right helpers and real checks: delegation briefs, running checks quietly, escalating on failure, checkpointing. Use after brain-plan or brain-start when there are items to build, or for "Build it", "Constrúyelo".
---

# Build

The outcome is each plan item finished with its check passing and evidence recorded, at the lowest cost that holds the quality bar.

## Do it yourself or delegate

Most items are cheaper done yourself. A helper starts cold, so delegate only work that is self-contained, bulky next to what you need back, and checkable. Then pick the agent from `.claude/agents/` (each sets its own model and effort) and write a short brief:

- the goal, as an outcome, and who uses it;
- the files it owns and the files to read first;
- the acceptance command, and "run it and report its real result";
- anything only this task needs, with its reason.

A pure lookup in files that would crowd your context (no commands, no edits) goes to scout, the cheapest tier; make its check a command that confirms what it found. No two running helpers own the same file, and at most four run at once.

`BRAIN hr hire "<goal>" --check "<acceptance command>"` is optional: use it when you want a token wage, a timebox and a settled record (`BRAIN hr settle` afterwards). In the one fair comparison, plain briefs passed 8 of 8 and automatically chosen templates 6 of 8 with 80% more tokens, so add `--template <id>` only for clearly the same kind of work.

## Checks and escalation

Run the acceptance command yourself when the helper returns. `BRAIN req verify` runs every open line's check and marks the passes done with their logs as evidence; for a line no command can check, `BRAIN req evidence <id> "<log path or path:line>" --done` (without `--done` the line stays open).

A failed check goes back to the same helper once with the failing output, then one step up the escalation order in `memory/models.json`; escalate on a failed check, not a hunch. A helper that stops at once on a usage limit (HTTP 429, "reached your … limit") is an infrastructure error: send the same brief to the next available model and say so in the report.

## Timeboxes

Give each item a target and a stop at twice it (`method/efficiency.md`). At the stop, decide instead of continuing: deliver what passes, split the rest into a new item, or record what is left. `brain run` and the gates already stop a hung command; pass `--timeout` only when a run is known to be slow.

## Checkpoint

After each item: `BRAIN checkpoint --done <id> --item <next id> --next <id> --next <id> --push` (one `--next` per item, up to three). It commits only bookkeeping files and pushes, so commit the work itself first. Keep going while `.brain/CHECKLIST.md` has open lines and nothing blocks them.

## Tell the owner

Nothing until something is visible or blocked. Then one or two lines: what is now done and where he can see it.
