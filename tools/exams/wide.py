"""wide.py <out.jpg> <folder below shots>...: one row per build: phone 1-4, two pages, dark, computer; to look at myself."""
import sys
from PIL import Image
from pathlib import Path
S=Path(__file__).parent/'shots'; H=640; rows=[]
for d in sys.argv[2:]:
    ims=[]
    for n in ('phone-1','phone-2','phone-3','page1-1','page1-2','page2-1','page2-2','dark-1','desk-1'):
        f=S/d/f'{n}.png'
        if f.exists(): i=Image.open(f).convert('RGB'); ims.append(i.resize((round(i.width*H/i.height),H),Image.LANCZOS))
    r=Image.new('RGB',(sum(i.width+8 for i in ims)-8,H),'#777'); x=0
    for i in ims: r.paste(i,(x,0)); x+=i.width+8
    rows.append(r)
o=Image.new('RGB',(max(r.width for r in rows),(H+10)*len(rows)-10),'#777')
for k,r in enumerate(rows): o.paste(r,(0,k*(H+10)))
o.save(sys.argv[1],quality=86); print(o.size)
