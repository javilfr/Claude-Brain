import sys,glob,os
from PIL import Image
o,out=sys.argv[1:]; s=Image.new('RGB',(2000,1250),'#efcf9d'); s.paste('#3b4570',(1000,0,2000,1250))
for k,sf in ((0,''),(1000,'-night')):
    x,y=20+k,20; g=lambda n:Image.open(f'{o}/{n}{sf}.webp').convert('RGBA'); p=lambda n,x,y:s.paste(g(n),(x,y),g(n))
    p('pay',x,y)
    r=g('reach'); a=r.crop((0,0,36,192)); m=r.crop((48,0,240,192)).resize((192,192)); z=r.crop((264,0,300,192)); X=x+45+100
    s.paste(a,(X-18,y+0),a); s.paste(m,(X+18,y),m); s.paste(z,(X+210,y),z); p('now',x+225-36,y-14)
    for i,n in enumerate(('desk-day','home-day','site-day')): p(n,x+i*180,y+210)
    for j,st in enumerate(('yes','part','no')):
        for i,n in enumerate(('water','home','money','train')): p(f'{n}-{st}',x+i*210,y+410+j*215)
for k,sf in ((0,''),(1000,'-night')):
    y=20
    for n in ('top','mid','foot'):
        i=Image.open(f'{o}/paper-{n}{sf}.webp').convert('RGBA').crop((740,0,1110,9999)); i=i.crop((0,0,370,dict(top=360,mid=720,foot=240)[n])); i=i.resize((i.width//2,i.height//2)); s.paste(i,(k+800,y+620-0),i) if 0 else s.paste(i,(k+812,210+y),i); y+=i.height
s.save(out,quality=88)
