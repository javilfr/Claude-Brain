#!/bin/sh
# the painted folder -> the small files the app loads
here=$(cd "$(dirname "$0")" && pwd); app=$here/..
[ -d "$1/ground" ] && python3 "$here/../../../.brain/look/scene.py" "$1" --to "$app/img/terrace"
python3 - "$1" "$app/img" <<'P'
import glob, os, sys
from PIL import Image
a, b = sys.argv[1:]
for d in ('pages', 'bits'):
    os.makedirs(f'{b}/{d}', exist_ok=True)
    for f in glob.glob(f'{a}/{d}/*.png'): Image.open(f).convert('RGB').save(f'{b}/{d}/{os.path.basename(f)[:-4]}.webp', quality=84, method=5)
f = f'{a}/pages/lemon.fine.png'
if os.path.exists(f): Image.open(f).convert('RGB').crop((250, 480, 1010, 1240)).resize((180, 180), 1).save(f'{b}/icon.png')
P
