#!/bin/bash
# ends.sh <run> …: one line for each build that ends, for the building chat and for a disk that runs full
S=WORK; over="|"
for i in $(seq 1 1400); do
  for r in "$@"; do while read -r l; do case "$over" in *"|$l|"*) ;; *) over="$over$l|"; echo "$(date -u +%H:%M:%S) END $r ${l:0:260}";; esac; done < <(grep "success\|error\|cut\|late" $S/looks/run-$r.log 2>/dev/null | grep -v "^closed"); done
  alive=0; for r in "$@"; do ps aux | grep "run5.py run $r " | grep -qv grep && alive=1; done
  [ $alive = 0 ] && { echo "all over"; exit 0; }
  df --output=avail / | tail -1 | awk -v t="$(date -u +%H:%M:%S)" '$1<700000{print t, "DISK LOW", $1}'
  sleep 5
done
