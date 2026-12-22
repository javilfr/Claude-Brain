---
name: brain-handover
description: Save and hand over to a new chat; "stop after this".
---

# Hand over

His long projects keep one main chat for days, and a compaction is cheaper than a new chat as long as the state is in files. So do not hand over because the conversation is long: save, let it compact, `BRAIN resume`, go on. Hand over when he asks, when he wants another model, or when this chat is stuck or slow. When he asks for "the prompt", he gets the line at once; the saving follows.

## Before the last message

Finish the current item if it is close; otherwise leave it resumable. Nothing may still be writing when the chat ends: wait for or stop each agent and background command. Auxiliary chats go on: they report to the project's branches, and the next main chat finds them there.

1. Commit the work on the project's branch; unfinished work too, never only in a temporary folder.
2. `BRAIN checkpoint --item <current item> --next "<first step>" --note "<what is half finished and where it lives>" --push`. What he asked for and nobody has begun goes into the note.
3. `BRAIN close --push`: this session's records on the brain's `main`, the project's bookkeeping on its branch.
4. `BRAIN handover`: checks both repositories, names what is open (auxiliary chats, branches without an explanation, things that wait for him), gives up this chat's right to merge, and prints the line to paste. Repair what it reports and run it again.

From then on this chat does not merge or release. If he writes here again, answer him, and say in one sentence that the other chat now leads.

## Taking over

`BRAIN boot --restore "<his line>"`, then `BRAIN chats`: who is done, who asks, who waits for a tap. If boot says another main chat was active within the hour, ask it nothing and merge nothing until he has said which one leads; everything else can go on.

## Tell him

Three lines at most: what is done, what the next chat does first, and the line to paste, in a box he can copy. If anything could not be pushed, that comes first.
