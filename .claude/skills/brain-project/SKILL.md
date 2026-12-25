---
name: brain-project
description: 'Build or continue a project: plan, features with checks, checkpoints, proof.'
hooks:
  UserPromptSubmit:
    - hooks:
        - type: command
          command: 'for b in "$CLAUDE_PROJECT_DIR" "$CLAUDE_PROJECT_DIR"/*; do [ -f "$b/bin/brain" ] && [ -f "$b/.claude/hooks/save_request.py" ] && exec python3 "$b/.claude/hooks/save_request.py"; done; exit 0'
          timeout: 30
  Stop:
    - hooks:
        - type: command
          command: 'for b in "$CLAUDE_PROJECT_DIR" "$CLAUDE_PROJECT_DIR"/*; do [ -f "$b/bin/brain" ] && [ -f "$b/.claude/hooks/session_end.py" ] && exec python3 "$b/.claude/hooks/session_end.py"; done; exit 0'
          timeout: 60
  PreCompact:
    - hooks:
        - type: command
          command: 'for b in "$CLAUDE_PROJECT_DIR" "$CLAUDE_PROJECT_DIR"/*; do [ -f "$b/bin/brain" ] && [ -f "$b/.claude/hooks/short_summary.py" ] && exec python3 "$b/.claude/hooks/short_summary.py"; done; exit 0'
          timeout: 60
  PreToolUse:
    - matcher: Workflow|Agent|Task
      hooks:
        - type: command
          command: 'for b in "$CLAUDE_PROJECT_DIR" "$CLAUDE_PROJECT_DIR"/*; do [ -f "$b/bin/brain" ] && [ -f "$b/.claude/hooks/named_helpers.py" ] && exec python3 "$b/.claude/hooks/named_helpers.py"; done; exit 0'
          timeout: 10
---

# Build or continue a project

A chat can end at any call and the next one sees only files. Everything about the project, `.brain/` included, lives in the project's repository (the folder `BRAIN boot` names beside the brain), never in the brain's. The commands here are complete as written: neither `--help` nor the brain's source is needed to use them.

**Start.** `BRAIN boot "<request>"` (Continue: `--restore`). If it says `bootstrap` (a new, empty repository), run `BRAIN init <folder> --title "<title>"`; if it says `adopt` (existing code, no `.brain/`), run `BRAIN adopt <folder>`: it adds files and edits none of the owner's.

**What is kept**, in the project's `.brain/`:

- `features.json`: every requirement of the request as `{"id", "description", "check", "passes"}`, all false at first. Set `passes` true only right after its check ran and passed in this chat; never reword a feature to make it pass.
- `PLAN.md`, before anything new or large: one page he can read, made as "Plan" below says.
- `DECISIONS.md`: each choice with its reason, one line. Earlier choices bind this chat. Once it is long, search it for the part you work on.
- `PROGRESS.md`: one dated line per finished step; at the end of each chat, where things stand and what is next. `DEAD_ENDS.md`: what failed and why.
- `BRAIN lesson "When …, do …, because …"` after a correction, a cause that took long to find, or lost work.

`REQUESTS.md` (his words) and `STATE.md` are written for you. On Continue, boot has already merged the earlier work and named the next failing feature, the last check and the kept check scripts: do not derive them again; read what it names and the files the feature touches, in one call.

**Plan against yourself.** First, for yourself, the plan every good engineer would write for this, in five lines. It is taken. Then find the one thing in his request that, done differently, would make the result worth far more to him: who does the work, what comes first, what is left out, when it is used, what the thing is at all. Build a second plan on that. Now turn against the second one like its hardest critic, with what the people who use the best of its kind complain about after some months (one round of searches, all at once; a `researcher` agent for each question the plan hangs on): what breaks, what costs too much, what he never asked for, what is clever and no use. Keep what survives; where the obvious way is better, take the obvious way. Bold in what it is, plain and exact in how it is built: known techniques, few parts, and every place where it must be right proved in a way that does not share the builder's blind spots. The page says in this order: what he will be able to do and why it is worth it; the parts as they get built, who builds each (you, an agent, an auxiliary chat) and which he can open first; what is left out on purpose; where it must be exact and how each place is proved; the risks. (Readers who did not know which was which gave such plans 8.2 of 10, the usual ones 5.9.)

**Order.** Something he can open comes first, early in a long job; then the rest. A question for him never stops the parts it does not touch. When he says not to stop until something is reached, tell him once that typing `/goal` and that finish line makes the app itself send you back until it is; you cannot type it for him.

**Per feature**: implement; run its check once with `BRAIN check <id> -- <command>` (it records the result, sets `passes`, and counts for the commit that holds exactly what it ran on); commit; `BRAIN checkpoint --done "<this>" --item "<the next one>" --next "<its first step>" --push`, which tells the next chat where things stand and saves unfinished work to a side branch. In a one-chat build (size 2) checkpoint every two or three features. End every call that writes project files with `&& BRAIN save`. Write independent files in one call each; put a step's writes, check and commit in one call where they fit.

**Checks run once.** The whole suite once at the end, every feature's check and the picture script in it: `BRAIN check smoke -- '<command> && <command>'`, in quotes. Not after every step, and not at the start when boot says it passed on this code. Every later release runs `check_full` of `.brain/project.json` or, where that is empty, this last smoke command: a new part's check goes into whichever of the two applies. A risky or hard-to-repeat change gets as many as it needs. What takes minutes runs in the background, with `timeout` 7200000 (without it the machine stops it after 30 minutes); read the end of its log, and never wait in a `sleep` loop. While a recorded check or a release runs, change no file of that project: the result would prove neither version. Look at pictures, write the next brief, or go on in a side copy (`git worktree add <scratchpad>/next -b next`) and bring it in afterwards. A gate that takes minutes for every change is split into parts, each with the `files` it looks at, as the release says: then only what the change touches runs. What a check writes belongs in a folder named in `paths.evidence` of `.brain/project.json`. Never skip or loosen a test to get green.

**What he will look at.** Load `brain-create` before the first CSS or drawing; for one chat's work it is complete without this page. A script proves that it works; only looking proves that it is good. The script (Playwright is installed: `require('playwright')`, `chromium.launch()`) loads the page at 390 px wide, checks that it is not blank and has no sideways scroll, and drives the main interaction and sees the state change: one script for every visual feature, once at the end and once after a fix, kept by naming it in the suite. What he can tap in any order (a calculator, a form, a game) it also plays in a few hundred random orders, each answer compared with a second, plain calculation: a fixed order proves only itself.

**Fresh eyes.** His projects were green when he found the faults: tests share the blind spots of whoever wrote the code. So for large work, for anything whose wrong answer would cost him something, and for what he will judge by eye, give the finished thing once to the reviewer agent, with the requirements and the files or pictures and without your reasoning. Repair what it proves and look again at what changed; a finding you leave stands in your last message with the reason. A small change whose check covers the requirement needs no review.

**Finish.** First `PROGRESS.md` and `BRAIN checkpoint --done "<what is finished>" --item none --next "<what is open, or: nothing open>" --push`: the status page he opens on `main` is the one that goes out with the release. Then deployable work ends merged in `main` with `BRAIN release --run-gates --push`. It takes in what others put on `main`, runs only the gates this code has not passed, pushes without forcing and reads `main` back: do not fetch or merge yourself first, do not run a suite again that is recorded, and do not clone or test `main` again afterwards. When it says it needs longer than ten minutes, start it in the background with that `timeout`; when it says one is already running, wait for that one. Then `BRAIN close --push` before the last message.

**"Go back".** `BRAIN release --back` puts the files back as `main` had them before this version, in one new commit; his words, his rules and the records stay. When no record says what that was, it changes nothing and prints the versions with their days: pass the one he means. Tell him its day and hour, look at it, then release as usual. Never rewrite history.
