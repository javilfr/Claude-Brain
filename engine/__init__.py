"""Claude Brain engine. Python standard library only."""

# Every module that contributes commands to `bin/brain`. One list, used by the
# command line, the self-test and the lint.
MODULES = ["detect", "contract", "state", "req", "gate", "budget", "items", "recall",
           "schedule", "ledger", "learn", "guard", "radar", "evals", "hr", "jobs", "hooks", "lint", "doctor", "orient", "branches", "chats",
           "lessons", "rules", "week", "size", "limit"]
# The rest that commands use. All of it is loaded at the start: a command may run
# for an hour, and `fresh` may put a newer version on the disk meanwhile.
PARTS = ["land", "hookstate", "outcomes", "route", "mlearn", "timebox"]
