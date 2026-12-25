"""scene.py phone|desk : Ullswater, an October morning, sewn. The world is one; the two sheets place it differently."""
import sys;sys.path.insert(0,__file__.rsplit('/',1)[0])
from things import *;import time
which=sys.argv[1] if len(sys.argv)>1 else 'phone'
T0=time.time();rng=np.random.default_rng(11)
def say(*a): print(f'{time.time()-T0:6.1f}',*a,flush=True)
if which=='phone':
    L=dict(W=1170,H=2532,shore=1216,cloth=(0,1216),cloud=(-40,262,1290,535,905),fellA=(-60,1500,470,.42,262),fellB=(-760,2150),house=(800,1210,1.28),
      wood=(-10,1190),walls=[],sheep=[(140,985,1.25,1),(168,1003,1.25,-1),(428,1000,1.2,1)],trees=[('spruce',42,250),('spruce',-8,200),('oakC',128,200),('larch',238,285),('birch',352,225),('spruce',418,180),('oak',500,175),('pineA',590,350),('oakB',985,235),('birch',905,250),('pineB',1072,330),('larch',1150,270)],
      swan=(300,1500,.25,False),girl=(196,2010,.50),bed=1690,beach=(1925,2100),stones=[(270,2330,175,96),(640,2215,150,100),(915,2385,190,104)],
      reeds=(1010,1190,2075,15,(470,700)),title=(585,372,285,'c'),line=(585,494,66,'c'),rings=[(560,1790,92),(745,1716,58),(868,1668,36),(948,1634,22)],leaves=[(505,2440,84,.35),(1040,2190,58,2.5)])
else:
    L=dict(W=2880,H=1800,shore=900,cloth=(0,900),cloud=(900,-150,2100,20,560),fellA=(-60,1720,900,.36,322),fellB=(-1250,4200),tall=.80,house=(2010,892,1.45),
      wood=(-10,2900),walls=[],sheep=[(450,640,1.3,1),(486,656,1.3,-1),(800,680,1.2,1),(832,672,1.2,-1)],trees=[('spruce',42,250),('spruce',-8,200),('oakC',150,230),('larch',300,300),('birch',430,240),('spruce',520,200),('spruce',575,150),('oak',690,190),('birch',830,160),('oakB',940,170),('spruce',1040,130),('larch',1110,190),('spruce',1180,150),('oakC',1300,150),('birch',1410,180),('spruce',1490,170),('oak',1600,180),('pineA',1750,390),('spruce',1690,220),('oakB',2260,270),('birch',2150,280),('pineB',2390,390),('larch',2510,330),('spruce',2600,260),('spruce',2660,310),('birch',2740,250),('oakC',2840,240)],
      swan=(1440,1165,.29,True),girl=(640,1480,.60),bed=1240,beach=(1395,1530),stones=[(1010,1650,190,100),(1430,1600,170,108),(1850,1655,205,106)],
      reeds=(2560,2900,1560,26,(560,860)),title=(170,312,290,'l'),line=(182,428,66,'l'),leaves=[(1210,1700,84,.35),(700,1700,64,2.6),(2140,1640,70,-.4)],rings=[(1010,1292,96),(1200,1232,46),(1335,1192,30),(1420,1166,18)])
    L['swan']=(1690,1130,.29,False)
W,H=L['W'],L['H'];SY=L['shore'];yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
sm=lambda a,b,t:(lambda q:q*q*(3-2*q))(np.clip((t-a)/(b-a),0,1))
# ---- the cloth, dyed for the hour
k=np.clip(yy/SY,0,1)[...,None];sky=(1-sm(.0,.62,k))*np.array([.545,.665,.755])+sm(.0,.62,k)*np.array([.80,.83,.81])
sky=sky*(1-sm(.5,.92,k)*.85)+np.array([.985,.865,.70])*sm(.5,.92,k)*.85
wash=cv2.resize(rng.normal(0,1,(9,7)).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC)[...,None]
C=linen(H,W,(sky*(1+.018*wash)).astype(np.float32),rng);say('cloth')

# ---- clouds: altocumulus in rows, lit from the left
x,y,w,c0,c1=L['cloud'];ph=load('cloudB');ph=ph[:,12:];lum=cv2.GaussianBlur(ph.mean(2),(0,0),.8)
loc=lum-cv2.GaussianBlur(lum,(0,0),60)*.35
I,_=place(np.dstack([loc]*3),np.ones(lum.shape),W,H,x,y,w);c=I[...,0]
fade=sm(c0,c0+90,yy)*(1-sm(c1-110,c1,yy))*(sm(1180,1420,xx) if which=='desk' else 1)
t_=np.clip((c-.24)/.42,0,1);m=((t_*fade)>.16)
img=(np.array([.70,.70,.76])*(1-t_[...,None])+np.array([1.,.965,.885])*t_[...,None]).astype(np.float32)
img=np.where(yy[...,None]>c1-230,img*np.array([1,.965,.92]),img).astype(np.float32)
A=flow(np.dstack([cv2.GaussianBlur(t_.astype(np.float32),(0,0),2)]*3),7,(np.full((H,W),-.10,np.float32),np.full((H,W),.35,np.float32)))
bx=Threads([mix((.66,.67,.74),(.84,.83,.84),q) for q in(0,.35,.7,1)]+[mix((.90,.87,.84),(1,.97,.9),q) for q in(0,.4,.75,1)]+[(1,.93,.80),(.98,.88,.76)])
S=fill(img,m.astype(np.float32),A,bx,rng,5.,40,2.2,.30,.4,1.6);lay(C,S,.2)
S=fill(img,((t_*fade)>.6).astype(np.float32),A,bx,rng,4.2,28,1.7,.3,.5,1.6);lay(C,S,.2);say('clouds',len(S))

# ---- fells
def ridge(lum,thr,y0,y1):
    h,w=lum.shape;a=int(y0*h);b=int(y1*h);d=lum[a:b]<thr;r=np.where(d.any(0),d.argmax(0),b-a)+a
    return cv2.medianBlur(r.astype(np.float32)[None],5)[0]
def fell(name,x,w,base,photo_base,thr,y0,y1,gr,given,wt,ws,ln,taper=None,haze=None,rim=None,paint=None,tall=1.):
    """A hill out of a photograph: everything under its ridge line, down to photo_base, set on the shore line."""
    p=load(name);r=ridge(cv2.GaussianBlur(p.mean(2),(0,0),1),thr,y0,y1);h0,w0=p.shape[:2];f=w/w0;y=base-photo_base*h0*f*tall
    al=(np.arange(h0)[:,None]>r[None]).astype(np.float32);p=gr(p)
    I,M=place(p,al,W,H,x,y,w,h0*f*tall)
    if paint: I=paint(I,y,f)
    M=cv2.GaussianBlur(M,(0,0),2)
    if taper is not None: M=M*(yy>taper)
    M=(M>.5)&(yy<base+4)&(xx>=0)
    if haze: I=I*(1-haze[1])+np.array(haze[0],np.float32)*haze[1];
    A=flow(I,8,(given,np.full((H,W),wt,np.float32)));bx=threads(I[M],18)
    for q,(a,b,cv_) in enumerate(((ws*1.25,ln*1.2,1.6),(ws,ln,2.0))): lay(C,fill(I,M.astype(np.float32),A,bx,rng,a,b,cv_,.3,.25,2.),.34)
    top=np.where(M.any(0),M.argmax(0),-1);g=np.array([(i,top[i]) for i in range(0,W,3) if top[i]>0],float)
    if rim is not None and len(g)>3: lay(C,split_line(g,ws,rim,22,.3,rng),.3)
    return M
nzf=lambda sx,sy,sd:cv2.warpAffine(cv2.resize(np.random.default_rng(sd).normal(0,1,(int(2*H/sy)+3,int(2*W/sx)+3)).astype(np.float32),(2*W,2*H),interpolation=cv2.INTER_CUBIC),np.float32([[1,0,-W*.3],[.42,1,-H*.5]]),(W,H))
def blue(I,y,f):
    """Distance: only two or three blues, lighter towards the foot; folds of the hill in the darker one."""
    l=np.clip(I.mean(2,keepdims=True),0,1);q=sm(-.5,.7,nzf(70,95,8)-nzf(200,60,9)*.5)[...,None];foot=np.clip((yy-(SY-300))/270,0,1)[...,None]
    J=np.array([.40,.48,.62])*(1-q)+np.array([.60,.65,.74])*q;J=J*(.82+.4*l);return (J*(1-foot*.5)+np.array([.80,.79,.80])*foot*.5).astype(np.float32)
x,w=L['fellB'];g=np.full((H,W),.25,np.float32)+.35*np.sin(xx/170)
fell('fellB',x,w,SY-6,.455,.57,.22,.45,lambda p:grade(p,(1.,1.,1.),1.9,.3,.38,.02),g,.5,4.2,30,haze=None,rim=(.40,.47,.60),paint=blue,tall=L.get('tall',1.32))
nzf=lambda sx,sy,sd:cv2.warpAffine(cv2.resize(np.random.default_rng(sd).normal(0,1,(int(2*H/sy)+3,int(2*W/sx)+3)).astype(np.float32),(2*W,2*H),interpolation=cv2.INTER_CUBIC),np.float32([[1,0,-W*.3],[.42,1,-H*.5]]),(W,H))
def bracken(I,y,f):
    """What grows on the hill: heather and crag above, rust-red bracken on the slope, green intake fields at the foot; gullies run down."""
    l=I.mean(2,keepdims=True);hgt=np.clip((SY-yy)/(SY-(SY-370)),0,1);a=nzf(230,46,3);b=nzf(120,22,4);c=nzf(60,120,5)
    n=lambda v,k,q:sm(k,k+q,v)[...,None]
    J=np.array([.70,.44,.26])*(.45+.95*l);J=J*(1-n(a+hgt*1.6-.9,.0,.8)*.8)+np.array([.57,.47,.47])*(.5+.95*l)*n(a+hgt*1.6-.9,.0,.8)*.8
    J=J*(1-n(b-hgt*1.3,.05,.5)*.8)+np.array([.55,.56,.31])*(.5+.9*l)*n(b-hgt*1.3,.05,.5)*.8
    J=J*(1-n(c,.55,.35)*.5)+np.array([.34,.27,.32])*n(c,.55,.35)*.5
    e=nzf(38,20,7)+hgt*1.1;J=J*(1-n(e,1.55,.3)*.75)+np.array([.62,.60,.62])*n(e,1.55,.3)*.75
    return np.clip(J*1.04,0,1).astype(np.float32)
x,w,tx,ts,th=L['fellA'];g=(.72+.30*nzf(150,150,12)).astype(np.float32)
FA=fell('fellA',x,w,SY-6,.50,.86,.1,.45,lambda p:grade(p,(.93,.90,.84),1.9,.95,.60,-.16),g,.62,4.2,24,taper=(SY-6)-1e4*(xx<tx)-np.maximum(0,th-6-(xx-tx)*ts),rim=(.52,.40,.33),paint=bracken);say('fells')

# dry stone walls climb the fell, sheep between them
topA=np.where(FA.any(0),FA.argmax(0),SY)
for a,b_ in L['walls']:
    t=np.linspace(0,1,30);X=a+(b_-a)*t+5*np.sin(t*9);Y=SY-90+(topA[np.clip(int(b_),0,W-1)]+4-SY+90)*t+6*np.sin(t*6)
    lay(C,[split_line(np.stack([X+1,Y+3],1),3.6,(.30,.27,.27),12,.1,rng),split_line(np.stack([X,Y],1),3.4,(.70,.68,.66),8,.3,rng)],.3)
def sheep(a,b_,k,f=1):
    """A Herdwick far off: two legs each side, a grey fleece of three knots, the white face."""
    S=[stitch(a+d*k,b_+2*k,a+d*k,b_+7*k,2.4,(.25,.22,.22))[None] for d in(-4.5,-2.5,3,5)]
    S+=[stitch(a-6*k,b_+d*k,a+6*k,b_+d*k,3.4*k,np.array(c),-.05)[None] for d,c in((2.2,(.52,.50,.52)),(0,(.74,.72,.71)),(-2.2,(.90,.88,.84)))]
    lay(C,S+[stitch(a+6*k*f,b_-3.4*k,a+9.6*k*f,b_-.6*k,3.2*k,(.97,.96,.93))[None]],.35)
for q in L['sheep']: sheep(*q)
# ---- the wood on the far shore
def crop(n,x0,y0,x1,y1):
    p=load(n) ;h,w=p.shape[:2];return p[int(y0*h):int(y1*h),int(x0*w):int(x1*w)]
def pol(sh,pts):
    m=np.zeros(sh[:2],np.uint8);cv2.fillPoly(m,[np.int32([(a*sh[1],b*sh[0]) for a,b in pts])],1);return m
def tree(kind,x,h):
    """One tree out of its photograph; the stitch follows the habit of the kind."""
    ang=None;w,l=4.0,15;gr=lambda p:p;flip=rng.random()<.5
    if kind=='spruce': return spruce(x,h)
    if kind=='pineA':
        q=np.asarray(Image.open(f'{HERE}/cut/pineA.png')).astype(np.float32)/255;p,a=q[...,:3],q[...,3]*(~((q[...,:3].min(2)>.62)|(q[...,2]>q[...,0]*.98)))*pol(q.shape,[(0,0),(1,0),(1,.50),(.5,.55),(.5,1),(.2,1),(.2,.6),(0,.5)]);gr=lambda p:grade(p,(.92,1.0,.86),1.1,1.15,.4,-.03);w,l=3.8,15;mode=0
    elif kind=='pineB': p=crop('pineB',.45,.05,.78,.72);a=((p[...,2]<p[...,0]*.92)|(p.mean(2)<.36)).astype(np.float32)*pol(p.shape,[(.35,0),(.55,0),(.8,.3),(1,.6),(1,.85),(.5,1),(.35,1),(.05,.8),(0,.5),(.1,.2)]);gr=lambda p:grade(p,(.90,1.0,.95),1.1,.95,.4);mode=0
    elif kind=='oak': p=crop('oak',.06,.03,.86,.79);a=((p.mean(2)<.62)&~((p[...,1]>p[...,0])&(np.arange(p.shape[0])[:,None]>.8*p.shape[0]))).astype(np.float32)*pol(p.shape,[(.28,0),(.72,0),(.9,.4),(.99,.62),(.95,.8),(.6,1),(.4,1),(.03,.82),(.02,.6),(.1,.38)]);gr=lambda p:grade(p,(1.22,.95,.75),1.25,1.35,.38,.09);mode=1
    elif kind=='oakB': p=crop('oakB',.27,.03,.95,.93);a=((p[...,2]<p[...,0]*1.02)|(p.mean(2)<.3)).astype(np.float32);a[int(.72*a.shape[0]):]*=pol(a.shape,[(.3,0),(.62,0),(.62,1),(.3,1)])[int(.72*a.shape[0]):];gr=lambda p:grade(p,(1.2,.98,.72),1.2,1.35,.4,.08);mode=1
    elif kind=='oakC': p=crop('oakC',.05,.07,.87,.69);a=((p[...,2]<p[...,0]*.9)).astype(np.float32)*pol(p.shape,[(.22,0),(.70,0),(.88,.36),(.97,.55),(.95,.72),(.84,.85),(.63,.89),(.6,1),(.46,1),(.44,.9),(.24,.9),(.08,.82),(.02,.68),(.09,.54),(.27,.4)]);gr=lambda p:grade(p,(1.05,1.0,.8),1.15,1.2,.4,.04);mode=1
    elif kind=='larch': p=crop('larch',.63,.02,.80,.53);a=((p[...,0]-p[...,2])>.13).astype(np.float32)*pol(p.shape,[(.38,0),(.55,0),(.62,.2),(.85,.5),(.95,.85),(.8,1),(.2,1),(0,.85),(.05,.5),(.25,.2)]);gr=lambda p:grade(p,(1.05,1.02,.8),1.15,1.1,.5);mode=2
    elif kind=='birch': p=crop('larch',.30,.02,.545,.54);a=((p[...,0]-p[...,2])>.10).astype(np.float32)*pol(p.shape,[(.3,.05),(.45,0),(.62,.1),(.85,.3),(.98,.6),(1,.9),(.85,1),(.15,1),(0,.8),(.03,.4)]);gr=lambda p:grade(p,(1.02,1.12,.72),1.1,1.1,.5,.04);mode=3
    a=cv2.morphologyEx(a,cv2.MORPH_CLOSE,np.ones((3,3)));p=gr(p)
    if mode: p[...,1]=np.minimum(p[...,1],p[...,0]*.93)
    f=h/p.shape[0];sw=p.shape[1]*f
    x0,y0=int(x-sw/2)-6,int(SY-6-h)-6;ww,hh=int(sw)+12,int(h)+12
    I,M=place(p,a,ww,hh,6,6,sw,h,flip);Y,X=np.mgrid[0:hh,0:ww].astype(np.float32);u=(X-ww/2)/(ww/2);sg=np.where(u>0,1.,-1.)
    if mode==0: ga=-.9*u*.6+rng.normal(0,.1);gw=.55;ga=np.full_like(X,0)+.35*u
    elif mode==1: ga=np.arctan2(-(1-Y/hh)*1.2-.1,u)+.0;gw=.45
    elif mode==2: ga=.55*sg;gw=.8
    else: ga=1.57-.35*u;gw=.8
    A=flow(I,3,(np.broadcast_to(ga,X.shape).astype(np.float32),np.full(X.shape,gw,np.float32)))
    M=(M>.45).astype(np.float32);bx=threads(I[M>0],12);jit=(.1,.45,.15,.12)[mode]
    o=[fill(I*.72,cv2.erode(M,np.ones((3,3))),A,bx,rng,w*1.15,l*1.3,1.3,.6,.15,2.),fill(I,M,A,bx,rng,w,l,2.6,.55,.38,3.,.06,'up',None,jit,3.)]
    if mode==3:
        for q in range(2):
            bx_=ww*(.40+.2*q+rng.uniform(-.04,.04));P=bend([(bx_,hh-2),(bx_+rng.uniform(-3,3),hh*.72),(bx_+rng.uniform(-7,7),hh*.46)],16)
            o.append(split_line(P+[2,0],4.6-q,(.35,.31,.29),14,.1,rng,.3));o.append(split_line(P,4.6-q,(.97,.95,.90),14,.45,rng,.4))
            for z in range(5): u_=P[rng.integers(1,len(P)-2)];o.append(stitch(u_[0]-2.4,u_[1],u_[0]+2,u_[1]+.6,2.2,(.2,.18,.18),0,.1)[None])
        T_=M.copy();T_[int(hh*.70):]=0;o.append(fill(I,T_,A,bx,rng,w,l,.75,.55,.38,3.,.06,None,None,jit,3.))
    S=np.concatenate(o);S[:,[0,2,4]]+=x0;S[:,[1,3,5]]+=y0;lay(C,S,.4)
def spruce(x,h,C_=None,by=None):
    """Norway spruce sewn from knowledge: whorls of hanging boughs, each bough a few slanting threads, dark below, lit from the left."""
    by=by or SY-6;o=[split_line([(x,by),(x+1,by-h)],4,rgb('#4a3a2c'),20,.2,rng)];n=int(h/7.5)
    g=[rgb(c) for c in('#2c4636','#36553f','#22382e','#46664a','#5b7a52')]
    for i in range(n):
        t=i/n;y=by-h*.05-(h*.95)*t;r=(h*.215)*(1-t)**.85*rng.uniform(.8,1.12)+2
        o.append(stitch(x-r*.8,y+r*.42,x+r*.8,y+r*.42,5,g[2]*.8,.12,.1)[None])
        for s in(-1,1):
            for q in range(max(2,int(r/4.2))):
                f=(q+.4)/max(2,int(r/4.2));bx_=x+s*r*f;yy_=y+r*.45*f*f+rng.normal(0,1.2);l=6+r*.16
                cc=g[rng.integers(4)]*(1.18 if s<0 else .88);cc=g[4]*1.05 if s<0 and rng.random()<.22 else cc
                o.append(stitch(bx_-s*l*.35,yy_-l*.3,bx_+s*l*.5,yy_+l*.72,3.7,cc,.08*s,.35)[None])
    lay(C,np.concatenate(o),.4)
# the mass of the wood behind
p=grade(load('larch18')[20:270,90:],(1.02,.98,.85),1.15,.95,.42,-.05);x0,x1=L['wood'];hh=118
px=np.arange(W);top=SY-hh*(.62+.22*np.sin(px/83.)+.16*np.sin(px/31.+1)+.08*np.sin(px/13.))
I=np.zeros((H,W,3),np.float32);xw=0;q=cv2.resize(p,(int(p.shape[1]*150/250*1.35),150))
while xw<W: e=min(W,xw+q.shape[1]);I[SY-150:SY,xw:e]=q[:,:e-xw];xw=e;q=q[:,::-1]
M=((yy>top[None])&(yy<SY-2)).astype(np.float32);A=flow(I,4,(np.full((H,W),1.35,np.float32)+.5*np.sin(xx/23),np.full((H,W),.6,np.float32)))
lay(C,fill(I,M,A,threads(p,16),rng,4.4,18,3.2,.5,.25,3.,.06,'up',None,.2),.42)
for t in sorted(L['trees'],key=lambda t:-t[2]): tree(*t)
say('wood')
hx,hy,hs=L['house']
# bank: grass, bracken, stones at the water
for i in range(int(W*1.5)):
    X=rng.uniform(0,W);Y=SY-rng.uniform(0,13)
    c=[rgb(q) for q in('#8a8146','#a98f4a','#6d6d3c','#94602f','#b7a366','#5a5533')][rng.integers(6)]
    lay(C,stitch(X,Y,X+rng.normal(0,4),Y-rng.uniform(7,15),3.4,c*rng.uniform(.85,1.1),0,.3)[None],.35)
lay(C,ground(W,SY-5,SY+3,rng,lambda x:SY-9,5,6,lambda q:3),.4)
lay(C,move(boathouse(rng,hs,3.5),hx,hy),.42);say('house')
for i in range(26):
    X=hx+hs*rng.uniform(120,190);Y=SY-2;lay(C,stitch(X,Y,X+rng.normal(0,6),Y-rng.uniform(12,34),3.4,[rgb('#b98a35'),rgb('#8d7a38'),rgb('#a3562b')][rng.integers(3)],.05,.3)[None],.35)

# ---- the lake gives back what stands above it
by0,by1=L['beach'];line=lambda X:by0+(by1-by0)*np.clip(X/W,0,1)**.8+12*np.sin(X/90.)+7*np.sin(X/37.+1)
lx=line(np.arange(W,dtype=np.float32));bed=L['bed'];ye=int(by1+60)
R=C.copy();src=np.clip(2*SY-yy,0,SY-1);wob=(yy-SY)*.018*np.sin(yy/4.3+np.sin(xx/70)*2)
R=cv2.remap(cv2.GaussianBlur(R,(0,0),1.5),xx+wob,src.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
R=cv2.GaussianBlur(R,(0,0),5,sigmaY=2.);d=np.clip((yy-SY)/(bed-SY),0,1.6)[...,None]
deep=np.array([.22,.40,.53]);R=(R*(1-.18-.27*d)*np.array([.95,1.,1.04])+deep*(.13+.25*d)).astype(np.float32)
R=np.clip((R-.5)*1.05+.5,0,1)
# the bottom, seen through shallow water: green and dim far out, clear at the edge
und=lambda X,Y:(mix((.27,.40,.43),(.40,.47,.42),np.clip((Y-bed)/(line(X)-bed),0,1)),.80-.52*np.clip((Y-bed)/(line(X)-bed),0,1)) if Y<line(X) else ((.42,.42,.43),.30)
base=np.zeros((0,N));B=(yy>bed-30);G=np.where((yy<lx[None])[...,None],np.array([.28,.38,.39]),np.array([.36,.33,.31])).astype(np.float32)
lay(C,fill(G,B.astype(np.float32),np.zeros((H,W),np.float32),Threads([(.28,.38,.39),(.24,.34,.36),(.36,.33,.31),(.31,.29,.28)]),rng,7,50,2.,1,.1),.3)
HS=L['stones'];near=lambda X,Y,q:all(((X-a)/(rx*.86))**2+((Y-b)/(ry*.8))**2>1 for a,b,rx,ry in HS)
gx,gy,gs=L['girl']
S=ground(W,bed-20,H,rng,lambda X:bed-20,7,34,lambda q:np.clip(q*.24,3.2,5.6),lambda X,Y:und(X,Y),near);lay(C,S,.42);say('pebbles',len(S))
# water threads: close far out, single ones over the shallows
cov=(yy>=SY-1)&(yy<lx[None]-4);t=np.clip((yy-bed)/(lx[None]-bed),0,1);need=np.where(yy<bed,1.,(1-t)**1.5*.62+.05)
u0=(yy>=SY-1)&(yy<bed);C[u0]=(R*.86)[u0]
bands=np.linspace(SY,ye,6);wb=threads(R[SY:bed],22)
for i in range(5):
    a,b=bands[i],bands[i+1];mm=(cov&(yy>=a-(3 if i else 0))&(yy<b+3)).astype(np.float32);w_=3.5+.55*i;l_=30+17*i
    lay(C,fill(R,mm,np.zeros((H,W),np.float32),wb,rng,w_*1.1,l_*1.2,1.7,.26,.25,1.6,need=need,angj=.012),.26)
    lay(C,fill(R,mm,np.zeros((H,W),np.float32),wb,rng,w_,l_,2.0,.18,.42,1.8,need=need,angj=.012),.26)
say('water')
lay(C,split_line([(0,SY+1),(W,SY+1)],3.2,(.30,.28,.24),30,.1,rng),.3)
for i in range(int(W/34)):       # light on the ripples
    Y=SY+(bed-SY)*rng.uniform(.12,1.)**.8;X=rng.uniform(0,W);l=rng.uniform(26,95)*(Y-SY)/(bed-SY)+14
    lay(C,stitch(X,Y,X+l,Y+rng.normal(0,.8),3.+1.4*(Y-SY)/(bed-SY),mix((.93,.90,.82),(.70,.78,.82),rng.random()),.0,.5)[None],.25)
# the edge of the water on the beach
wet=np.clip(1-np.abs(yy-lx[None]-13)/15,0,1)[...,None];C*=(1-.34*wet).astype(np.float32)
for dy,c,w_,p_ in((1,(.93,.94,.91),3.8,.86),(-7,(.78,.85,.85),3.2,.5),(-15,(.80,.86,.86),3.,.28),(6,(.86,.88,.86),3.,.25)):
    X=-10.
    while X<W+10:
        l=rng.uniform(40,150)
        if rng.random()<p_: q=np.arange(X,X+l,5.);lay(C,split_line(np.stack([q,line(q)+dy+2.4*np.sin(q/19.+dy)+1.2*np.sin(q/7.)],1),w_*rng.uniform(.85,1.1),c,24,.45,rng),.3)
        X+=l*1.02
# ---- rings of a stone that has just gone by
for x,y,r in L['rings']:
    for f,c,z in((1.,(.96,.96,.92),[(.25,1.2),(1.35,2.6),(3.5,5.0)]),(.93,(.36,.45,.51),[(.3,2.7)]),(.66,(.93,.94,.91),[(.5,2.3),(3.6,5.6)]),(.60,(.40,.49,.55),[(.6,2.4)]),(.30,(.95,.95,.92),[(.2,2.9)])):
        if r<30 and f<.9 and f!=.66: continue
        for a0,a1 in z:
            q=np.linspace(a0,a1,20);lay(C,split_line(np.stack([x+r*f*np.cos(q),y+r*f*.25*np.sin(q)],1),4.3 if r>50 else 3.4,c,r*.45+6,.45,rng,.25),.34)
# ---- swan and its picture in the water
x,y,s,fl=L['swan'];S=swan(rng,s,4.2)
for i in range(70):
    t=rng.random();Y=y+5+t*s*560;hw=s*(330*(1-t)+60);X=x+(rng.uniform(-.75,.95)*hw if t<.42 else s*rng.uniform(400,520))*(-1 if fl else 1);l=rng.uniform(14,46)*(1.1-t*.6)
    lay(C,stitch(X-l/2,Y,X+l/2,Y,4,mix((.90,.90,.88),(.60,.68,.74),t*.75+rng.uniform(-.1,.1)),0,.4)[None],.22)
lay(C,move(S,x,y,1,fl),.35);say('swan')
# ---- reeds at the side
a,b,y,n,(h0,h1)=L['reeds']
for i in range(n*2):
    X=rng.uniform(a+30,b);lay(C,stitch(X,y+rng.uniform(-60,0),X+rng.normal(-18,16),y-rng.uniform(90,260),4.6,mix(rgb('#6f6a3c'),rgb('#a98a4e'),rng.random()),.04,.3)[None],.4)
for i in sorted(range(n),key=lambda _:rng.random()):
    X=a+(b-a)*((i+rng.uniform(.1,.9))/n);lay(C,reed(X,y+rng.uniform(-50,0),rng.uniform(h0,h1)*(.62+.38*(X-a)/(b-a)),-rng.uniform(.3,1.),rng,4.8,rng.random()<.8,3,rng.uniform(0,.18)),.45)
say('reeds')
# ---- the girl
q=np.zeros((H,W),np.uint8);cv2.fillPoly(q,[np.int32([(gx-44*gs/.5,gy+4),(gx+90*gs/.5,gy-6),(gx+330*gs/.5,gy+34*gs/.5),(gx+300*gs/.5,gy+48*gs/.5),(gx+60*gs/.5,gy+24*gs/.5),(gx-30*gs/.5,gy+14)])],1)
C*=(1-.5*cv2.GaussianBlur(q.astype(np.float32),(0,0),3)[...,None]*np.array([1,.97,.88])).astype(np.float32)
lay(C,move(girl(rng,gs,4.3),gx,gy),.45)
# ---- three stones
def slate(u,v):
    b=np.array([.27,.32,.39])+.035*np.sin(v*17+u*3+np.sin(u*5))[...,None];d=np.abs(u*.55+v*.9-.10+.07*np.sin(u*6));e=np.abs(u*.9-v*.42+.38+.05*np.sin(v*7))
    q=np.maximum(1-sm(.055,.085,d),.9*(1-sm(.015,.045,e))*(v>-.35))[...,None];return b*(1-q)+np.array([.95,.93,.87])*q
rg=np.random.default_rng(5);fel=[(rg.uniform(-.9,.9),rg.uniform(-.85,.85),rg.uniform(.05,.12),rg.uniform(.10,.17),rg.uniform(0,3)) for _ in range(20)];dots=cv2.GaussianBlur(rg.normal(0,1,(700,900)).astype(np.float32),(0,0),3.0)*9
def granite(u,v):
    h,w=u.shape;z=dots[:h,:w];b=np.where((z>.75)[...,None],np.array([.30,.27,.29]),np.where((z<-.7)[...,None],np.array([.88,.83,.78]),np.array([.69,.61,.59])))
    for a,c,r,s,t in fel:
        U=(u-a)*np.cos(t)+(v-c)*.6*np.sin(t);V=-(u-a)*np.sin(t)+(v-c)*.6*np.cos(t);b=np.where(((abs(U)<s*.62)&(abs(V)<r*.8))[...,None],np.array([.88,.66,.60]),b)
    return b
def tuff(u,v):
    z=v*.95-u*.42+.06*np.sin(u*4+1)+.03*np.sin(u*11);b=np.array([.50,.56,.50])+.03*np.sin(z*40)[...,None]
    for c,t,k in((-.62,.045,(.70,.73,.64)),(-.38,.10,(.40,.47,.44)),(-.20,.025,(.76,.78,.70)),(.02,.06,(.62,.67,.58)),(.20,.13,(.38,.46,.42)),(.36,.03,(.74,.77,.68)),(.62,.09,(.44,.51,.46))):
        q=(1-sm(t*.75,t*1.15,np.abs(z-c)))[...,None];b=b*(1-q)+np.array(k)*q
    return b
shp=[[(-1,-.05),(-.8,-.55),(-.3,-.9),(.35,-.95),(.85,-.55),(1.02,.0),(.8,.6),(.2,.92),(-.45,.88),(-.9,.5)],
     [(-.98,.1),(-.85,-.55),(-.35,-1.),(.3,-.92),(.88,-.6),(1.,.15),(.7,.8),(0,.98),(-.7,.8)],
     [(-1.02,.22),(-.86,-.42),(-.42,-.86),(.25,-.95),(.72,-.66),(1.02,-.12),(.88,.52),(.35,.9),(-.45,.92),(-.86,.70)]]
for (x,y,rx,ry),s,pt,ti in zip(HS,shp,(slate,granite,tuff),(-.10,.06,.12)):
    herostone(C,np.array(s)*[rx,ry]+[x,y],rng,pt,5.,18 if pt is granite else 38,ti)
for q in L['leaves']: lay(C,oakleaf(*q,rng),.5)
say('stones')
# ---- the words
x,y,s,al=L['title'];col=rgb('#93402a')
write(C,'Stones','YoungSerif-Regular.ttf',s,x,y,col,5.6,rng,-.42,al,edge=rgb('#6d2a1a'),maxlen=74,gloss=.6)
x,y,s,al=L['line'];write(C,'Flick it low and flat, and count the skips.' if which=='desk' else 'Flick it low and flat.',*('Vollkorn_wght.ttf',s,x,y),rgb('#2b3a52'),3.3,rng,-.2,al,wght=600,gloss=.35,track=.6)
cv2.imwrite(f'{HERE}/{which}.png',(np.clip(C,0,1)[...,::-1]*255+.5).astype(np.uint8));say('done')
