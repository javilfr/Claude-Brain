#!/bin/sh
# everything in full size. N pictures at a time (each takes up to 1.7 GB): about an hour on four shared cores, all phones first. A town alone: python3 town.py ribe
cd "$(dirname "$0")"; N=${N:-3}; LOG=${LOG:-/tmp/nora-views.log}; : > "$LOG"
{ echo "things.py 3"; echo "all.py phone"; echo "all.py desk"
  T=$(python3 -c "from towns import TOWNS;print(*TOWNS)"); for t in $T; do echo "town.py $t phone"; done; for t in $T; do echo "town.py $t desk"; done; } | xargs -P "$N" -I{} sh -c 'python3 {} >> "'"$LOG"'" 2>&1 || echo "FAILED {}" >> "'"$LOG"'"'
python3 facts.py >> "$LOG"; echo DONE >> "$LOG"
