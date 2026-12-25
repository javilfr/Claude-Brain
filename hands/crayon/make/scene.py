import sys,os,time;H_=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H_)
import numpy as np,cv2,math
from press import *;from land import *;from panorama import *;from things import *
ROOT=os.path.dirname(H_)
def far(S,yh,az0,az1,x0,x1,exag=1.25,view=(46.4215,9.7455),sunat=(8,0)):
    W=x1-x0;ppd=W/(az1-az0);H=int(20*ppd*exag);H=min(H,yh-10)
    key=os.path.join(ROOT,'dem',f'pano_{az0}_{az1}_{W}_{H}.npz')
    if os.path.exists(key):p=dict(np.load(key))
    else:
        p,_=panorama(load(os.path.join(ROOT,'dem')),*view,1799,az0,az1,0,H/ppd/exag,W,H);np.savez(key,**p)
    return p,np.linspace(az0,az1,W)

SUN=sun(46.4215,9.7455,2025,10,14,7.0);FONT=os.path.join(H_,'fonts/Federo-Regular.ttf')
def cutout(w,h,draw):
    """draw(S) on nothing -> its pressures and its outline, so that it can be turned over in water"""
    A=Sheet(w,h);draw(A);B=Sheet(w,h);B.C[:]=1;draw(B);m=np.clip(1-(B.C-A.C).max(-1),0,1);return A.C,m
def reflect(S,x0,y0,C,m,base,strength=.8,wave=5,seed=3,tint=tone(sky=.6,blue=.4),line=None):
    """the cut-out turned over at its foot line `base` (row in the cut-out), broken by the small waves, paler, on S at (x0,y0+base)"""
    h,w=m.shape;n=base;Y,X=np.mgrid[0:n,0:w].astype(np.float32);t=Y/n;ph=2*math.pi*Y/(13+16*t)+3*noise(n,w,(30,120),seed)
    sx=X+wave*np.sin(ph)*(.4+t);sy=base-1-Y*1.02+3*np.sin(ph+1);R=np.dstack([cv2.remap(C[...,i],sx.astype(np.float32),sy.astype(np.float32),1) for i in range(6)]);a=cv2.remap(m,sx.astype(np.float32),sy.astype(np.float32),1)
    if line:a=a*(y0+base+Y<np.float32([line(x0+q) for q in range(w)])[None]-6)
    a=a*strength*(1-.45*t)*np.clip(1.15+.7*np.sin(ph*1.0+.6)-.55*t,0,1);k=a[...,None];T=np.where(k>1e-3,R/np.maximum(cv2.remap(m,sx.astype(np.float32),sy.astype(np.float32),1)[...,None],.05),0)
    S.lay((x0,y0+base,a),np.clip(T*.8+.22*tint,0,1).astype(np.float32))
def sky(S,yh,seed=11):
    """sky at one hour: more grains high up, fewer towards the ridges, long loose strokes of the crayon's side, nowhere even"""
    h,w=yh,S.w;Y,X=np.mgrid[0:h,0:w].astype(np.float32);an=-.42+.22*noise(h,w,420,seed);st=lic(np.cos(an),np.sin(an),60,seed+1,3.4);t=Y/h
    n=noise(h,w,(120,330),seed+2,3);c=.90-.50*t**1.2+.055*st+.05*n
    T=np.zeros((h,w,6),np.float32);T[...,2]=np.clip(c,.05,1);T[...,3]=np.clip(.30-.75*t+.05*st+.04*n,0,1);T[...,0]=np.clip((t-.55)*.34,0,.16);S.C[:h]=T
def headland(S,yb,x0,x1,seed,house_at,hw,trees_,lift=40,behind=26):
    """a tongue of land with its wood, house and shore, foot at yb. trees_ = list of (kind, x, height)"""
    r=np.random.default_rng(seed);n=60;xs=np.linspace(x0,x1,n);t=(xs-xs[0])/(xs[-1]-xs[0]);
    top=yb-lift*np.clip(t*2.2,0,1)**.8*(1+.18*np.interp(xs,np.linspace(x0,x1,12),r.normal(0,1,12)))-3;g=lambda x:float(np.interp(x,xs,top))
    K=dict(l=larch,a=arve,s=spruce,b=birch)
    lo=x0+.16*(x1-x0)
    for i in range(behind):                                    # wood further off
        x=r.uniform(lo,x1+30);K['laslaa'[r.integers(0,6)]](S,x,g(x)+2,r.uniform(80,150),seed*100+i,haze=.30)
    S.lay(np.concatenate([np.stack([xs,top],1),[[x1+5,yb+2],[x0,yb+2]]]).astype(np.float32),tone(gold=.75,rust=.20,blue=.16))
    if house_at: house(S,house_at,g(house_at+hw*.4)+7,hw,3)
    for i,(k,x,h) in enumerate(sorted(trees_,key=lambda q:q[2]*0+q[1]*0-q[2])):
        y=g(x)+r.uniform(3,14);S.line([[x-h*.10,y+1],[x+h*.30,y+4]],5,tone(blue=.55,gold=.6,key=.2),1,mid=7);K[k](S,x,y,h,seed*50+i)
    for i in range(int((x1-x0)*.55)):                          # grass
        x=r.uniform(x0+15,x1);y=r.uniform(g(x)+2,yb-1);l=r.uniform(4,10);S.line([[x,y],[x+r.uniform(-1,3),y-l]],1.6,[tone(gold=1,rust=.35),tone(gold=.7),tone(gold=.8,blue=.55),tone(gold=1,rust=.7,blue=.2)][r.integers(0,4)],.5)
    for i in range(int((x1-x0)*.16)):                          # stones along the water
        x=x0+(x1-x0)*r.random();w=r.uniform(4,13);S.lay(curve(np.float32([[x-w,yb+1],[x-w*.7,yb-w*.45],[x,yb-w*r.uniform(.5,.75)],[x+w*.8,yb-w*.35],[x+w,yb+1]]),4),[tone(grey=.35),tone(grey=.6,blue=.2),tone(grey=.5,sky=.3,gold=.2)][r.integers(0,3)]);S.line([[x,yb-w*.2],[x+w*.9,yb]],1.8,tone(blue=.6,key=.5,grey=.5))
    S.line(np.stack([xs,np.full(n,yb+.5)],1),2.2,tone(key=.8,blue=.8,gold=.4),2.2,wob=.5)
def bed(w,h,line,seed,y0,size=(9,30),dens=1.0,keep=()):
    """the beach and the bottom of the lake as one ground of gravel, seen flatter and smaller further off -> Sheet. line(x) = where the water ends. keep = (x,y,rx,ry) places left quiet"""
    S=Sheet(w,h,seed);r=np.random.default_rng(seed);t=np.clip((np.arange(h)-y0)/(h-y0),0,1)[:,None]
    n=noise(h,w,(26,120),seed,4);S.C[:]=tone(gold=.27,grey=.42,rust=.05)+.12*n[...,None]*tone(grey=1,gold=.6)
    for i in range(int(w*(h-y0)/420)):                         # grit
        y=r.uniform(y0,h);x=r.uniform(0,w);q=(y-y0)/(h-y0);s=r.uniform(1.0,2.6)*(.6+.7*q);S.lay(np.float32([[x-s*1.4,y],[x-s*.2,y-s*.8],[x+s*1.3,y-s*.1],[x+s*.2,y+s*.7]]),[tone(grey=.8,blue=.3,key=.25),tone(grey=.12),tone(rust=.5,gold=.4,grey=.3),tone(grey=.6,blue=.5)][r.integers(0,4)])
    L=[];area=0;tgt=dens*.95*w*(h-y0)
    while area<tgt:
        y=h+20-(h+20-y0)*r.random();q=np.clip((y-y0)/(h-y0),0,1);s=(size[0]+(size[1]-size[0])*q)*np.clip(r.lognormal(-.35,.48),.32,1.9);x=r.uniform(-20,w+20)
        dl=y-line(x);want=1. if dl<34 else np.clip(1.05-dl/420+.55*n[min(h-1,int(max(0,y))),int(np.clip(x,0,w-1))],.18,1)
        area+=s*s*2.2
        if r.random()>want:continue
        if any(((x-a)/c)**2+((y-b)/d)**2<1 for a,b,c,d in keep) and s>11:continue
        L.append((y,x,s,q))
    kinds=['gneiss','gneiss','granite','slate','marble','gneiss','serpentine','radiolarite','ochre','slate','granite'];S.keep=L
    for i,(y,x,s,q) in enumerate(sorted(L)):
        rock(S,x,y,s,s*r.uniform(.50,.80)*(.62+.34*q),kinds[r.integers(0,len(kinds))],int(seed*1000+i),r.normal(0,.22),ang=r.uniform(2,3.3))
    return S
def shallows(S,B,y0,line,seed=4,strength=.9):
    """lay the bottom B under the water of S from y0 to the edge line(x): it shows more the steeper one looks in, bent by the waves, with the net of light on it"""
    h,w=S.h,S.w;Y,X=np.mgrid[y0:h,0:w].astype(np.float32);ln=np.float32([line(x) for x in range(w)])[None];d=ln-Y;t=np.clip(1-d/(ln-y0),0,1)
    pw=2*math.pi*Y/(26+22*t)+3*noise(h-y0,w,(40,180),seed,2)
    sx=X+(1.5+6*(1-t))*np.sin(pw);sy=Y+(1+4*(1-t))*np.sin(pw*.7+1)
    b=np.dstack([cv2.remap(B.C[...,i],sx.astype(np.float32),sy.astype(np.float32),1) for i in range(6)])
    u,v=noise(h-y0,w,(17,46),seed+3,2),noise(h-y0,w,(17,46),seed+4,2);net=np.clip(1-np.minimum(np.abs(u),np.abs(v))*9*(.6+.8*(1-t)),0,1)*np.clip(d/60,0,1)
    b=b*np.float32([.62,1,1,1,.72,1]);b=b*(1-.62*net[...,None]);b=np.maximum(b*(.90-.2*(1-t))[...,None],0)+(.30+.32*(1-t))[...,None]*tone(sky=1,blue=.42)
    a=np.clip((t-.10)/.62,0,1);a=a*a*(3-2*a)*strength;a=np.clip(a+.13*np.sin(pw*1.0)*a*(1-a)*4,0,1)[...,None];R=S.C[y0:h];wat=(d>0)[...,None];wet=np.clip(1-(-d)/46,0,1)[...,None]
    dry=B.C[y0:h]*(1+.25*wet)+wet*tone(blue=.24,key=.06);R[:]=np.where(wat,R*(1-a)+a*np.clip(b,0,1),np.clip(dry,0,1))
    xs=np.arange(-5,w+6,9);p=np.stack([xs,[line(np.clip(x,0,w-1)) for x in xs]],1).astype(np.float32);r=np.random.default_rng(seed)
    S.lay(np.concatenate([p+[0,1],(p+[0,1]+np.stack([0*xs,3+4*np.interp(xs,np.linspace(0,w,30),r.random(30))],1))[::-1]]).astype(np.float32),tone(blue=.7,key=.55),True)
    S.lay(np.concatenate([p-np.stack([0*xs,1.6+6*np.interp(xs,np.linspace(0,w,46),r.random(46)**1.8)],1),p[::-1]]).astype(np.float32),tone(gold=.03))
    for k,off in((1,26),(2,60),(3,104)):
        for x in range(0,w,130):
            if r.random()<.62:
                x1=x+r.uniform(0,60);xx=np.linspace(x1,x1+r.uniform(70,190),9);S.line(np.stack([xx,[line(np.clip(q,0,w-1))-off+r.normal(0,1.2)+5*math.sin(q/60+k) for q in xx]],1),.8,tone(sky=.10),.6,mid=r.uniform(2.5,4.5))
def rings(S,x,y,rx,n=3):
    """rings where a stone has touched the water"""
    for i in range(n):
        q=rx*(1-.36*i);a=np.linspace(0,2*math.pi,40);p=np.stack([x+q*np.cos(a),y+q*.17*np.sin(a)],1)
        for b,e,t,w in((2,19,tone(sky=.05),4.6),(21,38,tone(sky=.12),2.6),(22,37,tone(blue=1,sky=.6,key=.35),2.6)):S.line(p[b:e]+[0,(3.4 if t[3]>.5 else 0)*min(1,rx/60)],.6,t,.6,mid=w*(1-.2*i)*min(1.2,.5+rx/90))
def snake(S,x0,x1,y,R,seed):
    """the Maloja snake: the long low roll of cloud that creeps out of the pass along the foot of the mountains on autumn mornings, thin at its head (x0)"""
    r=np.random.default_rng(seed);sp=[];x=x0
    while x<x1:
        t=(x-x0)/(x1-x0);q=R*(.16+.84*min(1,t*1.5)**.75)*r.uniform(.72,1.12);sp.append((x,y-q*.32-14*math.sin(t*7+1)*t**.4-24*t,q));x+=q*.55
    cloud(S,sp,seed=seed,flat=y+10,depth=2,low=.62,sun=(-.62,.70,.33))
def mist(S,x0,x1,y,h):
    """breath of the water at the foot of a far shore"""
    n=noise(h,x1-x0,(12,120),5,2);t=np.linspace(0,1,h)[:,None];x=np.linspace(0,1,x1-x0)[None];S.lay((x0,y-h,(np.clip(t*.75+.22*n*t,0,.7)*np.clip((1-x)*5,0,1)).astype(np.float32)),tone(sky=.42,gold=.05))
def phone():
    t0=time.time();W,H=1170,2532;yh=1180;yb=yh+8;S=Sheet(W,H,1);line=lambda x:1962+34*math.sin(x/250+.6)+13*math.sin(x/83+2)-40*(x/W)
    sky(S,yh)
    cloud(S,[(560,880,40),(660,850,70),(770,820,100),(900,800,120),(1040,790,140),(1170,800,150),(1230,830,150)],seed=6,flat=985)
    p,az=far(S,yh,184,230,0,W);range_(S,p,az,0,yb-1,SUN,haze=10500)
    snake(S,205,W+60,960,58,21);mist(S,0,640,yb-1,46)
    headland(S,yb,560,W+10,5,720,225,[('l',985,290),('a',1050,235),('s',1112,280),('l',1165,250),('a',690,150),('b',655,86),('l',955,205),('b',1015,100),('b',1130,90)])
    print('land',time.time()-t0)
    mirror(S,yb,2100)
    B=bed(W,H,line,7,1600,keep=[(215,2270,190,130),(590,2375,200,130),(955,2265,190,130)]);shallows(S,B,1640,line);print('bed',time.time()-t0)
    return S,line,t0
def finish(S,line,t0,name):
    cv2.imwrite(os.path.join(ROOT,name),S.pull(quiet=S.quiet)[...,::-1]);print(name,round(time.time()-t0,1),'s')
def spit(S,pts,seed,yb):
    """a low bar of gravel in the lake: outline pts, small stones on it"""
    r=np.random.default_rng(seed);o=curve(np.float32(pts),8,True);S.lay(o+[4,9],tone(blue=.8,gold=.5,key=.45,sky=.4),True);S.lay(o,tone(gold=.34,grey=.42,rust=.05));x0,y0=o.min(0);x1,y1=o.max(0);c=o.astype(np.float32).reshape(-1,1,2);L=[]
    for i in range(int((x1-x0)*(y1-y0)/75)):
        x,y=r.uniform(x0,x1),r.uniform(y0,y1)
        if cv2.pointPolygonTest(c,(float(x),float(y)),False)>=0:L.append((y,x))
    for i,(y,x) in enumerate(sorted(L)):s=r.uniform(5,14);rock(S,x,y,s,s*.52,['gneiss','granite','slate','marble','gneiss','serpentine','radiolarite'][r.integers(0,7)],seed*999+i,r.normal(0,.15),ang=r.uniform(2,3))
def needles(S,line,n,seed):
    """gold needles the larch has let fall: on the beach and, a few, on the water"""
    r=np.random.default_rng(seed)
    for i in range(n*5):
        x=r.uniform(0,S.w);l=line(x);y=r.uniform(l+20,S.h);q=(y-l)/(S.h-l);a=r.uniform(-.9,.9);d=np.float32([math.cos(a),math.sin(a)*.6])*r.uniform(5,9)*(.6+.7*q);S.line([[x,y],[x+d[0],y+d[1]]],1.7,tone(gold=1,rust=r.uniform(.05,.5)),1)
    for i in range(n):
        x=r.uniform(S.w*.3,S.w);y=line(x)-r.uniform(20,300)**1.0;a=r.uniform(-.3,.3);S.line([[x,y],[x+math.cos(a)*9,y+math.sin(a)*3]],1.6,tone(gold=1,rust=.2),1)
def pile(S,x,y,s,seed):
    """the flat stones somebody has gathered for throwing, one on the other"""
    r=np.random.default_rng(seed);k=['slate','marble','radiolarite','granite','marble']
    for i in range(5):q=s*(1.9-.24*i);rock(S,x+r.normal(0,s*.14),y-i*s*.62,q,s*.44,k[i],seed+i,r.normal(0,.06),shadow=i==0)
def fence(S,x0,x1,y,seed):
    """larch posts and two rails, none quite straight"""
    r=np.random.default_rng(seed);xs=np.arange(x0,x1,30)+r.normal(0,3,len(np.arange(x0,x1,30)));t=[y-19+r.normal(0,1.5) for _ in xs]
    for i,x in enumerate(xs):S.line([[x,y+2],[x+r.normal(0,1.5),t[i]]],3.6,tone(grey=.7,rust=.4,key=.6),3)
    for d in(4,11):
        for i in range(len(xs)-1):S.line([[xs[i]-3,t[i]+d+r.normal(0,1)],[xs[i+1]+3,t[i+1]+d+r.normal(0,1)]],2.4,tone(grey=.55,gold=.3,key=.25),2)
def phone_front(S,line,yb0=1188):
    for x,y,q in((600,1500,92),(772,1424,62),(892,1374,42),(975,1340,28),(1034,1317,18)):rings(S,x,y,q)
    needles(S,line,40,9);C,m=cutout(330,320,lambda A:person(A,165,310,306));spitp=[(-30,1606),(80,1590),(200,1596),(300,1608),(356,1626),(300,1647),(190,1660),(60,1671),(-30,1676)]
    reflect(S,60,1648-310,C,m,310,.8,line=line);spit(S,spitp,5,0);pile(S,66,1612,17,3);fence(S,968,1168,1174,4);person(S,225,1636,306)
    C,m=cutout(300,140,lambda A:goosander(A,150,100,215,True));reflect(S,740,1715-100,C,m,100,.85,4);S.lay((740,1615,m),C*0+np.where(m[...,None]>.02,C/np.maximum(m[...,None],.02),0))
    for s in(-1,1):S.line([[890+s*70,1722],[890+s*130,1732],[890+s*190,1746]],1,tone(sky=.05),.6,mid=4)
    rock(S,215,2262,168,104,'serpentine',1,.10);rock(S,590,2380,172,116,'radiolarite',STONE2,-.16,ang=2.6);rock(S,955,2258,158,112,'granite',3,.12,ang=2.3)
    larch_branch(S,[(1200,520),(1060,566),(900,560),(770,592),(690,640)],size=1.0,tw=8,w=17)
    C,m=cutout(260,80,lambda A:boat(A,30,50,185));reflect(S,600,1236-50,C,m,50,.7,3);boat(S,630,1236,185)
    ink=tone(blue=1.35,key=.86);letters(S,'Stones',84,372,372,FONT,ink,4,.28);letters(S,'Flick low and flat, and let it spin.',90,478,66,FONT,ink,.25,.06);S.quiet=[(60,400,1160,520)]
def desk():
    """the same morning, the same shore, a wider look: Margna on the left, the pass and its cloud on the right"""
    t0=time.time();W,H=2880,1800;yh=905;yb=yh+9;S=Sheet(W,H,2);line=lambda x:1455+30*math.sin(x/420+.4)+14*math.sin(x/137+2)-85*(x/W)**2
    sky(S,yh,12)
    cloud(S,[(1560,745,36),(1680,725,55),(1820,705,75),(1960,700,85),(2110,705,90),(2270,700,100),(2440,690,120),(2610,670,150),(2780,640,185),(2940,640,190)],seed=8,flat=800)
    p,az=far(S,yh,181,249,0,W,1.08);range_(S,p,az,0,yb-1,SUN,haze=10500)
    snake(S,620,W+70,742,66,23);mist(S,0,1900,yb-1,50)
    headland(S,yb,1690,W+10,6,1960,300,[('b',1850,110),('a',1915,215),('l',2315,330),('a',2425,270),('s',2505,330),('l',2580,300),('b',2370,120),('b',2470,110),('l',2690,265),('a',2760,300),('s',2835,260),('l',2885,320),('b',2720,120),('b',2640,95)],lift=52,behind=44)
    mirror(S,yb,1560);keep=[(1110,1658,200,125),(1530,1604,190,125),(1945,1655,200,125)]
    B=bed(W,H,line,9,1200,size=(9,29),keep=keep);shallows(S,B,1215,line)
    for x,y,q in((1010,1170,104),(1235,1092,70),(1420,1040,48),(1565,1003,33),(1672,980,22)):rings(S,x,y,q)
    needles(S,line,70,9);C,m=cutout(420,400,lambda A:person(A,205,385,372));o=[(-40,1262),(120,1248),(330,1240),(560,1256),(760,1282),(835,1306),(770,1328),(560,1340),(320,1352),(120,1348),(-40,1356)]
    reflect(S,425,1322-385,C,m,385,.8,line=line);spit(S,o,6,0);pile(S,425,1276,21,3);fence(S,2310,2870,yb-14,4);person(S,630,1306,372)
    C,m=cutout(360,170,lambda A:goosander(A,180,125,260,True));reflect(S,1990,1290-125,C,m,125,.85,4);S.lay((1990,1165,m),np.where(m[...,None]>.02,C/np.maximum(m[...,None],.02),0).astype(np.float32))
    for s in(-1,1):S.line([[2170+s*90,1299],[2170+s*160,1310],[2170+s*240,1326]],1,tone(sky=.05),.6,mid=4)
    rock(S,1110,1652,176,108,'serpentine',1,.10);rock(S,1530,1600,170,114,'radiolarite',STONE2,-.16,ang=2.6);rock(S,1945,1650,166,116,'granite',3,.12,ang=2.3)
    larch_branch(S,[(-30,40),(110,96),(240,100),(370,128),(450,170)],size=1.2,tw=7,w=20,seed=6,cones=4)
    C,m=cutout(340,100,lambda A:boat(A,40,62,240));reflect(S,1700,975-62,C,m,62,.7,3);boat(S,1740,975,240)
    ink=tone(blue=1.35,key=.86);letters(S,'Stones',1560,372,400,FONT,ink,4,.28);letters(S,'Flick low and flat, and let it spin.',1568,478,70,FONT,ink,.25,.06);S.quiet=[(1540,403,2600,523)]
    return S,line,t0
STONE2=4
if __name__=='__main__':
    if 'phone' in sys.argv:
        S,line,t0=phone();phone_front(S,line);finish(S,line,t0,'phone.png')
    if 'desk' in sys.argv:finish(*desk(),'desk.png')
