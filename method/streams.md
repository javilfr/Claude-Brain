# Parallel chats (streams)

Read this before a second chat starts on the same project. The rules come from the first large project, which ran up to 15 chats on 100 branches for two weeks; the numbers and incidents are in `docs/review/2026-12-03-catnip-audit.md`.

## When

A stream is a chat with its own branch and its own folders. Open one only when the work divides by folders and each part has a check. Each chat re-reads its own context on every turn, so chats multiply cost: `brain stream add` prints what a chat has cost so far. The default cap is 4 open streams (`brain stream cap <n>` records the owner's word for more). Before widening, say what the extra chats will cost and when the usage window ends; usage ran out three times in that project and every chat stopped mid-item.

## The few things kept by hand

Tables kept by hand (a stream table, a branch register, a board, a list of open requests) were each wrong within two days. So one small file is written, only by `brain stream`, and everything else is read from git when asked.

- **One integration branch, named once.** `brain stream init --integration <branch>`. Every chat merges from it and the lead merges into it. It is not renamed: each rename cost a round of messages and left one chat fetching a dead name for days. The release branch receives releases only.
- **Each stream owns paths.** `brain stream add <ID> --title … --branch … --owns <path>` writes the brief `.brain/streams/<ID>.md`. `brain stream owner <path>` answers who may change a file. A change outside your paths goes to the lead as a patch file in `.brain/streams/patches/`; the lead runs `brain stream patch <file> --apply` or `--refuse "<why>"`, and tells the owning stream to merge before its next edit.
- **Accepted commits.** A finished item is committed as `<ID> accepted: <item>` only after its check passed on a clean copy of that commit (`brain gate --worktree --commit <id>`), because checks that pass in a checkout with other people's unfinished files pass by accident. Everything else is `WIP (not accepted)`. In a shared checkout, stage by naming your paths; a sweep (`git add -A`, `git commit -a`) put three helpers' unfinished work into a lead commit.
- **Progress.** One line in the brief's Progress section after each item, then push. A chat that dies restarts from that line. Requests to the lead go under "For the lead" in the same file.

## The lead

`brain stream board` (add `--fetch`) shows, from git: accepted work waiting to merge, changes outside owned paths, two streams changing one file, stale streams, unanswered requests, patches waiting, and one "next" line. Work the "next" line. Merge accepted work oldest first. Run the full gate on a clean copy (`brain gate --worktree`) so merging continues while it runs, and never edit during a gate or loosen it to pass. Release the commit that passed: `brain release --commit <id>`. Close a stream with `brain stream close <ID>`; it refuses while accepted work is unmerged.

## Starting and restarting a chat

- A new chat needs both repositories attached, the brain and the project; say so in the line the owner pastes, with the stream id: "Stream B: read `.brain/streams/B.md`". A chat started without the brain works from the project stub, and its records reach the brain later through `brain learn harvest`.
- `brain boot` warns when the checkout is behind its remote or when a newer checkpoint lives on another branch. Act on the warning before reading the state.
- Helpers end when their chat ends. Their work is committed on a branch before the chat stops, or it is lost.
- When a usage limit stops everything, each chat restarts from its Progress line. A scheduled wake-up per chat, set for when the limit lifts, restarts them without the owner.
- One heavy process (a full build, a whole test suite) per machine at a time; two at once produced false reds.

## A chat on the owner's own machine

Some checks only mean something on the target hardware (see `method/quality.md`). A chat there cannot be messaged from the cloud, so it works through files in the repository: a task file the lead writes, a results file it writes back, both on the integration branch.
