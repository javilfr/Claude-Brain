---
name: brain-audit
description: 'Find and fix everything; "audit", "until perfect", "improve it all".'
hooks:
  PreToolUse:
    - matcher: Workflow|Agent|Task
      hooks:
        - type: command
          command: 'for b in "$CLAUDE_PROJECT_DIR" "$CLAUDE_PROJECT_DIR"/*; do [ -f "$b/bin/brain" ] && [ -f "$b/.claude/hooks/named_helpers.py" ] && exec python3 "$b/.claude/hooks/named_helpers.py"; done; exit 0'
          timeout: 10
---

# Audit: find everything, repair it, prove it

He asks for this when he saw something wrong although every check was green. One visible fault stands for a class of them, and tests written by the author of the code share the author's mistakes. An audit adds what normal work lacks: a list of everything, a second way to know what is right, and eyes that did not build it.

## 1. The standard and the list

- What counts as right: his words (`.brain/REQUESTS.md`, `features.json`, `DECISIONS.md`, by search), the sources the facts come from, `method/dod/` in the brain. Where nothing is written, write one page first.
- Let a script list every screen and state, control, rule, calculation, text, data file, picture and job, with counts, in `.brain/audits/<date>/`. The report says how many of how many were looked at. If he names a number ("in 500"), cut the list into that many points.

## 2. Look, in different ways

- **As he does**: open every screen at phone width, light and dark, at full size, and press every control. Then the long text, the empty list, the slow network, the way back.
- **As somebody with a wish**: `node <brain>/kits/look/use.js <folder or address>` tries on one page of each kind what every hand expects (Back, a swipe to the neighbour, the arrow keys, the way home, a map that lets the finger go) and says where it fails. Then one fresh `guest` for each app, two at a time: it lives through eight wishes of his with a real finger and names what stood in the way. In an archive of twelve apps, each of which had passed its own tests, the same ten nuisances stood in nearly all of them.
- **Compute it again**: whatever has a right answer, by another way than the code under test (the formula from its source, a small second program, cases with known answers), over many inputs.
- **Fresh eyes**: agents of the type `reader` for texts, data and records, `reviewer` for code that has to be run, eight at once at most (in a workflow the same, as `agentType`; one without a type costs six times as much and finds the same), or auxiliary chats when the thing is large (`brain-chats`), each with a slice of the list and one kind of fault to look for: wrong results, what he sees, words, data against its source, speed, keys and privacy, dead ends. Start those that run programs when no release is running here: their tests and browsers slow it. They get the standard and the list, never your opinion or earlier findings, and report everything with place, proof and how bad it is.

## 3. Reproduce, then repair the class

- Make each finding happen before you touch anything. What does not happen is thrown out, and counted as thrown out.
- For each real one ask what else is like it. Write the check that counts the whole class and fails now, then repair to zero; the check stays as a gate.
- What nothing needs goes: code that no page loads and nothing calls, a second copy of the same function, pictures nobody shows, a setting nobody sets. A script lists them, not the memory: `node <brain>/kits/look/leftovers.js <folder>`. `--fix` takes the word export from what only its own file uses. What only a test calls goes with that test; what has to stay gets its reason in `leftovers.allow.json`; then the count is part of the check, closed until it is empty. Each kind is one commit, proven by the check and by pictures that are the same before and after.
- Worst first: wrong results and lost data, then the first thing he sees, then the rest. One commit per class. What worked must still work.

## The code counts as much as the look

He asks for "the whole code", or for something without bugs: the list of section 1 is then every file, and two fresh readers go over all of them, one for wrong results and dead ends, one for what is not needed, before the last look and not on code that is about to be thrown away. They hold it to this: a fact, a rule, a measure stands in one place; a function does one thing and its name says it; nothing lies to the compiler and no error is swallowed; what has a right answer is computed a second way in a test; listeners, timers and pictures are let go when a view closes. Then the app itself, where nobody looks: text at 200 %, the keyboard alone, reduced motion, no signal, the second visit, a wrong address. The report counts lines and files before and after.

## 4. Again

Look once more with new eyes and in another way, also at what the repairs changed, until a round finds nothing he would mind. That takes two or three rounds; say it when it took more. "Until perfect": tell him once that `/goal` and the finish line, typed by him, makes the app send you back until it is reached.

## 5. Report

`.brain/audits/<date>.md`, begun with the list and brought up to date after every round, because a compaction loses what stands only in the chat and a limit can stop it in the middle: looked at (of how many), found, thrown out, repaired, left and why, the checks added, and what comes next. To him: the numbers, the three faults that mattered most in plain words, what was not looked at, and what only his eye can judge. `BRAIN lesson` for the cause that let most of them through.
