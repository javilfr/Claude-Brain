#!/bin/bash
# everything in full size, days first, two at a time. What is whole and newer than ../cache/stamp is left alone; what is missing or cut off is drawn again.
# days_nights.sh [pixels to a point, 2]
cd /tmp/nora/views/make
export PX=${1:-2}
C=/tmp/nora/views/cache
[ -f $C/stamp ] || touch $C/stamp
part() {
  name=$1; shift
  for turn in 1 2 3; do
    python3 whole.py "$@" > $C/todo
    [ -s $C/todo ] || break
    echo "== $name, turn $turn: $(wc -l < $C/todo) to draw" >> $C/all.log
    xargs -P 2 -L 1 sh one_drawing.sh < $C/todo >> $C/all.log 2>&1
  done
  (python3 one.py tell && python3 views.py tell && python3 finish.py) >> $C/all.log 2>&1
  python3 whole.py "$@" > $C/left
  if [ -s $C/left ]; then
    echo "== $name: NOT whole" >> $C/all.log; cat $C/left >> $C/all.log
  else
    date > ../$name-done; echo "== $name: all whole" >> $C/all.log
  fi
}
part days phone desk
part nights phone-night desk-night
echo finished >> $C/all.log
