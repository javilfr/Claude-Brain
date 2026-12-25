"""ba.py <task> <before dir> <after dir> <out>: two rows, before over after, all pictures of a build at one height"""
import sys
from pathlib import Path
from PIL import Image
S=Path(__file__).parent/'shots'; t,a,b,o=sys.argv[1:5]; names=sys.argv[5].split(',') if len(sys.argv)>5 else ['phone-1','phone-2','page1-1','page2-1','dark-1','desk-1']; rows=[]
for d in (a,b):
    ims=[Image.open(S/d/f'{n}.png').convert('RGB') for n in names if (S/d/f'{n}.png').exists()]; ims=[i.resize((round(i.width*844/i.height),844),Image.LANCZOS) for i in ims]
    r=Image.new('RGB',(sum(i.width for i in ims)+12*(len(ims)-1),844),(120,120,120)); x=0
    for i in ims: r.paste(i,(x,0)); x+=i.width+12
    rows.append(r)
W=max(r.width for r in rows); im=Image.new('RGB',(W,1700),(120,120,120)); im.paste(rows[0],(0,0)); im.paste(rows[1],(0,856)); im.save(S/o,quality=86); print(im.size)
