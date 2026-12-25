# run.sh <px> <out> : one try, its noise hidden
/tmp/bv/bin/python /tmp/cards/one/make/${3:-phone}.py $1 $2 $4 2>&1 | grep -v "Fontc\|^Fra\|Saved\|Deprec\|use_nodes\|CUEW\|^\[\["
