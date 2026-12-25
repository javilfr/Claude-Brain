#!/bin/bash
# Everything at once, about a minute: the rules, the published copy of the list, and the app played on phone and computer
cd "$(dirname "$0")/.."; t=$(mktemp -d); bad=0
cmp data/jobs.json site/data/jobs.json && cmp data/places.json site/data/places.json || { echo "run node tools/build.mjs"; exit 1; }
play() { node tests/play.cjs $1 > $t/$1 2>&1 && return; grep -q 'Target crashed' $t/$1 && { sleep 3; node tests/play.cjs $1 > $t/$1 2>&1; }; }  # a browser the machine had no memory for is played again, a fault is not
node --test tests/*.mjs > $t/rules 2>&1 & a=$!
play taps & b=$!
room() { while [ "$(awk '/MemAvailable/{print int($2/1e5)}' /proc/meminfo)" -lt 60 ] && [ -n "$(jobs -rp)" ]; do sleep 0.5; done; }  # little memory free: one browser after the other
room; play phone & c=$!
sleep 1; room; play computer & d=$!
sleep 1; room; play changes & e=$!
wait $a || { bad=1; tail -40 $t/rules; }; wait $b || { bad=1; cat $t/taps; }; wait $c || { bad=1; cat $t/phone; }; wait $d || { bad=1; cat $t/computer; }; wait $e || { bad=1; cat $t/changes; }
[ $bad = 0 ] && echo "rules, taps, 34 pages on the phone, 34 on the computer, changed jobs: no fault"; exit $bad
