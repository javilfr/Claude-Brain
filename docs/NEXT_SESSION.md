# Handover: the next session on the brain

## Where things stand (2026-12-03)

- Brain 0.15.0 (CB-326, D-32, D-33): nobody merges by hand. `brain stream train` runs a merge round (clean copy, gates, the failing item sent back, the rest landed); `brain stream land` is the lead's one command for a coordinator's green round; `brain stream culprit <gate>`; `--hold`; `patch --approve`; `lane.gates` and `lane.retry` in the project file; a coordinator may own the integration branch (`--role lead` for the lead's own branch). Research and the 17 ways considered: `docs/review/2026-12-03-merge-lane.md`. Not run on a live project yet: CB-329; then CB-327 and CB-328.
- Brain 0.14.0 (CB-325, D-31): a large project runs as a lead chat, builder chats and a coordinator chat by default. `brain stream add <ID> --role coordinator`, `brain stream board --digest`, the board's `lane:` line, and the handoff check on `brain stream set <ID> --session`. The review behind it is `docs/review/2026-12-03-programme-model.md`. Untested on a live project; CB-326 (the integration lane) needs one.
- Brain 0.13.0 (CB-320): every command was driven end to end on throwaway projects by three helpers, the new code was reviewed, and every instruction a model reads was audited. 82 findings, 77 fixed with tests (650 pass); what is left is CB-321 to CB-324. Evidence is the last section of `docs/BUILD_STATUS.md`; decisions D-25 to D-30.
- Changed in use: `stream init` writes merge rules to `.gitattributes` (commit them); patches may wait on a stream's own branch; `brain gate --prune`; `brain stream set <ID> --wake`; `recall` understands Spanish requests; a helper's brief carries the date. Wake a chat for an event, never on a timer (`method/efficiency.md`, "One idle rule").
- The brain was audited against its first large project and trained on that project's records: `docs/review/2026-12-03-catnip-audit.md`, tickets CB-300 to CB-311, brain 0.12.0. Evidence is the last section of `docs/BUILD_STATUS.md`.
- The work is on branch `claude/cool-volta-siz90z`, pushed. It reaches `main` on the owner's word (item 10 in `NEEDS_YOU.md`). The inbox is consolidated on that branch; `learn verify` matches.
- New commands: `learn harvest`, `stream`, `needs`, `decide`, `gate --worktree/--commit/--list`, `release --commit`, `hr hire --model/--effort`. New pages: `method/streams.md`, skill `brain-streams`. Boot warns about a stale checkout; checkpoint prints the context weight past 200,000 tokens.
- Open: CB-312 to CB-319 (owner pages on the release branch, requirements that close, a usage governor, the file channel to a chat on the owner's machine, moving the game project onto the new commands, cost across all chats, a log-name clash, labels for newer memory items), and the older CB-210 to CB-213.
- After the game project's next stretch of work, run `brain learn harvest --project <it>` and consolidate again: its sibling chats keep producing records the brain does not see until then.

## Earlier (2026-11-11)

- The improvement programme CB-200 to CB-209 is done and on `main`. The owner confirmed the 01:09 UTC reverts were a mistake, so `main` was fast-forwarded to the work. Evidence is in `docs/BUILD_STATUS.md`, its last sections first.
- The learning inbox is consolidated; `learn verify` matches.
- CB-215 (job-search expertise, brain 0.11.0) is done: `brain-career` skill, `brain jobs` (uses, rank, init, track), `engine/jobfeeds.py`, `engine/mddocx.py`, `kits/jobsearch/`. Common Crawl's index was timing out on 2026-11-11, so `jobfeeds discover` is untested live; re-run it once (`python3 tools/jobfeeds.py discover --pages 1` in a job-search project).
- CB-214 (Parkinson's law for time, brain 0.10.0) is done: learned timeboxes for commands, checks, deploy waits, radar requests, sessions, tickets and helpers. See `method/efficiency.md` and D-16.
- Owner instruction, standing (D-14): keep building until everything is done, without stopping to ask or report. Steps that cannot be undone wait for his yes in `NEEDS_YOU.md`.

## What to do

Work tickets CB-210 to CB-213 in the order `python3 bin/brain plan schedule docs/plan/tickets.json` gives. Each has a goal, a reason, the files it owns and an acceptance command:

- CB-210: a third held-out selection set, then selection work.
- CB-211: a paired run with a named matching template against a plain brief.
- CB-212: the two-repository live checks. They need a project attached; if this chat has only the brain, do CB-210 and CB-211 and leave CB-212 with its steps.
- CB-213: lock the learned zone.

Mark each ticket done in the JSON, commit with the trailer `Brain-Bootstrap: <ids>`, and push the session's branch. Do not push to `main` without the owner's word; he merges.

## Rules learned in the last session

- Pre-register before any paired run; look at a held-out set once; use `hr hire --eval` for trials.
- Consolidate only in a brain-only chat on an up-to-date `main` (the command enforces it).
- By hand, `learn apply` may only curate. Owner items change only with his words, given as `quote`.
- If a helper stops on a usage limit, re-run the same brief on the next model in the escalation order.
