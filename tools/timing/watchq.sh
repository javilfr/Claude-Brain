#!/bin/bash
# watch.sh <since HH:MM:SS UTC> <run> ...   one line for every step of these runs: studies, whole, finished picture, end of a build. Ends when all are over.
S=WORK; R=TRIALS/looks; since=$(date -u -d "today $1" +%s); shift; seen=""; over=""
for i in $(seq 1 1400); do
  for r in "$@"; do
    for f in $(find $R/$r-*/ -maxdepth 7 \( -name studies.jpg -o -name whole.png -o -name phone.png -o -name desk.png -o -name points.md \) -not -path "*/user/*" -not -path "*/ground/*" -not -path "*/pieces/*" -not -path "*/try/*" -not -path "*/signals/*" -not -path "*/ten/*" -not -path "*/views/*" -newermt "@$since" 2>/dev/null); do
      case "$seen" in *"|$f|"*) ;; *) seen="$seen|$f|"; echo "$(date -u +%H:%M:%S) ${f#$R/}";; esac
    done
    while read -r l; do case "$over" in *"|$l|"*) ;; *) over="$over|$l|"; echo "$(date -u +%H:%M:%S) END $r ${l:0:260}";; esac; done < <(grep "success\|error\|cut\|late" $S/looks/run-$r.log 2>/dev/null)
  done
  alive=0; for r in "$@"; do ps aux | grep "run5.py run $r " | grep -qv grep && alive=1; done
  [ $alive = 0 ] && { echo "all over"; exit 0; }
  df --output=avail / | tail -1 | awk -v t="$(date -u +%H:%M:%S)" '$1<700000{print t, "DISK LOW", $1}'
  sleep 5
done
