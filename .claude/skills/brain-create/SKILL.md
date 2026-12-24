---
name: brain-create
description: Anything he will look at or call by name - screens, sites, apps, icons, game art, palettes, names. Load before the first CSS or drawing.
effort: medium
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
---

# Made by people

He rejects what looks generated. He wants far more detail in every part, calm as a whole, made by people who love the subject, for about the money and the time the same work takes without the brain: twice of either he called not acceptable. `LOOK` is `<brain>/kits/look`; `LOOK/README.md` says how such a thing is made, to the one who makes it.

**A small thing,** one or two screens with one use and no collection in it (a word game, a timer, a list for one evening), you make here yourself, for about what it costs without the brain:
- The first call reads all it needs: `sed -n '/^## One screen/,$p' LOOK/README.md; head -16 LOOK/see.js; node LOOK/lot.js "<what it is>"`, and the folder. Settle the idea, the ground, the few measures.
- The second writes all of it, at most 25,000 characters with its tests, and photographs phone, dark and computer (`see.js`). Look. The third repairs what `see.js` names and your own six points, worst first, and photographs again. Look once more, then "Finish".
- No `maker`, no stranger, no third round: about five minutes in all. Your last message says that "make it finer" gets it the long way.

**Anything larger you do not build here: the agent `maker` does,** alone, from the first look to the last repair. In a context of its own the work costs a fifth less, this chat stays small, and you are free to answer him. No other skill, no feature list, no drafts, nobody beside it.

1. **Start** in one call: `BRAIN boot "<request>"`, and what it asks for: `BRAIN init <folder> --title "<title>"` for a new repository, `BRAIN adopt <folder>` for code without `.brain/`.
2. **One call of `maker`,** in the background: his request word for word, and word for word what else he has said about this thing or its looks; the folder; the paths of `BRAIN` and `LOOK`; what exists and must stay. Not your idea and no plan of yours: it finds a better one. When this chat does not know the type `maker` yet, because it was open before the brain moved on: a `general-purpose` agent at effort medium, whose brief begins with "Read `<brain>/.claude/agents/maker.md`: you are that maker." What he writes meanwhile goes to it with `SendMessage`, in his words.
3. **Once it ends early,** with the line `STRANGER <file>`, because a helper has no helpers. At once, in one message, two `eye`s, not in the background: "Read <file> and do what it says; your answer goes into `list-1.md` beside it", the other's into `list-2.md`. Then `SendMessage` to the maker: "Both lists are there." Look at nothing yourself on the way: after five minutes all the maker has read is paid for again.
4. **Its report** names pictures: open the two of the opening, and send him the one of the phone. What contradicts his words, and only that, goes back to it once. Its tests have just run and run again in "Finish": run none yourself and read no code.

**A change to what stands,** an icon, a palette, names: those you do yourself, by `LOOK/README.md`; to a screen that stands, by points 4 to 7 of its "One screen".

**His choice** decides icons, names, palettes, and a look where he asked to choose or the second try failed: ten numbered pictures in a folder, `node LOOK/choose.js <folder> --title "..." --question "..."`, look at the page it names, publish it as an artifact: he swipes and copies one line, "3, with the colours of 7". Names: five in the chat, numbered, the plainest first, one line each, never Latin or invented. Work on meanwhile; then draw the chosen one properly, wherever it is used.

**Finish** in one call: `BRAIN check smoke -- '<tests and that script>' && git add -A && git commit -m "…" && BRAIN checkpoint --done "<what stands>" --item none --next "<what is open>" && BRAIN release --run-gates --push && BRAIN close --push`. Before it, one line in `.brain/DECISIONS.md` for each choice with its reason, the idea and the lots among them. In your last message name every example in it: his yes takes the mark away.
