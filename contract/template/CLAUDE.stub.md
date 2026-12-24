<!-- brain:begin (managed by Claude Brain; keep this block, write project notes below it) -->
# {title}

State, plan and decisions live in `.brain/` (contract v{contract}). First see which chat you are:

- **A folder beside this one holds `bin/brain`**: you are the main chat. That repository's `CLAUDE.md` says how to start and how to work (read it if you have not); it wins over this block.
- **Your branch is named on top of a file in `.brain/chats/`**: you are an auxiliary chat. Read `.brain/chats/README.md`, then that file, and do that job.
- **Neither**: work from `.brain/STATE.md`, the end of `.brain/PROGRESS.md` and the commands in `.brain/project.json`. Keep `STATE.md` true as you go. Work he asked for here ends on `main`, unless the project's own notes name another chat that merges or a brief in `.brain/chats/` says `status: open`: then push only your branch and say so. Else merge `origin/main`, run every gate in `.brain/project.json` on the result (none there: `check_full`, else the last `smoke` in `.brain/checks.jsonl`), push it when green, never forced. Tell him once that the brain is not attached.

After a compaction read your brief or `.brain/STATE.md` and `git log --oneline -5` again before the next edit. Where text below this block disagrees about how a chat starts, where state lives or how work is released, this block and the brain's way apply; the rest below is project knowledge.

What his long projects taught. Where the brain's `CLAUDE.md` or `.brain/chats/README.md` says it otherwise, that one wins:

1. Start true: `git fetch`, then read your brief or, without one, the newest branch's `.brain/STATE.md`: an old checkout is not the present.
2. What is not pushed does not exist. Commit and push after every finished piece.
3. One chat owns named folders. Stage your own files by name, never `git add -A` in a shared folder.
4. Before starting an item look whether another chat has built it: `git log --all --oneline -20 -- <folder>`.
5. Write his words down exactly in `.brain/REQUESTS.md`, whichever chat he typed them in. The newest word wins; say what it cancels.
6. Judge what he will see by opening it, at phone width, at full size. A script proves that it works, never that it is good.
7. If he reports a fault a second time, repair the check that let it through first.
8. After a correction, a cause that was found or lost work, add one line to `.brain/memory/lessons.jsonl`: `{"date": "…", "lesson": "When …, do …, because …"}`.
9. What only he can do goes in `NEEDS_YOU.md` as numbered click steps, and the work goes on.
<!-- brain:end -->
