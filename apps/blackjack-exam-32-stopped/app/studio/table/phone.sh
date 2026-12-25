cd /tmp/cards/one; Q='grep --line-buffered -v Fontc\|^Fra\|Saved\|Deprec\|use_nodes\|CUEW'
PY="/tmp/bv/bin/python -u"
$PY make/extras.py 2>&1 | $Q
$PY make/pieces.py phone 3 18 0.5 2>&1 | $Q
$PY make/phone.py 3 try/full.png 32 2>&1 | $Q && cp try/full.png phone.png && cp try/full.png whole.png
echo PHONE_DONE
