#!/bin/bash
# everything in full size, two at a time; what is newer than the programs is left alone.  all.sh [pixels to a point, 2]
cd /tmp/nora/views/make; P=${1:-2}; S=/tmp/nora/views/cache/stamp; mkdir -p ../cache
[ -f $S ] || touch $S
( for f in phone desk phone-night desk-night; do for k in worth weeks where; do [ ../$k/filled-$f.png -nt $S ] || echo "views.py $k $f $P"; done; done
  for f in phone desk phone-night desk-night; do for i in $(python3 -c "from places2 import ORDER; print(*ORDER)"); do [ ../job/$i/$f.png -nt $S ] || echo "one.py $i $f $P"; done; done ) > ../cache/todo
xargs -P 2 -L 1 sh -c 'if [ $(df -m /tmp | tail -1 | awk "{print \$4}") -lt 200 ]; then echo NO ROOM LEFT, not drawn: "$@"; else python3 "$@"; fi' x < ../cache/todo > ../cache/all.log 2>&1
python3 one.py tell; python3 views.py tell; python3 finish.py >> ../cache/all.log 2>&1; echo finished >> ../cache/all.log
