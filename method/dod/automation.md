# Definition of done: Automation

Read before delivering a scheduled job, script or routine.

- [ ] Was a dry run read, and did a real run on a safe target succeed?
- [ ] Is it safe to run twice: does a second run change nothing?
- [ ] Was the failure path tested (bad input, timeout, missing credential), giving a clear error and no partial damage?
- [ ] Are steps chained so a failed step stops the rest?
- [ ] Are the schedule, time zone and next run times stated?
- [ ] Does each run, good or bad, write its result where the owner can see it without a terminal, and does the third bad one in a row say so once, where he looks (`NEEDS_YOU.md` or a notification)? One of his daily jobs ran twenty times with a result nobody could trust before anybody saw it. "It ran" is not "it worked": check what came out, not the exit code alone.
- [ ] Does every item it adds to `NEEDS_YOU.md` say how to see that it is solved, so that the next run can close it?
- [ ] Are the off switch and the undo steps written down, with no secrets in files?
- [ ] For steps on the owner's own machine: is each step one copy-and-paste box?
