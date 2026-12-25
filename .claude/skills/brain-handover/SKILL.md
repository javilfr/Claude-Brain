---
name: brain-handover
description: Save and hand over to a new chat, or make this one smaller; "give me the prompt", "compact", "use less", "stop after this".
---

# Hand over

His long projects keep one main chat for days, and it loses nothing in a compaction as long as the state is in files. So do not hand over because the conversation is long: save, let it compact, `BRAIN resume`, go on. Hand over when he asks, when he wants another model, or when this chat is stuck or slow.

- He asks for "the prompt": commit, `BRAIN checkpoint --push && BRAIN handover` (seconds), then the line, with "you can paste it now". The rest of the list below follows after that message.
- He asks you to compact or to use less: save, then tell him in the same reply to type `/compact`, because a chat cannot do that itself. His limit is 160,000 tokens, 40% of 400,000: `/autocompact 190k`, typed once by him, compacts at 156,400, here and in new chats (those you open get it from `BRAIN chats open`). An empty chat already holds 77,000, so the summary decides: at most 1,200 words, everything else in files. Plan parts of about 50,000 tokens and commit at the end of each; past 120,000 finish what is open and begin nothing large. Then read less: search long files, look at one overview picture first, `tail` long output.

## Before the last message

Finish the current item if it is close; otherwise leave it resumable. Nothing may still be writing when the chat ends: wait for or stop each agent and background command. Auxiliary chats go on: they report to the project's branches, and the next main chat finds them there.

1. Commit the work on the project's branch; unfinished work too, never only in a temporary folder.
2. `BRAIN checkpoint --item <current item> --next "<first step>" --note "<what is half finished and where it lives>" --push`. What he asked for and nobody has begun goes into the note.
3. `BRAIN close --push`: this session's records on the brain's `main`, the project's bookkeeping on its branch.
4. `BRAIN handover`: checks both repositories, names what is open (auxiliary chats, branches without an explanation, things that wait for him), gives up this chat's right to merge, and prints the line to paste. Repair what it reports and run it again.

From then on this chat does not merge or release. If he writes here again, answer him, and say in one sentence that the other chat now leads.

## Taking over

`BRAIN boot --restore "<his line>"`, then `BRAIN chats`: who is done, who asks, who waits for a tap. If boot says another main chat was active within the hour: the chat he writes in now leads. Say so in one sentence, look once at the other's branch for work that is not here, and go on. Only when that branch gets a new commit after your boot are two chats at work: send the other one message (`send_message`: this chat now leads; push, then merge and release nothing more), and tell him.

## Tell him

Three lines at most: what is done, what the next chat does first, and the line to paste, in a box he can copy. If anything could not be pushed, that comes first.
