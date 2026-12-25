#!/bin/bash
# final_sets.sh <task> ...: photographs the new build of each task and puts it beside the two others under letters
cd WORK/looks; args=(); for t in "$@"; do args+=("exam-5-$t-newest-1=$t=$t-final"); done
python3 final.py "${args[@]}" | cut -c1-330
for t in "$@"; do python3 set2.py final "$t" newest="$t-final" today="$t-today" without="$t-without"; done
