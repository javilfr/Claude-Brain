"""lake.py: python3 lake.py phone|desk out.png [saved.npz]. The two compositions of Buttermere, one October afternoon; the second does not stretch the first, it stands elsewhere."""
import sys,time; from life import *; from stones3 import three
which,out=sys.argv[1:3]; CK=sys.argv[3] if len(sys.argv)>3 else ''; T0=time.time(); C0=time.process_time()
tick=lambda n:print(f'{n} {time.time()-T0:.0f}s, computing {time.process_time()-C0:.0f}s',flush=True)
CC=[(.60,.68,.79),(.70,.75,.82),(.81,.82,.84),(.91,.89,.86),(.97,.94,.88),(.995,.975,.93)]
PH=dict(W=1170,H=2532,YS=1186,
 sky=[(0,(.20,.42,.70)),(420,(.32,.55,.79)),(800,(.56,.73,.86)),(1186,(.86,.87,.80))],cloud=[([[1.55,0,-330],[0,1.2,520]],None)],fade=(830,1010),
 fell=(-318,1.55,2.12),ridge=[(220,1200),(250,985),(318,930),(352,946),(398,902),(436,922),(470,896),(505,918),(560,890),(640,960),(680,1200)],
 bank=(250,900,46),house=(500,58),
 trees=[('pineB',806,1178,272,10,1.,.72),('pineB',900,1176,250,1,.85,.9),('larchA',1010,1176,250,2,.82,.92),('pineD',1128,1180,318,3,.95,.92),('birchA',838,1186,192,5,1,.92),('pineC',985,1190,292,6,1.05,.92),('larchB',1082,1192,205,7,1,.92),('oakA',905,1194,122,8,1.08,.92),('oakA',706,1190,92,11,1.,.95),('birchA',1158,1196,182,9,1,.92)],
 wood=(660,1170,46,20),shore=([0,150,330,480,620,780,960,1170],[1712,1722,1790,1890,1985,2050,2095,2125]),deep=470,band=350,size=(1700,800,7,22),bsize=(1500,650,7,15),near=7,n=6600,yb=2120,
 stones=[(200,2296,322),(588,2368,318),(972,2312,316)],bird=(585,1772,250),rings=((560,1600,74),(752,1492,52),(890,1420,36),(990,1374,24)),fly=(1046,1344),woman=(384,1846,.43),
 reeds=(1010,1185,lambda x:2010-(1170-x)*.18,520,30),title=(585,392,154,22),line=(585,502,41,5.2))
DE=dict(W=2880,H=1800,YS=800,
 sky=[(0,(.21,.44,.72)),(260,(.36,.59,.81)),(520,(.60,.76,.87)),(800,(.87,.88,.81))],cloud=[([[1.55,0,-230],[0,1.05,10]],(330,270,420,250)),([[1.95,0,650],[0,1.35,28]],(2270,320,520,300))],fade=(480,640),
 fell=(-60,2.75,2.28),ridge=[(1040,810),(1080,650),(1150,560),(1200,578),(1262,520),(1330,548),(1378,505),(1440,532),(1500,498),(1620,560),(1700,810)],
 bank=(1000,2050,58),house=(1500,84),
 trees=[('pineB',2010,790,390,1,.95,.8),('pineD',2170,792,400,2,.85,.92),('larchA',2300,794,380,3,.85,.95),('oakA',2420,794,300,4,.85,.95),('pineC',2560,796,430,5,.95,.92),('pineD',2800,796,470,6,.9,.95),('birchA',2090,804,290,7,1,.92),('larchB',2330,806,300,8,1,.92),('oakA',2200,808,170,9,1.05,1.),('birchA',2490,808,270,10,1.02,.95),('oakA',2690,810,230,11,1.05,1.),('larchB',2850,812,330,12,1.,.9),('oakA',1915,806,120,13,1.,1.)],
 wood=(1860,2880,90,28),shore=([0,300,560,760,1000,1300,1700,2200,2880],[1052,1070,1150,1262,1345,1400,1446,1500,1590]),deep=420,band=330,size=(1040,760,9,24),bsize=(940,600,8,17),near=8,n=10500,yb=1580,
 stones=[(300,1590,430),(790,1650,420),(1280,1600,424)],bird=(1560,1205,300),rings=((1000,1110,92),(1300,1010,66),(1530,944,46),(1700,900,32)),fly=(1800,872),woman=(700,1318,.60),
 reeds=(2490,2830,lambda x:1445-(2830-x)*.06,640,52),title=(1180,276,142,20.5),line=(1180,374,39,5.2))
o=dict(phone=PH,desk=DE)[which]; W,H,YS=o['W'],o['H'],o['YS']; cv=Canvas(W,H)
if CK and os.path.exists(CK): z=np.load(CK); cv.c[:]=z['c'];cv.h[:]=z['h']
else:
    sky(cv,YS,o['sky'])
    for k,(A,E) in enumerate(o['cloud']): # E: an ellipse (x,y,rx,ry) in which this one cloud may stand
        lim=None
        if E: yy,xx=np.mgrid[0:H,0:W]; lim=np.clip((1-((xx-E[0])/E[2])**2-((yy-E[1])/E[3])**2+.12*noise(H,W,40,k+7))*6,0,1).astype(np.float32)
        clouds(cv,load('src/cloudA.jpg')[60:480],A,CC,fade=o['fade'],seed=1+k,lim=lim)
    tick('sky'); X0,sx,sy=o['fell']; fells(cv,X0,YS,sx,sy,YS,ridge=o['ridge']); bank(cv,YS,o['bank'][0],o['bank'][1],3,o['bank'][2]); hx,hs=o['house']; cottage(cv,hx,YS-5,hs); tick('fells')
    for n,x,y,h_,sd,dim,sq in o['trees']: tree(cv,n,x,y,h_,seed=sd,dim=dim,squash=sq)
    a,b,n,s=o['wood']
    for k in range(n): puff(cv,a+(b-a)*cv.r.power(1.3),YS+8+cv.r.normal(0,2),cv.r.uniform(.4,1)*s,np.array([(.62,.36,.16),(.45,.40,.16),(.30,.31,.17),(.76,.52,.20)][cv.r.integers(4)]),cv.r)
    smoke(cv,hx+hs*1.97,YS-5-hs*2,hs); tick('wood')
    if CK: np.savez(CK,c=cv.c,h=cv.h)
cv.r=r=np.random.default_rng(77); xs=np.arange(W); shore=np.interp(xs,*o['shore']); shore=(cv2.GaussianBlur(shore.astype(np.float32)[None],(0,0),22)[0]+4*noise(1,W,25,2)[0]+2*noise(1,W,6,3)[0]).astype(np.float32)
M,m,dep=water(cv,YS,shore,deep=o['deep']); Y,X=np.mgrid[0:H,0:W].astype(np.float32); at=lambda x:float(shore[int(np.clip(x,0,W-1))])
# the bed of the shallows, seen through more and more water
d=dep[...,None]; c1,c2,c3=[np.array(c,np.float32) for c in ((.60,.53,.34),(.36,.44,.33),(.14,.30,.36))]; B=np.where(d<.45,c1+(c2-c1)*d/.45,c2+(c3-c2)*(d-.45)/.55).astype(np.float32)
region(cv,B,((m>.5)&(dep<.93+.05*noise(H,W,30,4))).astype(np.float32),(18,9),ratio=3,theta=0,trust=0,err=(0,0),dry=(.3,.5),thr=.3,seed=9,clip=cv2.GaussianBlur(m,(0,0),.7)*np.clip((1-dep)*2.6,0,1))
bd=o['band']; a,b,c,e=o['bsize']; y0,y1=int(shore.min()),int(shore.max())
pebbles(cv,lambda x,y:0<=x<W and at(x)-min(bd,.72*(at(x)-YS))<y<at(x)+2,lambda x,y:c+e*np.clip((y-a)/b,0,1),5,under=lambda x,y:float(np.clip(.22+.78*(at(x)-y)/min(bd,.72*(at(x)-YS)),0,1)),dens=.75,yr=(y0-bd,y1+5)); tick('bed')
ripples(cv,M,m,YS,o['yb'],1.8,o['near'],o['n'],1,dy=.045,keep=np.clip(1.25*(dep-.12),0,1)**1.25+(Y<YS+(y0-YS)*.56)*.5)
for k in range(int(W*.055)): x=r.uniform(-20,o['wood'][0]+60); y=YS+12+r.normal(0,1)*6+(k%3)*9; l=r.uniform(40,170); lay(cv,[(x-l/2,y),(x,y+r.normal(0,1)),(x+l/2,y)],r.uniform(1.2,3),np.array([(.70,.82,.90),(.52,.68,.82),(.76,.84,.88)][r.integers(3)]),dry=.6,op=.7,clip=m)
for k in range(int(W*.055)):
    x=r.uniform(0,W); q=r.uniform(.08,.9); y=at(x)-q*o['deep']*.9; l=r.uniform(30,120)*(.5+q*.6); lay(cv,[(x-l/2,y+1),(x-l*.1,y-1.5),(x+l*.2,y+1),(x+l/2,y+2)],r.uniform(1.4,3.2),np.array([(.72,.83,.87),(.55,.71,.80),(.84,.87,.82)][r.integers(3)]),dry=.6,op=.65,clip=m)
tick('water')
# the beach
land=(Y>=shore[None,:]-1).astype(np.float32); wet=np.clip((Y-shore[None,:])/46,0,1)[...,None]; G=(np.array((.33,.29,.28),np.float32)*(.62+.38*wet)).astype(np.float32)
region(cv,G,land,(20,9),ratio=2.5,theta=.2,trust=0,err=(0,0),dry=(0,.4),seed=12,jit=.06,clip=cv2.GaussianBlur(land,(0,0),.7))
ST=o['stones']; a1,b1,c1_,e1=o['size']
av=lambda x,y,a:any(((x-sx)/(sw*.50+a*.1))**2+((y-sy-8)/(sw*.29+a*.1))**2<1 for sx,sy,sw in ST)
pebbles(cv,lambda x,y:-10<=x<W+10 and y>at(x)+4,lambda x,y:c1_+e1*np.clip((y-a1)/b1,0,1)**1.1,7,avoid=av,yr=(y0-10,H+30)); tick('beach')
for off,c,w,dr in ((7,(.20,.20,.22),4.5,.3),(-1,(.93,.94,.90),2.4,.5)): # a dark wet lip, a white edge that comes and goes
    x=-20
    while x<W:
        l=r.uniform(50,170); u=np.linspace(x,x+l,7)
        if off>0 or r.random()<.62: lay(cv,np.stack([u,np.interp(u,xs,shore)+off+2*np.sin(u/19)],1),np.sin(np.linspace(.2,2.95,7))*w*r.uniform(.5,1.2),c,dry=dr,op=.85 if off<0 else .6)
        x+=l*r.uniform(.8,1.1)
three(cv,ST); tick('stones')
goosander(cv,*o['bird'])
for x,y,a in o['rings']: rings(cv,x,y,a,seed=x)
fx,fy=o['fly']; k=1.5; lay(cv,[(fx-7*k,fy+1.5*k),(fx+7*k,fy-1.5*k)],4.6*k,(.16,.17,.22)); lay(cv,[(fx-6*k,fy-.5*k),(fx+6*k,fy-3.5*k)],1.4*k,(.85,.87,.88))
woman(cv,*o['woman']); reeds(cv,*o['reeds'],seed=5); tick('life')
x,y,xh,hw=o['title']; w=width('Stones',.085); write(cv,'Stones',x-w*xh/2,y,xh,hw,(.98,.95,.87),track=.085,dry=.22)
t='Throw it low, flat and fast.'; x,y,xh,hw=o['line']; write(cv,t,x-width(t,.07)*xh/2,y,xh,hw,(.98,.95,.87),track=.07,thin=.5)
Image.fromarray(finish(cv)).save(out); tick('done')
