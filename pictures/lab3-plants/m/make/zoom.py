"""crops of a print side by side: zoom.py in out x,y,w,h ..."""
import sys
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGB'); k=im.width/390; T=[]
for a in sys.argv[3:]:
    x,y,w,h=map(float,a.split(',')); c=im.crop([int(v*k) for v in (x,y,x+w,y+h)]); T.append(c.resize((int(w/h*760),760),3))
W=sum(t.width+8 for t in T); o=Image.new('RGB',(W,760),'white'); X=0
for t in T: o.paste(t,(X,0)); X+=t.width+8
o.save(sys.argv[2],quality=90)
