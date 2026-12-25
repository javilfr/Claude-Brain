#!/bin/sh
# every file in full size, two forms at a time: phone 1170 x 2532, desk 2880 x 1800, by day and by night.   sh all.sh <folder>  (default ../full)
cd "$(dirname "$0")" || exit 1
to=${1:-../full}; mkdir -p "$to"
python3 first.py 3 --all "$to" phone & python3 first.py 2 --all "$to" desk & wait
python3 first.py 3 --all "$to" phone-night & python3 first.py 2 --all "$to" desk-night & wait
echo "all in $to"
