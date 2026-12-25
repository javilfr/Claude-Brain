#!/bin/bash
# every file in full size, three at a time: all.sh, or all.sh 1 1 for a quick look (pixels to a point, phone and desk)
cd /tmp/nora/first/make; P=${1:-3}; D=${2:-2}; F="phone:$P phone-night:$P desk:$D desk-night:$D"
each() { for f in $F; do for w in $1; do echo "${f%:*} ${f#*:} $w"; done; done | xargs -P 3 -L 1 python3 compose.py; }
python3 compose.py phone 0 tell; python3 compose.py desk 0 tell
each "ground pieces"; each join
python3 icon.py; python3 gather.py; cp ../phone.png ../whole.png
