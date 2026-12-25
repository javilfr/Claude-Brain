# the wide view: begins again where it stopped when the machine had too little memory
cd /tmp/cards/one; Q='grep --line-buffered -v Fontc\|^Fra\|Saved\|Deprec\|use_nodes\|CUEW'
/tmp/bv/bin/python make/meta.py >/dev/null 2>&1
for k in 1 2 3 4 5 6 7 8 9 10 11 12; do
  [ -s desk.png ] && [ -s pieces/desk/bet.4.png ] && break
  while [ $(free -m | awk 'NR==2{print $7}') -lt 3200 ]; do sleep 10; done
  echo try $k; /tmp/bv/bin/python -u make/pieces.py desk 2 14 2>&1 | $Q
done
[ -s desk.png ] && [ -s pieces/desk/bet.4.png ] && python3 make/desk_sheet.py && touch DESK_READY
echo DESK_DONE
