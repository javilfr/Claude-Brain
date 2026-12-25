#!/bin/sh
# a quick look, small: try.sh <folder> phone phone-night desk desk-night
cd "$(dirname "$0")" || exit 1
out=$1; shift; mkdir -p "$out"
for n in "$@"; do
  case $n in *-night) a="${n%-night} night";; *) a=$n;; esac
  python3 opening.py $a --px 2 --out "$out" > "$out/$n.log" 2>&1; tail -n 1 "$out/$n.log"
done
