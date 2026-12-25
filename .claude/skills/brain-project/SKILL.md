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
  PreToolUse:
    - matcher: Workflow|Agent|Task
      hooks:
        - type: command
          command: 'for b in "$CLAUDE_PROJECT_DIR" "$CLAUDE_PROJECT_DIR"/*; do [ -f "$b/bin/brain" ] && [ -f "$b/.claude/hooks/named_helpers.py" ] && exec python3 "$b/.claude/hooks/named_helpers.py"; done; exit 0'
          timeout: 10
  PostToolUse:
    - hooks:
        - type: command
          command: 'for b in "$CLAUDE_PROJECT_DIR" "$CLAUDE_PROJECT_DIR"/*; do [ -f "$b/bin/brain" ] && [ -f "$b/.claude/hooks/limit.py" ] && exec python3 "$b/.claude/hooks/limit.py" hook; done; exit 0'
          timeout: 10
---

# Build or continue a project

A chat can end at any call and the next one sees only files. Everything about the project, `.brain/` included, lives in the project's repository (the folder `BRAIN boot` names beside the brain), never in the brain's. The commands here are complete as written: neither `--help` nor the brain's source is needed to use them.

**Start.** `BRAIN boot "<request>"` (Continue: `--restore`). If it says `bootstrap` (a new, empty repository), run `BRAIN init <folder> --title "<title>"`; if it says `adopt` (existing code, no `.brain/`), run `BRAIN adopt <folder>`: it adds files and edits none of the owner's.

**What is kept**, in the project's `.brain/`:

- `features.json`: every requirement of the request as `{"id", "description", "check", "passes"}`, all false at first. `BRAIN check <id>` sets `passes`. By hand set it only for a feature whose own check you know is in the suite that has just passed, or that you have just judged by looking: one by one, never all of them in a loop. Never reword a feature to make it pass.
- `PLAN.md`, before anything new or large: one page he can read, made as "Plan" below says.
- `DECISIONS.md`: each choice with its reason, one line. Earlier choices bind this chat. Once it is long, search it for the part you work on.
- `PROGRESS.md`: one dated line per finished step; at the end of each chat, where things stand and what is next.
- `BRAIN lesson "When …, do …, because …" --paths <folders>` after a correction, a way that failed, a cause that took long to find, or lost work. `BRAIN lessons <folder/>` finds those of a folder again: ask it before you work there.

`REQUESTS.md` (his words, also those he types while you work) and `STATE.md` are written for you, at the latest by the next `BRAIN checkpoint`: copy neither by hand, also when the file is not there yet. On Continue, boot has already merged the earlier work and named the next failing feature, the last check and the kept check scripts: do not derive them again; read what it names and the files the feature touches, in one call.

**Plan against yourself.** First, for yourself, the plan every good engineer would write for this, in five lines. It is taken. Then find the one thing in his request that, done differently, would make the result worth far more to him: who does the work, what comes first, what is left out, when it is used, what the thing is at all. Build a second plan on that. Now turn against the second one like its hardest critic, with what the people who use the best of its kind complain about after some months (one round of searches, all at once; a `researcher` agent for each question the plan hangs on): what breaks, what costs too much, what he never asked for, what is clever and no use. Keep what survives; where the obvious way is better, take the obvious way. Bold in what it is, plain and exact in how it is built: known techniques, few parts, and every place where it must be right proved in a way that does not share the builder's blind spots. The page says in this order: what he will be able to do and why it is worth it; the parts as they get built, who builds each (you, an agent, an auxiliary chat) and which he can open first; what cannot be done, or cannot be checked, as he asked for it, and what he gets instead; what is left out on purpose; where it must be exact and how each place is proved; the risks. (Readers who did not know which was which gave such plans 8.2 of 10, the usual ones 5.9.)

**Order.** Something he can open comes first, early in a long job; then the rest. A question for him never stops the parts it does not touch. When he says not to stop until something is reached, tell him once that typing `/goal` and that finish line makes the app itself send you back until it is; you cannot type it for him.

**Per feature**: implement; run its check once with `BRAIN check <id> -- <command>` (it records the result, sets `passes`, and counts for the commit that holds exactly what it ran on); commit; `BRAIN checkpoint --done "<this>" --item "<the next one>" --next "<its first step>" --push`, which tells the next chat where things stand and saves unfinished work to a side branch. In a one-chat build (size 2) checkpoint every two or three features. Begin every call with `cd <project folder> &&`: the shell can go back to the folder above by itself, and what you write then lands in the wrong place. End every call that writes project files with `&& BRAIN save`. Write independent files in one call each; put a step's writes, check and commit in one call where they fit.

**Checks run once.** The whole suite once at the end, every feature's check and the picture script in it: `BRAIN check smoke -- '<command> && <command>'`, in quotes. Not after every step, and not at the start when boot says it passed on this code. Every later release runs the `gates` of `.brain/project.json`. A gate without a command of its own takes `check_full`, else `check_fast`, else this last smoke command; after `adopt` it usually has its own. A new part's check goes into the one that really runs. A risky or hard-to-repeat change gets as many as it needs. What takes minutes runs in the background, with `timeout` 7200000 (without it the machine stops it after 30 minutes). Go on with something else; when nothing is left, end the turn: its end wakes you, then read the end of its log. Never wait in a `sleep` loop. While a recorded check or a release runs, change no file of that project: the result would prove neither version. Look at pictures, write the next brief, or go on in a side copy (`git worktree add <scratchpad>/next -b next`) and bring it in afterwards. A gate that takes minutes for every change is split into parts, each with the `files` it looks at, as the release says: then only what the change touches runs. What a check writes belongs in a folder named in `paths.evidence` of `.brain/project.json`. Never skip or loosen a test to get green.

**What he will look at.** Load `brain-create` before the first CSS or drawing; for one chat's work it is complete without this page. A script proves that it works; only looking proves that it is good. The script (Playwright is installed: `require('playwright')`, `chromium.launch()`) loads the page at 390 px wide, checks that it is not blank and has no sideways scroll, and drives the main interaction and sees the state change: one script for every visual feature, once at the end and once after a fix, kept by naming it in the suite.

**Fresh eyes.** His projects were green when he found the faults: tests share the blind spots of whoever wrote the code. So large work, and anything whose wrong answer would cost him something, goes once, finished, to the `reviewer` agent: the requirements, the page of `<brain>/method/dod/` that fits, the files or pictures, not your reasoning. That holds for screens too: the reviewer finds what does not work, and the strangers of `brain-create` judge how it looks. Until it answers, change nothing in the files it reads; go on elsewhere or in a side copy. Repair what it proves and look again at what changed; a finding you leave stands in your last message with the reason. A small change whose check covers the requirement needs no review.

**Finish.** First `PROGRESS.md` and `BRAIN checkpoint --done "<what is finished>" --item none --next "<what is open, or: nothing open>" --push`: the status page he opens on `main` is the one that goes out with the release. Then deployable work ends merged in `main` with `BRAIN release --run-gates --push`. It takes in what others put on `main`, runs only the gates this code has not passed, pushes without forcing and reads `main` back: do not fetch or merge yourself first, do not run a suite again that is recorded, and do not clone or test `main` again afterwards. When it says it needs longer than ten minutes, start it in the background with that `timeout`; when it says one is already running, wait for that one. If the project has no web address yet and needs one, put the clicks of `<brain>/method/clicksteps/hosting-account.md` into `NEEDS_YOU.md` and say so in the last message. Then `BRAIN close --push` before the last message.

**"Go back".** `BRAIN release --back` puts the files back as `main` had them before this version, in one new commit; his words, his rules and the records stay. When no record says what that was, it changes nothing and prints the versions with their days: pass the one he means. Tell him its day and hour, look at it, then release as usual. When he names a day or a thing, wants only a part back, or data has changed since: read `<brain>/method/dod/revert.md` first. Never rewrite history.
