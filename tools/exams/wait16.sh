#!/bin/bash
# wait16.sh <pattern> <minutes>: ends when every build of the pattern has a result, or after so many minutes
end=$(( $(date +%s) + 60*$2 ))
while [ $(date +%s) -lt $end ]; do
  all=1; for d in TRIALS/looks/$1; do grep -q '"type":"result"' $d/chat.stream.jsonl 2>/dev/null || all=0; done
  [ $all = 1 ] && break; sleep 20
done
python3 WORK/looks/now2.py "$1"
