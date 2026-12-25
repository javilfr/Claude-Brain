#!/bin/bash
# wait_for.sh <seconds at most> <file…>: ends as soon as one of the files is newer than the moment it was started
t0=$(date +%s); n=$1; shift
while [ $(( $(date +%s) - t0 )) -lt "$n" ]; do
  for f in "$@"; do [ -e "$f" ] && [ "$(stat -c %Y "$f")" -ge "$t0" ] && { echo "NEW $f"; exit 0; }; done
  sleep 3
done; echo "nothing in $n s"
