"""Claude Brain engine. Python standard library only."""

# Every module that contributes commands to `bin/brain`. One list, used by the
# command line, the self-test and the lint.
MODULES = ["detect", "contract", "state", "req", "gate", "budget", "items", "recall", "route",
           "schedule", "repomap", "ledger", "learn", "guard", "mlearn", "radar", "evals", "hr", "timebox", "jobs", "hooks", "lint", "doctor", "orient", "branches",
           "chats", "lessons", "rules", "week", "size"]
# The rest that commands use. All of it is loaded at the start: a command may run
# for an hour, and `fresh` may put a newer version on the disk meanwhile.
PARTS = ["land", "hookstate", "outcomes"]
