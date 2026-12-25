# three small ones: there, from above, in the hand
from wood import *
from people import figure, hand
F=font('Vollkorn',900); f2=font('Vollkorn',600)
STONE=['#8c3f3f','#5f8f80','#6d7f93','#c9b48e','#a86a55','#39546a','#8a7690','#d8cdb4']
def pebbles(s,inside,size,cols=STONE,n=2600,wet=lambda x,y:1,seed=1,dark='#2a3646'):
    r=np.random.default_rng(seed); P=[]
    for _ in range(n):
        x,y=r.uniform(-5,s.w+5),r.uniform(0,s.h+10)
        if inside(x,y): P.append((x,y))
    for x,y in sorted(P,key=lambda p:p[1]):
        a=size(y)*r.uniform(.5,1.25); q=lump(x,y,a,a*r.uniform(.5,.8),r); c=rgb(cols[r.integers(len(cols))]); k=wet(x,y)
        c=mix(c,rgb('#cfc6b4'),.55*(1-k)); s.fill(q,c); s.rim(q,min(1.2,a*.12))
def big(s,x,y,a,b,c,seed,vein=0,turn=0):
    r=np.random.default_rng(seed); q=lump(x,y,a,b,r,.08,60,turn); s.fill(q+np.float32([-5,6]),INK,.55); s.fill(q,c); s.clip(q); s.fill(q+np.float32([a*.12,-b*.2]),tone(c,.18))
    for i in range(vein): s.ink([(x-a*1.1,y-b*.7+i*b*.42),(x-a*.2,y-b*.55+i*b*.4+r.uniform(-5,5)),(x+a*1.1,y-b*.8+i*b*.42)],1.5,1.5,3,colour='#efe6d2' if i%2 else tone(c,-.3))
    s.free(); s.rim(q,2)
def rings(s,pts,col='#eef3ea',flat=.3):
    for x,y,r in pts:
        for k in (1,.62): 
            t=np.linspace(0,6.28,50); s.c.drawPath(path(np.stack([x+r*k*np.cos(t),y+r*k*flat*np.sin(t)],1)),skia.Paint(AntiAlias=True,Color4f=c4(col),Style=skia.Paint.kStroke_Style,StrokeWidth=1.3))
def fir(s,x,y,h,c,r):
    n=int(6+h/14); L=[];R=[]
    for i in range(n):
        t=i/n; w=h*.21*(t+.06); yy=y-h+h*.93*t; L+=[(x-w*r.uniform(.8,1.2),yy+h*.06),(x-w*.45,yy+h*.045)]; R+=[(x+w*r.uniform(.8,1.2),yy+h*.06),(x+w*.45,yy+h*.045)]
    q=[(x,y-h-3)]+R+[(x,y)]+L[::-1]; s.fill(q,c); s.rim(q,.9)
def there(px=1):
    s=Sheet(390,844,px); hz=300; r=np.random.default_rng(3)
    s.block(box(0,0,390,hz),lambda x,y: mix(rgb('#5fa9b4'),rgb('#f1dcb8'),sm(60,280,y)),grain=1)
    p=panorama(48.5285,-113.9925,20,60,eye=3,step=.05,near=200,far=60000)
    for (l,d),c in zip(p.layers(4),('#8fa9c4','#5f82ab','#3f6590','#2b4a63')):
        q=p.place(l,0,390,hz,1.7); s.block(np.concatenate([q,[(390,hz),(0,hz)]]),c); s.ink(q[::4],1.2,1.2,smooth=False)
    for i in range(16): fir(s,-6+i*8.5+r.uniform(-4,4),hz+7,r.uniform(60,135)*(1-i/26),'#1f3346',r)
    for x,h in ((62,112),(92,86),(118,62)): fir(s,x,hz+8,h,'#e0a02f',r)
    s.fill([(70,hz+8),(70,hz-14),(88,hz-30),(106,hz-14),(106,hz+8)],'#a2503a'); s.fill([(64,hz-12),(88,hz-34),(112,hz-12),(106,hz-9),(88,hz-26),(70,hz-9)],INK)
    a=s.get(); n=int(260*px); y0=int((hz+7)*px); k=np.clip(y0-(np.arange(s.H-y0)*.95).astype(int),0,y0); b=a[k]; b=b*np.float32([.72,.84,.9]); m=np.zeros((s.H,s.W),np.float32); m[y0:]=1; C=np.zeros_like(a); C[y0:]=b; s.put(m,s.rubbed(C))
    shore=lambda x: 690-150*sm(60,390,x)
    bot=s.get().copy(); pebbles(s,lambda x,y: y>470+.12*x*0,lambda y: 3+ (y-470)*.035,wet=lambda x,y: float(y<shore(x)+14))
    now=s.get(); t=1-sm(500,650,s.Y+.35*(s.X-120)*.6); inw=(s.Y<np.vectorize(float)(shore(s.X))).astype(np.float32); s.put(inw*t,bot)
    s.ink([(x,shore(x)) for x in range(0,400,30)],2.5,2.5,colour='#f3efe0')
    rings(s,[(205,515,26),(150,450,17),(118,408,11),(100,382,7),(90,366,4.5),(84,355,3)])
    s.person(figure('throw',318,618,165,flip=True,clothes={'jumper':'#c8452f','jeans':'#34507a'},hair='short',age=11))
    big(s,70,742,56,34,'#7f3336',2,3); big(s,192,718,54,32,'#4f8577',3,0); big(s,318,752,58,35,'#46566e',4,2)
    s.words('Stones',F,92,195,112,'#1f2f4d','middle'); s.words('Flick it low and flat.',f2,18,195,146,'#1f2f4d','middle'); return s
def above(px=1):
    s=Sheet(390,844,px)
    s.block(box(0,0,390,844),'#2f5a5c'); pebbles(s,lambda x,y:y>200,lambda y:9,n=3000,seed=5)
    a=s.get(); d=sm(160,620,s.Y-.4*s.X+40*s.noise(90,3)); deep=mix(rgb('#16526b'),rgb('#3f8f92'),sm(100,560,s.Y)); s.put(1-.86*d,s.rubbed(deep,grain=0)); 
    s.fill([(390,560),(230,640),(120,760),(100,844),(390,844)],'#b9ab95'); pebbles(s,lambda x,y:y>560+ (390-x)*.55+(max(0,230-x))*.8,lambda y:10,n=3400,wet=lambda x,y:0,seed=6)
    t=np.linspace(0,1,40)
    boat=lambda x,y,L,W: np.concatenate([np.stack([x+W*np.sin(np.pi*t)**.8,y-L/2+L*t],1),np.stack([x-W*np.sin(np.pi*t)**.8,y-L/2+L*t],1)[::-1]])
    M=skia.Matrix().setRotate(28,300,380)
    s.fill(boat(270,410,190,26),'#0f2f3a',.5)
    s.c.save(); s.c.concat(M); b=boat(300,380,190,27); s.fill(b,'#b83c2a'); s.fill(boat(300,380,170,20),'#dcb27a'); s.rim(b,2); s.c.restore()
    rings(s,[(170,600,34),(135,470,24),(112,385,16),(98,330,11),(90,296,7),(85,275,5)],flat=.95)
    s.fill(lump(300,650,20,26,np.random.default_rng(1)),'#c8a23a'); s.fill(lump(300,642,10,11,np.random.default_rng(2)),'#4a2f28'); s.ink([(285,650),(262,640),(248,622)],8,6)
    big(s,90,790,54,46,'#7f3336',2,3); big(s,205,785,52,46,'#4f8577',3,0); big(s,325,775,52,44,'#46566e',4,2)
    s.words('Stones',F,92,195,112,'#f3ead2','middle'); s.words('Flick it low and flat.',f2,18,195,146,'#f3ead2','middle'); return s
def inhand(px=1):
    s=Sheet(390,844,px); hz=330
    s.block(box(0,0,390,hz),lambda x,y: mix(rgb('#5fa9b4'),rgb('#f1dcb8'),sm(60,300,y)),grain=1)
    p=panorama(48.5285,-113.9925,20,60,eye=3,step=.05,near=200,far=60000)
    for (l,d),c in zip(p.layers(4),('#8fa9c4','#5f82ab','#3f6590','#2b4a63')): s.block(np.concatenate([p.place(l,0,390,hz,1.7),[(390,hz),(0,hz)]]),c)
    s.block(box(0,hz,390,520),lambda x,y: mix(rgb('#8fb7b6'),rgb('#1f5a68'),sm(hz,700,y))); rings(s,[(250,560,40),(170,470,24),(130,425,14),(108,397,8),(96,380,5)],flat=.2)
    s.person(hand('stone',250,850,360,clothes={'jumper':'#c8452f'}))
    s.words('Stones',F,92,195,112,'#1f2f4d','middle'); s.words('Flick it low and flat.',f2,18,195,146,'#1f2f4d','middle'); return s
if __name__=='__main__':
    ims=[f().pull() for f in (there,above,inhand)]; g=np.full((844,20,3),240,np.uint8)
    cv2.imwrite('../studies.jpg',cv2.cvtColor(np.hstack([ims[0],g,ims[1],g,ims[2]]),cv2.COLOR_RGB2BGR),[1,90])
