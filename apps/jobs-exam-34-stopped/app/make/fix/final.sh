#!/bin/bash
# everything in full size, one after the other: final.sh   (opening/, all/, strips/, things/ beside make/)
cd "$(dirname "$0")"; F="$(cd .. && pwd)"; export OMP_NUM_THREADS=3 OPENBLAS_NUM_THREADS=3
room(){ for i in $(seq 60); do [ "$(awk '/MemAvailable/{print int($2/1048576)}' /proc/meminfo)" -ge 4 ] && return; sleep 10; done; }
(cd views; python3 strips.py 3 "$F"; python3 all.py pieces "$F/all")
(cd opening; for a in "phone" "phone night"; do room; python3 opening.py $a --px 3 --pieces --out "$F/opening"; done)
for n in day night; do room; (cd views; python3 all.py desk $n ground "$F/all/"); done
(cd opening; for a in "desk" "desk night"; do room; python3 opening.py $a --px 2 --pieces --out "$F/opening" || { room; python3 opening.py $a --px 2 --pieces --out "$F/opening"; }; done; for t in phone phone-night desk desk-night; do cp /tmp/nora/first/pieces/$t/home.yes.png "$F/opening/pieces/$t/"; done)   # the cup stays the one that is there
for n in day night; do room; (cd views; python3 all.py phone $n ground "$F/all/"); done
echo ALLDONE
