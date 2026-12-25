#!/bin/bash
# run.sh <name> [scale] [samples] [more]: the scene, its passes and a plain picture to look at
cd "$(dirname "$0")"; export OMP_NUM_THREADS=1; n=$1; shift
timeout 3000 python3 scene.py ../ref/$n "$@" 2>&1 | grep -E "Error|error|line|Saved" ; python3 see.py ../ref/$n ../ref/$n.png | tail -1; python3 -c "
from PIL import Image
i=Image.open('../ref/$n.png'); i.resize((780,1688),3).save('../ref/$n.jpg',quality=90)"
