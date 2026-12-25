#!/bin/bash
# the new check over finished test apps, one after another
cd WORK/looks
for b in pens-newest=exam-5-pens-newest-1 lights-newest=exam-5-lights-newest-1 kitchen-newest=exam-5-kitchen-newest-1 plants-newest=exam-5-plants-newest-1 plants-today=exam-2-plants-today-1 shop-today=exam-1-shop-today-1 birds-today=exam-1-birds-today-1 shop-without=exam-1-shop-without-1 plants-without=exam-2-plants-without-1; do
  n=${b%%=*}; d=$(ls -d TRIALS/looks/${b#*=}*/main | head -1); f=$(find $d -name index.html -not -path '*/node_modules/*' | awk '{print length, $0}' | sort -n | head -1 | cut -d' ' -f2-); r=$(dirname $f)
  timeout 100 node ../wt-studio/kits/look/proof.js $r --alone --wide --out soft/$n > soft/$n.txt 2>&1; echo "$n $r exit $?"; grep -A4 "^picture softer" soft/$n.txt | cut -c1-600
done
echo done
