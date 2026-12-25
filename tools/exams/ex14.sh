#!/bin/bash
# ex14.sh <exam> <task> <arm> [flicks json]: photographs a finished build the way the second exam was photographed
cd WORK/looks; X=$1; t=$2; a=$3; d=$(ls -d TRIALS/looks/$X-$t-$a-1-*/main | tail -1); o=shots2/$X-$t-$a; o=${o/exam-/ex}
case $t in
 cards) opt='{"slow":true}';;
 jobs) opt='{"slow":true,"at":"2026-12-23T12:30:00Z","zone":"Europe/Berlin"}';;
 photos) opt='{"slow":true}';;
 stones) opt="{\"slow\":true,\"k\":1,\"moments\":[500,1300,2600],\"zone\":\"Europe/Berlin\",\"at\":\"2026-10-17T13:40:00Z\",\"night\":\"2026-10-17T20:30:00Z\",\"best\":0,\"once\":true,\"wait\":15000,\"list\":[\"Best throws\",\"Best\",\"throws\",\"skips\"],\"flicks\":$4}";;
 *) opt='{"slow":true}';;
esac
rm -rf "WORK/looks/$o"; mkdir -p peek14; timeout 700 node photo3.js "$d" "$o" $t "$opt" > "peek14/$X-$t-$a.out" 2>&1; echo "$t $a $(cut -c1-900 "peek14/$X-$t-$a.out")"; ls $o | tr '\n' ' '
