#!/bin/bash
# run.sh px night pattern ids... : two at a time
cd /tmp/nora/towns/make; px=$1; n=$2; o=$3; shift 3; a=("$@"); [ "$1" = all ] && a=($(python3 -c "import places;print(*places.AT)")); h=$(( (${#a[@]}+1)/2 ))
python3 many.py $px $n "$o" ${a[@]:0:$h} > ../tries/a.log 2>&1 & [ ${#a[@]} -gt $h ] && python3 many.py $px $n "$o" ${a[@]:$h} > ../tries/b.log 2>&1; wait; grep -h FAILED ../tries/a.log ../tries/b.log | cut -c1-330
