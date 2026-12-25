import sys,os
from PIL import Image,ImageDraw
o,out,suf,*n=sys.argv[1:]; W=int(os.environ.get('W',390)); H=int(W*380/390); c=int(os.environ.get('C',6)); s=Image.new('RGB',(c*(W+8),((len(n)+c-1)//c)*(H+8)))
for i,t in enumerate(n):
    p=f'{o}/{t}/{suf}.webp'
    if os.path.exists(p): im=Image.open(p); im=im.crop((0,0,im.width,int(im.width*380/390))).resize((W,H),1); ImageDraw.Draw(im).text((8,H-16),t,fill=0); s.paste(im,((i%c)*(W+8),(i//c)*(H+8)))
s.save(out,quality=88)
