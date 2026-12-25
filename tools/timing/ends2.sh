#!/bin/bash
# ends2.sh <run> …: one line for each continued build that ends (looks/resume-<run>.log), and for a disk that runs full
S=WORK; over="|"; low=0
while :; do
  open=0
  for r in "$@"; do l=$(grep "'minutes'" $S/looks/resume-$r.log 2>/dev/null | tail -1); t=$(grep -c Traceback $S/looks/resume-$r.log 2>/dev/null)
    if [ -n "$l" ]; then case "$over" in *"|$r|"*) ;; *) over="$over$r|"; echo "$(date -u +%H:%M:%S) END $r ${l:0:330}";; esac
    elif [ "${t:-0}" -gt 0 ]; then case "$over" in *"|$r|"*) ;; *) over="$over$r|"; echo "$(date -u +%H:%M:%S) BROKEN $r $(tail -n 1 $S/looks/resume-$r.log)";; esac
    elif ! ps aux | grep "resume5.py" | grep -v grep | grep -q "$r\b"; then case "$over" in *"|$r|"*) ;; *) over="$over$r|"; echo "$(date -u +%H:%M:%S) GONE $r";; esac
    else open=1; fi; done
  [ $open = 0 ] && { echo "all over"; exit 0; }
  a=$(df --output=avail / | tail -1); if [ "$a" -lt 600000 ]; then [ $low = 0 ] && echo "$(date -u +%H:%M:%S) DISK LOW $a"; low=1; else low=0; fi
  sleep 5
done
