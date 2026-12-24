# Efficiency

What his projects spent money and time on, as measured. For a chat he asks about cost, and for whoever changes a rule about it.

## Where the money goes

Measured at list prices on 54 long sessions: writing the cache is 38% of the cost, re-reading the context 37%, output with thinking 24%. Every request carries the whole context again, so a small context and fewer turns come first, output second. `BRAIN ledger` prints both for this chat: its context now, and the share that is re-reading and writing. (A short session looks different: there output can be more than half.) The unit that matters is cost per finished task: a cheap attempt that fails pays twice.

A main chat's cache lasts one hour. Waking a chat of 150,000 to 200,000 tokens after that writes all of it again: $0.90 to $1.70 on Opus when measured, usually to read one message.

## Time

Commands, helper checks and the wait for a deployment get a limit learned from their earlier runs (`engine/timebox.py`, D-16), which ends what hangs. The gates of a release do not: each has its own `timeout`, else an hour, because a healthy gate that had grown from 3 to 11 minutes was once stopped by a learned limit. What he will look at has no limit of time, money or length (D-100).

## Checks that fail on time

A release was once blocked by a 2,652 ms load time against a 2,600 ms budget, measured while other agents shared the processor. So a check that fails on time or on a busy machine runs once more alone. If it passes, the machine was the cause. If it fails again, run it once without the change: when it passes there, the change broke it; when it fails there too, the fault is older.

## Fast mode

It costs double and, on a subscription, is billed from usage credits. It stays off unless the owner asks.
