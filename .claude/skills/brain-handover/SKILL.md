---
name: brain-handover
description: Save and hand over to a new chat.
---

# Hand over

The owner changes chats often, usually because context is running out, and the most repeated complaint in his history is losing the thread when that happens. Offer a handover yourself when the session is long and quality may start to drop, rather than waiting to be asked.

## Goal

Nothing still running; the state checkpointed; the session closed; both repositories committed and pushed on their working branches; `BRAIN handover` reporting ready.

If the current item is close to finished, finish it; otherwise stop starting new work and leave it resumable. Wait for or stop every helper and background command, because nothing may still be writing when the chat ends. Commit the work itself on the project's working branch; unfinished work is pushed as a branch, never kept only in a temporary folder.

Order matters here:

1. `BRAIN checkpoint --item <current id> --note "<what is half finished and where it lives>" --push`.
2. `BRAIN close --push`: it commits and pushes the records it wrote, in the brain and the project (brain-learn says where they go next).
3. `BRAIN handover`. It writes `.brain/HANDOVER.md` and `STATUS.md`, commits and pushes the project's bookkeeping files itself, then checks both repositories and prints the line to paste. Fix what it reports and run it again; a repeat run passes once both are clean.

Ledger lines it counts as open go in the note, never into a claim of done.

## Tell the owner

Three lines at most: what is done, what the next chat will do first, and the line to paste, in a box he can copy. If anything could not be pushed, say so first.
