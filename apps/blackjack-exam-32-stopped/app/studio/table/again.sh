cd /tmp/cards/one; Q='grep --line-buffered -v Fontc\|^Fra\|Saved\|Deprec\|use_nodes\|CUEW'
/tmp/bv/bin/python -u make/pieces.py phone 3 18 0.5 1,3,4,5,6,7,8,9,10 hit,stand,double,split,surrender,bet 2>&1 | $Q
echo AGAIN_DONE
