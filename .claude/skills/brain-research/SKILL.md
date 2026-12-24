---
name: brain-research
description: 'Research with sources; "Go deep:", "Investiga".'
hooks:
  PreToolUse:
    - matcher: Workflow|Agent|Task
      hooks:
        - type: command
          command: 'for b in "$CLAUDE_PROJECT_DIR" "$CLAUDE_PROJECT_DIR"/*; do [ -f "$b/bin/brain" ] && [ -f "$b/.claude/hooks/named_helpers.py" ] && exec python3 "$b/.claude/hooks/named_helpers.py"; done; exit 0'
          timeout: 10
---

# Research

The outcome is an answer the owner can act on, with a source for every factual claim, facts kept apart from estimates, and a memo file a later session can reuse instead of researching again.

## 1. Check what is already known

`BRAIN recall "<question>" --family <family>` searches memory; it returns at most three items and may return none. Search the project's `research/` folder too. If the answer is there and still current, use it and cite it.

## 2. Scope the question

Write the question as one sentence, what a useful answer looks like (a recommendation, a number, a yes or no with conditions), and how current it must be. Choose a time limit before searching (for "Go deep" about 30 minutes, 60 at most): research expands to fill the time it is given. At the limit write the memo with what is known and list the open questions. For a size-0 question answer directly; use the full method only for "Go deep" or when the answer will drive a build.

## 3. Search

Split a broad question into independent ones. A question that needs many pages goes to a researcher agent, all of them at once; the brief carries the question, why he asks, today's date, the memo path and the return format. The rest you search yourself, independent searches together. Official sources first; library, service and price facts from a current source; for law the article or ruling behind each claim. A claim the answer hangs on needs a second source that does not copy the first, or it is marked as resting on one.

## 4. Synthesise

Write `research/<topic>.md`: the answer in the first five lines with a confidence level, the supporting findings with sources, contrary evidence, unknowns, and what was searched. Then try to prove your answer wrong for five minutes: search for the strongest case against it, and say what you found. Check the memo against `method/dod/research-memo.md`.

## 5. Keep it

A fact that other projects will need goes to the learning inbox with its source: `BRAIN learn note --trust external --source <url> --text "…" --class research`.

## Tell the owner

The answer and the two or three reasons, in plain words, then the memo path.
