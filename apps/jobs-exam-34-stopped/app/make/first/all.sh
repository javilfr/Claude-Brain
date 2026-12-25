#!/bin/bash
# writes every file of the opening in full size, two pictures at a time: all.sh [folder to write into]. About 6 minutes on 4 free cores; the computer's pictures one after the other, each needs 3 GB.
cd "$(dirname "$0")"; OUT="${1:-$(cd .. && pwd)}"; export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2
rm -rf "$OUT/pieces" "$OUT/ground"; mkdir -p "$OUT/pieces"
python3 opening.py phone --note --out "$OUT"; python3 opening.py desk --note --out "$OUT"
python3 -u opening.py phone night --px 3 --pieces --out "$OUT" & python3 -u opening.py phone --px 3 --pieces --out "$OUT" & wait
room(){ for i in $(seq 60); do [ "$(awk '/MemAvailable/{print int($2/1048576)}' /proc/meminfo)" -ge 5 ] && return; sleep 10; done; }   # the desk needs room: wait for it, and try once more
for n in "night" ""; do room; python3 -u opening.py desk $n --px 2 --pieces --out "$OUT" || { room; python3 -u opening.py desk $n --px 2 --pieces --out "$OUT"; }; done
