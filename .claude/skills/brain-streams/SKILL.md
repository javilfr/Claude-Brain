---
name: brain-streams
description: Run several chats on one project without collisions: integration branch, owned folders, the board, patches, restarts. Use for "parallel chats", "open another chat", "streams", "lead", "builders", "merge the streams", or in Spanish "chats en paralelo", "abre otro chat".
---

# Parallel chats

Use this when more than one chat works on the same project, as lead or as one stream. The reasons are in `method/streams.md`; read it once before the first stream opens.

## Goal

Every chat knows its branch and its folders, nothing is tracked by hand that git can answer, and no accepted work waits unmerged.

## As the lead

1. Once: `BRAIN stream init --integration <branch>`. Choose the name carefully; it is not renamed. Commit the `.gitattributes` lines it writes: they stop merges between chats from conflicting in the record files.
2. Per stream: `BRAIN stream add <ID> --title "<goal>" --branch <branch> --owns <path>` (repeat `--owns`). It refuses overlapping paths and a number of streams over the cap; the cap changes only on the owner's word (`BRAIN stream cap <n>`). Fill in the Items section of the brief it writes, commit and push, then give the owner the line to paste: the stream id, the brief's path, and that the chat needs both repositories attached.
3. Each time you return: `BRAIN stream board --fetch` and do what its "next" line says. Merge accepted work oldest first; apply or refuse patches with `BRAIN stream patch` (the board lists the ones waiting on stream branches too); answer requests in the stream's brief.
4. Gate on a clean copy, `BRAIN gate --worktree`, so merging continues meanwhile; release the commit that passed with `BRAIN release --commit <id>`.
5. `BRAIN stream close <ID>` when its work is merged.

## As a stream

Read your brief. Work only on your branch and inside your paths; `BRAIN stream owner <path>` settles doubt, and a change outside them goes to the lead as a patch file in `.brain/streams/patches/`, committed on your branch. After setting a wake-up, record it: `BRAIN stream set <ID> --wake "<when>"`. Merge the integration branch before each item. Commit a finished item as `<ID> accepted: <item>` only after its check passed on a clean copy (`BRAIN gate --worktree --commit <id>`); anything else is `WIP (not accepted)`. Stage by naming paths. Add one Progress line after each item and push.

## Limits

Say what another chat will cost before opening it (`stream add` prints the measure). Helpers end with their chat, so their work is committed on a branch first. Past the handover mark, hand over (brain-handover) instead of taking a new item.
