#!/bin/bash
# one line for every step of the two builds: studies, whole, finished picture, end
R=TRIALS/looks; seen=""
for i in $(seq 1 1400); do
  for f in $(find $R/exam-32-*/ -maxdepth 7 \( -name studies.jpg -o -name whole.png -o -name phone.png -o -name desk.png \) -not -path "*/user/*" 2>/dev/null); do
    case "$seen" in *"|$f|"*) ;; *) seen="$seen|$f|"; echo "$(date -u +%H:%M:%S) $f";; esac
  done
  n=$(grep -c "success\|error\|cut\|late" WORK/looks/run-exam-32.log 2>/dev/null)
  [ "$n" -ge 2 ] && { tail -n 3 WORK/looks/run-exam-32.log | cut -c1-300; exit 0; }
  sleep 5
done
