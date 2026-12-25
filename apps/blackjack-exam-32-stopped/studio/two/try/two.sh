# two.sh <px> <whole|pieces> <folder> view-form ...
cd /tmp/cards/two; px=$1; w=$2; o=$3; shift 3
for v in "$@"; do echo $v; done | xargs -P 1 -I{} sh -c '/tmp/bv/bin/python make/take.py ${1%-*} ${1#*-} '$px' '$w' '$o'/${1%-*} 2>&1 | grep --line-buffered -v "Fontc\|^Fra\|Saved\|Deprec\|use_nodes\|CUEW\|^\[\["' _ {}
echo FINISHED
