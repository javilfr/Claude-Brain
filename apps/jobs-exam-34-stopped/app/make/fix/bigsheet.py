"""before and after side by side at the size of a phone -> sheet.jpg"""
from PIL import Image, ImageDraw; import json, os, sys
g=lambda p:Image.open(p).convert('RGBA'); F='/tmp/nora/fix/'; N='/tmp/nora/'
W=['name','third','second','first','water','home','money','ticket','all','sheet','birds','nora','gull']; SP=json.load(open(N+'views/all/spots.json'))
sys.path.insert(0,F+'make/views'); from all import STATE,WO
def comp(root,ta,size):
    im=g(f'{root}/ground/{ta}.png')
    for o in W:
        st={'sheet':'form','gull':'flying','water':'yes','home':'yes','money':'yes','ticket':'yes'}.get(o,'there'); p=f'{root}/pieces/{ta}/{o}.{st}.png'; os.path.exists(p) and im.alpha_composite(g(p))
    return im.convert('RGB').resize(size,1)
def mapp(root,ta,size):
    im=g(f'{root}/ground/{ta}.png'); f=ta.split('-')[0]; k=im.width/(390 if f=='phone' else 1440); C=(195,422) if f=='phone' else (470,450); P={}
    for j,(x,y,_) in SP[f].items():
        st={'worth':'worth','perhaps':'perhaps','leave':'leave'}.get(WO[j]['group']) or STATE[j]
        if st not in P: P[st]=g(f'{root}/pieces/{ta}/crown.{st}.png').crop(tuple(int(v*k) for v in (C[0]-32,C[1]-35,C[0]+32,C[1]+29)))
        im.alpha_composite(P[st],(max(0,int((x-32)*k)),max(0,int((y-35)*k)))) 
    return im.convert('RGB').resize(size,1)
S=Image.new('RGB',(1590,4300),'white'); x=0
for t in ('phone','phone-night'):
    for r in ('first','fix/opening'): S.paste(comp(N+r,t,(390,844)),(x,0)); x+=398
x=0
for t in ('phone','phone-night'):
    for r in ('views/all','fix/all'): S.paste(mapp(N+r,t,(390,844)),(x,852)); x+=398
y=1704
for t in ('desk','desk-night'): 
    for i,r in enumerate(('views/all','fix/all')): S.paste(mapp(N+r,t,(792,495)),(i*797,y))
    y+=503
for t in ('desk','desk-night'):
    if os.path.exists(F+f'opening/ground/{t}.png'):
        for i,r in enumerate(('first','fix/opening')): S.paste(comp(N+r,t,(792,495)),(i*797,y))
    y+=503
y0=y
for i,n in enumerate(('worth','perhaps','leave','sent','talks','over')):
    for j,(r,s) in enumerate((('views','') ,('fix',''),('views','-night'),('fix','-night'))):
        b=Image.new('RGBA',(120,120),(225,190,140,255) if not s else (52,62,108,255)); b.alpha_composite(g(f'{N}{r}/all/small/{n}{s}.png').resize((120,120),1)); S.paste(b.convert('RGB'),(i*124+(j//2)*796,y0+(j%2)*124))
y0+=256; ss=Image.open(F+'tmp/ss.png').convert('RGB'); S.paste(ss,(0,y0)); S=S.crop((0,0,1590,y0+1230)); S.save(F+'sheet.jpg',quality=88); S.crop((0,0,1590,1700)).save(F+'tmp/a1.png'); S.crop((0,1700,1590,y0)).save(F+'tmp/a2.png'); S.crop((0,y0,1590,y0+1230)).save(F+'tmp/a3.png')
