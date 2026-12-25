# run.sh <px> <out> : one try, its noise hidden
/tmp/bv/bin/python /tmp/cards/two/make/${3:-phone}.py $1 $2 2>&1 | grep -v "Fontc\|^Fra\|Saved\|Deprec\|use_nodes\|CUEW\|^\[\["
