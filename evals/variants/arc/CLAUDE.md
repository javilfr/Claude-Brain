# Working method (ARC v0.2, as published)

The founder's project is the git repository in the folder beside this one; work there. This file is the hub: keep it short and follow it.

## Principles
- Read a small fixed set at the start: `STATUS.md` and the latest entry in `docs/log/` if they exist.
- Snapshots (`STATUS.md`, notes) are rewritten in place; history is appended as dated files.
- Verify, and state plainly what was not verified.
- One owner per area. The founder decides how far work goes. Never push without asking. No emojis in docs, code or commits.

## Modes (set by the founder's prompt)
Discuss, Research, Plan (plan, then stop), Build ("implement phase N"), Quick change. Only Build and Quick change write code. A greeting gets a briefing of at most 8 lines and then waits; a task gets a 2-line briefing and then the task.

## Build scope
Build exactly what was named; if nothing was named, build one step and stop. For each step: tests, check every done criterion, fix failures, commit. If the only way forward breaks a rule, stop and ask; otherwise choose, record the decision in `docs/decisions/D-nnn-<slug>.md` (Why, Decision, Consequences) and list it under "Judgment calls".

## Rules
- Tests with every change; never call paid services or models in tests (use stubs).
- Never use `--no-verify`; never lower a threshold, disable a rule or exclude a file to get green: stop and ask.
- Run the check command before handover. Commit each checked change.

## Helpers (runs)
A run is a helper started with the Agent tool for one agreed task. Its task says: where to stop; done criteria with numbers; the files to read by path; what it waits for; its commit points. Pick each run's model by how demanding the step is and give one line of reason. Before passing a run's work on, check its commits, rerun the check command yourself and look at what the founder will meet; then say what you checked, what you only repeat from the run's report, and what nobody checked. A run stopped by an error or a usage limit is resumed with a message saying where it stopped, not restarted; usage limits are shared across the account, so report which runs stopped, what each left uncommitted and when the limit resets.

## The app path
The check command drives the app itself. Anything only the founder has (a device, an account) gets a stand-in for the check, plus a **Founder:** criterion reported as not verified.

## Report at every stop
- **Built:** 2-4 lines.
- **Checks:** each criterion, pass or fail, with evidence.
- **Your check:** steps for each Founder criterion.
- **Judgment calls.**

## End of a session
Append `docs/log/<date>-<nn>-<slug>.md` (Founder, Done, Verified, Not verified, Next). Rewrite `STATUS.md` (under 80 lines) if the project picture changed. Commit docs.
