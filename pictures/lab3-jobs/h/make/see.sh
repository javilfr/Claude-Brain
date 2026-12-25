#!/bin/bash
# see.sh <px> [x,y ...] : prints, then the whole beside places at double size
cd "$(dirname "$0")/.."; px=$1; shift; OMP_NUM_THREADS=1 timeout 220 python3 make/picture.py ref/p.png $px; python3 - "$px" "$@" <<'P'
import sys; from PIL import Image
px=float(sys.argv[1]); a=Image.open('ref/p.png').convert('RGB'); k=px
P=[tuple(map(float,q.split(','))) for q in sys.argv[2:]]
W=Image.new('RGB',(600+560*((len(P)+1)//2),1220),'white'); W.paste(a.resize((585,1266),Image.LANCZOS).crop((0,0,585,1220)),(0,0))
for i,(x,y) in enumerate(P):
    w=138; c=a.crop((int((x-w)*k),int((y-w*1.09)*k),int((x+w)*k),int((y+w*1.09)*k))).resize((552,602),Image.LANCZOS); W.paste(c,(600+560*(i//2),(i%2)*610))
W.save('ref/look.jpg',quality=90)
P
