#!/bin/bash
# look.sh <picture> <out.jpg> x,y x,y ...: the whole beside places at 1:1 pixels (points in, 130 x 130 points each)
python3 - "$@" <<'P'
import sys; from PIL import Image
i=Image.open(sys.argv[1]).convert('RGB'); k=i.width/390; w=i.resize((485,1050),3); n=len(sys.argv)-3; c=(n+1)//2; s=Image.new('RGB',(495+c*530,1060),'#888'); s.paste(w,(0,0))
for j,a in enumerate(sys.argv[3:]):
    x,y=map(float,a.split(',')); h=min(65,195); b=i.crop((int((x-h)*k),int((y-h)*k),int((x+h)*k),int((y+h)*k))).resize((525,525),3); s.paste(b,(495+j//2*530,j%2*530))
s.save(sys.argv[2],quality=88)
P
