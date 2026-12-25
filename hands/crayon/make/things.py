"""Things drawn on the stones, each one from its own way of growing or of being built: trees, house, person, bird, stones, branch, boat, letters.
All take a Sheet S, a place and a size, and a seed; no two seeds give the same thing. Light comes from the left."""
import numpy as np, cv2, math
from press import *
def _r(seed): return np.random.default_rng(seed)
def larch(S,x,y,h,seed,haze=0,lean=0):
    """larch in October: straight stem, uneven tiers, limbs that sag and lift at the tip, twigs hanging from them like fringe"""
    r=_r(seed);z=lambda **k:tone(**k)*(1-haze)+haze*tone(sky=.5,grey=.1);k=h/200
    top=np.float32([x+lean*h,y-h]);stem=curve([[x,y],[x+lean*h*.3+r.normal(0,h*.006),y-h*.45],top],10)
    S.line(stem,.036*h,z(rust=.55,grey=.6,key=.75),.004*h)
    at=lambda t:stem[min(len(stem)-1,int(t*(len(stem)-1)))]
    hp=r.uniform(.24,.33);full=r.uniform(.17,.24)*h;n=int(h/5.5);gap=r.uniform(.3,.8)
    L=[]
    for i in range(n):
        t=.14+.85*(i/n)+r.normal(0,.008);s=1 if (i+r.integers(0,2))%2 else -1
        prof=min(1,(1-t)/(1-hp))**.80*min(1,(t-.05)/(hp-.05));ln=full*prof*r.uniform(.62,1.22)+h*.012
        if r.random()<.10:ln*=.55
        L.append((r.random(),t,s,ln))
    for _,t,s,ln in sorted(L):
        a=at(t);sag=r.uniform(.10,.38)*(1-t*.8);p=curve([a,a+[s*ln*.5,ln*sag*.8],a+[s*ln,ln*sag*.62-ln*.10*t]],6)
        S.line(p,1.7*k,z(rust=.5,key=.7),.5*k)
        m=max(5,int(ln/(1.45*max(.7,k**.5))))
        for j in range(m):
            q=p[int(r.uniform(.12,1)*(len(p)-1))]+r.normal(0,1.6*k,2);side=(q[0]-x)/(full+1);u=r.random()
            ligh=-side*.75+r.normal(0,.38)+(.25*(t-.5))
            c=z(gold=.62,rust=.02) if ligh>.75 else z(gold=.98,rust=.05) if ligh>.10 else z(gold=1,rust=.36) if ligh>-.40 else z(gold=1,rust=.58,blue=.28)
            l2=r.uniform(5,13)*k*(1.2-.4*t);w=r.uniform(1.7,3.3)*max(k,.6)
            S.line([q+[0,-1.5*k],q+[r.normal(0,1.2)*k+s*k,l2*.5],q+[r.normal(0,1.6)*k+s*1.6*k,l2]],w*.7,c,.4,mid=w)
    S.line([top+[0,h*.03],top+[r.normal(0,1),-h*.012]],2*k,z(gold=1,rust=.3),.6*k)
def arve(S,x,y,h,seed,haze=0):
    """Swiss stone pine: thick stem, dense blunt crown of tufts that stand upright like candles, dark, lit from the left"""
    r=_r(seed);z=lambda **k:tone(**k)*(1-haze)+haze*tone(sky=.5,grey=.1);k=h/200
    S.line(curve([[x-h*.004,y],[x+r.normal(0,.01)*h,y-h*.4],[x,y-h*.9]],8),.055*h,z(rust=.5,grey=.7,key=.72),.01*h)
    W=r.uniform(.17,.225)*h;lob=[(r.uniform(-.25,.25),r.uniform(.0,1)) for _ in range(5)];Q=[]
    for i in range(int(330*max(.45,k))):
        t=r.beta(1.15,1.05)*.86+.13;prof=(math.sin(math.pi*min(1,(t-.06)/.98)**.72)**.55)*(1-.30*t);prof*=.82+.18*math.sin(t*23+seed)
        u=r.uniform(-1,1);Q.append((u,t,prof))
    Q.sort(key=lambda q:-q[1]*0+abs(q[0])*-.4+r.random()*.5-q[1]*.6)
    for u,t,prof in Q:
        a=np.float32([x+u*W*prof,y-t*h]);li=-u*.8+.45*(t-.5)+r.normal(0,.36)
        c=z(gold=.85,blue=.42,sky=.2) if li>.72 else z(gold=.82,blue=.78,key=.06) if li>.15 else z(gold=.6,blue=.95,key=.42) if li>-.45 else z(gold=.4,blue=1,key=.74)
        n=r.integers(3,6)
        for j in range(n):
            an=-math.pi/2+(j-(n-1)/2)*.33+u*.38+r.normal(0,.1);ln=r.uniform(6,12)*k
            S.line([a,a+[math.cos(an)*ln*.55,math.sin(an)*ln*.55],a+[math.cos(an)*ln*.95+u*k,math.sin(an)*ln-1*k]],3.2*k,c,.8*k,mid=3.0*k)
def spruce(S,x,y,h,seed,haze=0):
    """spruce: a spire of close tiers, boughs hang steeply, tips turned up; blue green"""
    r=_r(seed);z=lambda **k:tone(**k)*(1-haze)+haze*tone(sky=.5,grey=.1);k=h/200;W=r.uniform(.125,.165)*h
    S.line([[x,y],[x,y-h*.97]],.026*h,z(rust=.4,grey=.6,key=.8),.5)
    n=int(h/5);
    for i in range(n):
        t=.06+.92*i/n;w=W*(1-t)**.86*r.uniform(.78,1.18)+h*.008;yy=y-t*h
        for s in r.permutation([-1,1,-1,1]):
            f=r.uniform(.45,1);a=np.float32([x,yy-3*k]);b=np.float32([x+s*w*f,yy+w*.46*f+r.normal(0,1)*k]);
            li=-s*f*.6+r.normal(0,.25);c=z(gold=.55,blue=.66,sky=.35) if li>.42 else z(gold=.5,blue=.95,key=.22) if li>0 else z(gold=.3,blue=1,key=.62)
            S.line([a,(a+b)/2+[0,w*.02],b,b+[s*2.4*k,-1.8*k]],2.4*k,c,.6*k,mid=6.2*k)
def birch(S,x,y,h,seed,haze=0):
    """birch or rowan on the shore: two or three thin pale stems, airy crown of small leaves in loose clouds, rust and gold"""
    r=_r(seed);z=lambda **k:tone(**k)*(1-haze)+haze*tone(sky=.5,grey=.1);k=h/120
    for q in range(r.integers(2,4)):
        tx=x+r.uniform(-.24,.24)*h;p=curve([[x+r.normal(0,2),y],[x+(tx-x)*.35,y-h*.4],[tx,y-h*r.uniform(.78,.95)]],8);S.line(p,3.6*k,z(gold=.06,grey=.15),1*k)
        S.line(p+[1.1*k,0],1.2*k,z(key=.7,rust=.4),.6*k)
        for j in range(int(75*max(.6,k))):
            t=r.uniform(.33,1.04);a=p[min(len(p)-1,int(t*(len(p)-1)))]+[r.normal(0,.115)*h,r.normal(0,.05)*h];li=(x-a[0])/h*2+r.normal(0,.3)
            c=z(gold=1,rust=.30) if li>.15 else z(gold=.95,rust=.72) if li>-.25 else z(gold=.8,rust=.9,blue=.35)
            d=r.uniform(3,6)*max(k,.6);an=r.uniform(-.8,.8);S.lay(np.float32([a+[-d*math.cos(an),-d*math.sin(an)],a+[0,-d*.55],a+[d*math.cos(an),d*math.sin(an)],a+[0,d*.55]]),c)
def house(S,x,y,w,seed=1):
    """an Engadine house: thick white walls, gable to the light, flat roof of stone slabs, round-headed gate, small windows cut like funnels, sgraffito round them. (x,y) = lower left corner, w = width of both sides together"""
    r=_r(seed);u=w/100.;P=lambda *q:np.float32([[x+a*u,y-b*u] for a,b in q])
    wall=tone(gold=.10);sha=tone(grey=.42,sky=.40,gold=.10)
    S.lay(P((62,0),(100,1),(100,37),(62,40)),sha)                      # long side, in shade
    S.lay(P((0,0),(62,0),(62,39),(30,57),(0,40)),wall)                 # gable
    for i in range(26):                                                # plaster, a few crayon touches
        a,b=r.uniform(3,58),r.uniform(3,40);S.line(P((a,b),(a+r.uniform(2,6),b+r.uniform(-1,1))),.9*u,tone(gold=.16,grey=.14),.4*u)
    S.lay(P((30,63),(94,60),(105,36.5),(62.5,37.5)),tone(grey=.78,blue=.30,key=.16))   # roof, far slope towards the right
    S.lay(P((30,63),(62.5,38),(67,37),(31.5,60)),tone(grey=.6,blue=.5,key=.5))
    S.lay(P((-5,38),(30,63),(66,38),(66,35.6),(30,59.6),(-5,35.4)),tone(rust=.55,grey=.6,key=.62))
    for row in range(6):                                               # stone slabs
        t=(row+.5)/6.;a0,b0=30+t*32,62.4-t*24;a1,b1=94+t*10.5,59.6-t*22.8;c=0
        while c<1:
            d=r.uniform(.05,.12);q=lambda s:(a0+(a1-a0)*s,b0+(b1-b0)*s);S.line(P(q(c+.008),q(min(1,c+d-.006))),r.uniform(1.1,2.1)*u,tone(grey=r.uniform(.4,.75),sky=.2,gold=r.uniform(0,.25),key=r.uniform(0,.2)));c+=d
    S.lay(P((78,58),(84,57.7),(84,69),(78,69.3)),tone(grey=.3,gold=.12));S.lay(P((84,57.7),(86,58.5),(86,69.2),(84,69)),sha);S.lay(P((76.6,69),(87,69),(87,71),(76.6,71.3)),tone(grey=.7,key=.5))
    arch=[(23+0,0)]+[(23+7+7*math.cos(a),11+7*math.sin(a)) for a in np.linspace(math.pi,0,12)]+[(37,0)]
    big=[(30+(a-30)*1.32,b*1.16) for a,b in arch];S.lay(P(*big),tone(grey=.5,rust=.35,gold=.3));S.lay(P(*arch),tone(rust=.75,gold=.6,key=.42))
    for a in(26.5,30,33.5):S.line(P((a,0),(a,16)),.5*u,tone(rust=.7,key=.9))
    def win(a,b,s,shade=0):
        t=tone(grey=.55,rust=.30,gold=.2) if not shade else tone(grey=.7,rust=.3,blue=.3)
        S.lay(P((a-4.6*s,b-5*s),(a+4.6*s,b-5*s),(a+4.6*s,b+5.6*s),(a-4.6*s,b+5.6*s)),t);S.lay(P((a-3.8*s,b-4.2*s),(a+3.8*s,b-4.2*s),(a+3.8*s,b+4.6*s),(a-3.8*s,b+4.6*s)),tone(gold=.04) if not shade else sha)
        S.lay(P((a-1.9*s,b-2.2*s),(a+2.6*s,b-2.2*s),(a+2.6*s,b+2.8*s),(a-1.9*s,b+2.8*s)),tone(blue=.7,key=.78));S.line(P((a+.3*s,b-2.2*s),(a+.3*s,b+2.8*s)),.7*u*s,tone(gold=.1))
        S.lay(P((a-3.4*s,b-4.9*s),(a+3.4*s,b-4.9*s),(a+3.4*s,b-3.2*s),(a-3.4*s,b-3.2*s)),tone(rust=1,gold=.7))
    win(11,13,.95);win(49,13,.95);win(12,31,1.05);win(30,32,1.05);win(48,31,1.05);win(30,48,.72);win(73,14,.95,1);win(88,14.5,.9,1);win(73,29,.95,1);win(88,29.4,.9,1)
    S.line(P((62,0),(62,37)),.5*u,tone(grey=.6,blue=.4))
    S.line(P((-1,0),(101,.6)),1.4*u,tone(gold=.6,blue=.6,key=.45))
def person(S,x,y,h,flip=False,seed=4,stone=True):
    """a girl who throws a flat stone, side-on: weight on the back leg, arm drawn back low, the other out for balance, plait and scarf flying. (x,y) = between the feet, h = height"""
    u=h/100.;f=-1 if flip else 1;P=lambda q,n=6,c=True:curve(np.float32([[x+(a-48)*u*f,y+(b-97)*u] for a,b in q]),n,c);r=_r(seed)
    L=lambda q,w0,t,w1=None,mid=None,over=False:S.line(P(q,6,False),w0*u,t,None if w1 is None else w1*u,None if mid is None else mid*u,over)
    jac=tone(rust=1,gold=.55);jsh=tone(rust=1,gold=.6,blue=.52);tro=tone(blue=.95,sky=.6);tsh=tone(blue=1,key=.62);skin=tone(gold=.34,rust=.26);ssh=tone(gold=.45,rust=.52,blue=.08);hair=tone(rust=.8,gold=.7,key=.62);boot=tone(rust=.8,gold=.6,key=.80)
    # far leg (front, right), far arm
    S.lay(P([(48,50),(56,50),(64,60),(69.5,69),(71,80),(71.5,89),(66,90),(64.5,80),(61.5,72),(53,64),(47,58)]),tsh)
    S.lay(P([(65.5,87),(72,86.5),(73,91),(79,94),(80.5,97),(66.5,97.2)]),boot);L([(66.5,97),(80.5,97)],1.2,tone(key=1))
    S.lay(P([(54,24),(59,26),(68,31.4),(79.5,33.4),(79.5,37),(67,37),(57,33.6),(52,31)]),jsh)
    S.lay(P([(79,33.4),(83,32.4),(88.5,34),(88,35.6),(84.6,36),(83.4,37.4),(79,37)]),skin)
    # near leg, bent, takes the weight
    S.lay(P([(40,49),(53,51),(52,60),(45.5,68),(41.5,75),(36,83),(32,90),(26,87.5),(29.5,79),(33.5,69.5),(37,59)]),tro)
    S.lay(P([(50,54),(52,60),(45.5,68),(41.5,75),(36,83),(32,90),(30,89),(35,80),(40,70),(46,62)]),tsh);L([(33.5,71),(38,72.5),(41,72)],.8,tone(key=.7,blue=1),.3)
    S.lay(P([(25.4,86.2),(32.6,89),(32,92.5),(36.5,95),(36.8,97.2),(23.6,97)]),boot);L([(23.4,97),(36.8,97.2)],1.3,tone(key=1))
    L([(26,88.6),(32,91.2)],1.0,tone(gold=.35,rust=.1))
    # trunk
    S.lay(P([(47.5,20.5),(55,21),(58.5,26),(58,36),(55.5,46),(54,53),(46,53.5),(38.5,51.5),(40.5,42),(42,31),(43,24)]),jac)
    S.lay(P([(55.5,22),(58.5,26),(58,36),(55.5,46),(54,53),(48,53.4),(51,44),(53,34),(53.6,27)]),jsh)
    for a in np.linspace(26,47,7):L([(42.2-(a-26)*.12,a),(48,a+1.3),(56.5-(a-26)*.08,a+.4)],.5,tone(rust=1,gold=.6,blue=.4),.25)
    S.lay(P([(38.6,49),(46,51),(54.2,50.4),(54,53.6),(46,54.4),(38.2,52.4)]),tone(rust=1,blue=.6,gold=.4))
    # near arm drawn back, a little below the shoulder
    S.lay(P([(47,21.6),(51,26),(46.4,31.6),(38,35.6),(28,38.6),(16.6,39.4),(15.8,35.8),(26,34.2),(33,31),(39,26)]),jac)
    S.lay(P([(49.5,28.5),(46.4,31.8),(38,35.6),(28,38.6),(16.6,39.4),(16.4,37.8),(28,36.4),(38,33)]),jsh)
    L([(16.6,35.6),(17.2,39.6)],1.5,tone(rust=1,blue=.6,gold=.4))
    S.lay(P([(16.6,39),(12.4,39.6),(8.8,38.2),(8.6,36),(12,34.8),(16.2,36)]),skin)
    if stone:S.lay(P([(1.4,36.8),(4.6,34.8),(9.6,34.7),(11.6,36),(9,37.6),(4,37.9)]),tone(gold=.08,grey=.12));L([(1.6,37.3),(4.4,38.4),(9,38.1)],1.0,tone(key=.95,blue=.8),.7)
    L([(9,37.9),(12.6,38.4)],.9,ssh)
    # scarf
    S.lay(P([(45.5,18.6),(55.5,19.4),(56.5,22.6),(50,24.6),(44.5,22.6)]),tone(gold=1,rust=.08));L([(46,21),(50,22.4),(56,21.6)],.7,tone(gold=1,rust=.5))
    S.lay(P([(46,20),(41,21),(36,18.6),(31,19.6),(26.5,16.8),(29,15),(33,16.2),(37,15),(42,17.6),(46.5,18)]),tone(gold=1,rust=.08))
    for a in(30.5,34,38):L([(a,15.6+(a-30)*.02),(a+.4,19.2)],.7,tone(rust=.9,gold=1))
    # head in profile, looking along the throw
    S.lay(P([(47.5,8),(52,5.6),(57,7),(58.6,10),(59,12),(60.6,14),(59,15),(59,17),(57.4,19),(53.6,19.6),(50.5,20.6),(47,18)]),skin)
    S.lay(P([(54,16.6),(57,17.6),(57.4,19),(53.6,19.6),(50.5,20.6),(47.6,18.6),(50,15)]),ssh)
    L([(56.4,11.2),(56.9,12.1)],1.1,tone(key=1,rust=.5));L([(55.2,9.4),(57.6,9.5)],.6,hair);L([(56,15.9),(57.2,16.5),(58.9,15.7)],.7,tone(rust=1,key=.3));L([(53.6,13.2),(55,14.2)],1.8,tone(gold=.3,rust=.55),1)
    S.lay(P([(46,8),(52,8.2),(52.6,11),(50.5,13),(50,17),(47,19),(43.8,16),(43.6,11)]),hair)
    S.lay(P([(45.6,15),(41,14.4),(37,11),(33,11.2),(30,8.8),(32.6,8),(36,8.4),(40,8.6),(45,10.6)]),hair)
    for a in(36,39.4,42.6):L([(a,8.8+(a-36)*.2),(a+1,13)],.6,tone(rust=.8,gold=1,key=.2))
    S.lay(P([(43.4,10.4),(43.6,5),(47.6,1),(53,.8),(57.4,4),(58.6,8.4),(52,8),(47,9)]),tone(gold=.10,grey=.12));S.lay(P([(43.2,10.8),(43.4,8),(50,6),(58.6,6.6),(59.2,9.2),(52,8.8),(46.6,10)]),tone(blue=.9,sky=.5))
    for a in(47,50.5,54):L([(a,1.6),(a-.3,6)],.6,tone(grey=.6,blue=.2))
    for i in range(16):a=r.uniform(0,6.3);L([(48.6,0),(48.6+3*math.cos(a),-.2+2.7*math.sin(a))],1.1,tone(blue=.9,sky=.5) if i%3 else tone(sky=.6),.4)
def goosander(S,x,y,w,flip=False,seed=2):
    """a female goosander on the water, looking right: rust head with ragged crest, thin red bill, grey back of overlapping feathers, pale breast. (x,y) = middle of the waterline"""
    u=w/100.;f=-1 if flip else 1;P=lambda q,n=7,c=True:curve(np.float32([[x+(a-50)*u*f,y+b*u] for a,b in q]),n,c);r=_r(seed)
    L=lambda q,w0,t,w1=None,mid=None,over=False:S.line(P(q,6,False),w0*u,t,None if w1 is None else w1*u,None if mid is None else mid*u,over)
    S.lay(P([(1,-11),(12,-16),(25,-21.5),(40,-24),(55,-23),(66,-20),(76,-17),(84.5,-11),(86,-3),(80,3),(60,4),(35,4),(18,2),(8,-4)]),tone(grey=.55,sky=.28,blue=.10))
    S.lay(P([(1,-11),(12,-16),(25,-21.5),(40,-24),(55,-23),(67,-19),(62,-10),(45,-6.5),(28,-5),(10,-6.5)]),tone(grey=.75,sky=.3,blue=.36))
    S.lay(P([(61,-12),(66,-20),(78,-17),(84.5,-11),(86,-3),(80,3),(66,4),(60,-2)]),tone(gold=.05,grey=.10))
    S.lay(P([(66,4),(62,0),(70,-1),(78,-3),(85,-2),(80,3)]),tone(grey=.45,sky=.35))
    for row in range(5):
        for i in range(9):
            a=14+i*5.7+row*1.6+r.normal(0,.5);b=-18.6+row*3.9-4.4*math.sin((a-8)/56*math.pi)+3.2+r.normal(0,.3)
            if a>62:continue
            L([(a+3,b-1.6),(a,b),(a-3.6,b+.4),(a-5,b-.6)],.75,tone(blue=.8,key=.62,grey=.6),.3);L([(a+2.4,b-.8),(a-.5,b+.8),(a-4,b+1.1)],.7,tone(grey=.28),.3)
    for i in range(16):a=r.uniform(24,62);b=r.uniform(-4,2);L([(a,b),(a-3,b+.9),(a-5.4,b+.3)],.7,tone(grey=.7,blue=.4),.3)
    L([(8,1.5),(30,4.2),(60,4.4),(82,3)],.8,tone(blue=.9,key=.5),.8,mid=1.6);L([(4,-9),(12,-8.6),(24,-9),(30,-10)],1.6,tone(key=.8,blue=.8),.5);L([(2.4,-10),(10,-11),(18,-13)],1.3,tone(key=.8,blue=.8),.4)
    # neck and head
    S.lay(P([(64,-14),(66,-22),(66,-28),(76,-29),(79,-23),(80.5,-15),(76,-10),(68,-9)]),tone(gold=.05,grey=.06))
    S.lay(P([(60,-24),(57,-29),(61,-31),(59,-35),(65,-37),(69,-41),(76,-42),(82,-39),(85.5,-34),(84,-30),(79,-28),(78.4,-22.6),(72,-20.8),(66.6,-22)]),tone(rust=1,gold=.65,blue=.10))
    S.lay(P([(66,-24),(70,-29),(78,-29),(78.4,-22.6),(72,-20.8),(66.6,-22)]),tone(rust=1,gold=.6,blue=.5,key=.12))
    for i in range(26):
        t=r.uniform(0,1);a=np.float32([72-6*t,-39+13*t+r.normal(0,1)]);d=np.float32([-r.uniform(8,14),r.uniform(-1.5,4)]);L([a,a+d*.5+[0,-.8],a+d],1.0,tone(rust=1,gold=.7,blue=r.choice([0,.35,.6])),.25)
    S.lay(P([(84,-35.8),(91,-33),(98.4,-31.8),(101,-30),(98.6,-29.4),(91,-30.4),(84,-30.8)]),tone(rust=1,gold=.45));L([(85,-32.6),(92,-31.8),(99,-30.6)],.6,tone(rust=1,blue=.7,key=.3))
    L([(78.4,-35.4),(80,-35.2)],1.9,tone(key=1));L([(78.7,-35.8),(79.1,-35.8)],.6,tone());L([(81,-31),(84.6,-31)],.9,tone(gold=.2,rust=.15))
def rock(S,cx,cy,rx,ry,kind,seed,rot=0,detail=1,shadow=True,ang=3.2,base=None):
    """one stone lying flat, seen from above: its own outline, faces and grain. kind: serpentine, radiolarite, granite, gneiss, marble, slate. ang = roundness (2 round .. 5 blocky)"""
    r=_r(seed);R=int(max(rx,ry)*1.35)+4;n=2*R+1;Y,X=np.mgrid[-R:R+1,-R:R+1].astype(np.float32);c,s=math.cos(rot),math.sin(rot);xr=(X*c+Y*s)/rx;yr=(-X*s+Y*c)/ry
    th=np.arctan2(yr,xr);wob=sum(r.normal(0,.10/k**.8)*np.cos(k*th+r.uniform(0,6.3)) for k in(1,2,3,4,5));q=(np.abs(xr)**ang+np.abs(yr)**ang)**(1/ang)/(1+wob)
    px=max(1.2,min(rx,ry));m=np.clip((1-q)*px+.5,0,1);z=np.sqrt(np.clip(1-np.clip(q,0,1)**2.6,0,1))
    big=noise(n,n,max(4,rx*.55),seed+1,2);z2=z*(1+.10*big)
    gy,gx=np.gradient(z2*min(rx,ry)*.60);nn=1/np.sqrt(gx*gx+gy*gy+1);l=(-gx*-.70+-gy*-.42*1.0+.56)*nn;l=(.70*gx+.45*gy)*nn*1+.56*nn
    l=l+(.10 if rx<60 else .055)*big+(.05*noise(n,n,(2.2,rx*.12+2),seed+2) if rx>20 else 0)
    B=dict(serpentine=(tone(gold=.34,sky=.58,grey=.2),tone(gold=.5,blue=.50,sky=.5),tone(gold=.45,blue=.85,key=.42)),
      radiolarite=(tone(rust=.60,gold=.30,grey=.15),tone(rust=.92,gold=.35,blue=.22),tone(rust=.95,blue=.72,key=.40)),
      granite=(tone(grey=.12,gold=.05),tone(grey=.42,sky=.22),tone(grey=.65,blue=.50,key=.22)),
      gneiss=(tone(grey=.30,gold=.22),tone(grey=.62,rust=.10,gold=.15,sky=.2),tone(grey=.8,blue=.52,key=.34)),
      marble=(tone(gold=.05),tone(gold=.18,grey=.20),tone(grey=.50,sky=.40,gold=.1)),
      slate=(tone(sky=.50,grey=.35),tone(blue=.55,grey=.45),tone(blue=.85,key=.5,grey=.3)),
      ochre=(tone(gold=.45,grey=.1),tone(gold=.62,rust=.28,grey=.2),tone(gold=.6,rust=.5,blue=.45,key=.15)))[kind]
    f=lambda a,b:np.clip((l-a)/(b-a),0,1)[...,None]
    T=B[0]*f(.62,.80)+(1-f(.62,.80))*(B[1]*f(.24,.44)+(1-f(.24,.44))*B[2])
    if rx>9 and kind in('gneiss','slate','marble','ochre'):
        w=np.sin((yr*r.uniform(5,9)+1.6*big+.8*xr*r.uniform(-1,1))*math.pi);T+=((w>.55)*(.16 if kind!='marble' else .10))[...,None]*tone(grey=1,blue=.8,key=.4)
    if kind=='granite':
        sp=noise(n,n,max(1.1,rx*.022),seed+4);sq=noise(n,n,max(1.3,rx*.034),seed+5);T=np.where((sp>.72)[...,None],T*.3+tone(key=.85,blue=.4),T);T=np.where(((sq>.80)&(sp<.5))[...,None],T*.4+tone(gold=.35,sky=.55,blue=.1),T);T=np.where((sq<-.85)[...,None],T*.25,T)
    if kind in('serpentine','radiolarite') and rx>8:
        rad=kind=='radiolarite';main=r.uniform(-.25,.25)
        for j in range((6 if rx>60 else 2)):
            a=r.uniform(-1,1);b=r.uniform(-1,1);t=r.uniform(-.5,.5) if j>1 else a
            if rad:t=(main-.8*j)/2.2+(r.normal(0,.05) if j<4 else .72);a=(-1.1+.62*j+r.normal(0,.12)) if j<4 else a
            u=xr*math.sin(t*2.2+.8*j)+yr*math.cos(t*2.2+.8*j)-a*.6;dd=np.abs(u+.07*big+.03*noise(n,n,max(3,rx*.1),seed+30+j));w=((.034 if j==1 else .010) if rad else (.022 if j<1 else .010))*(1+.8*noise(n,n,rx*.3+3,seed+50+j));v=np.clip((w-dd)*rx/1.2,0,1)[...,None];T=T*(1-v)+v*(tone(gold=.08,grey=.08)+T*.12*(1-f(.3,.5)))
        if kind=='serpentine':
            mo=noise(n,n,(rx*.09+2,rx*.16+2),seed+8,3);T+=((mo>.38)*.34)[...,None]*tone(blue=1,key=.8)
    if shadow:
        sx=int(rx*.20+2);sy=int(ry*.16+1);M=np.float32([[1.03,0,sx],[0,1.0,sy]]);sm=cv2.warpAffine(m,M,(n,n));sm=cv2.GaussianBlur(sm,(0,0),max(.6,rx*.022));S.lay((int(cx)-R,int(cy)-R,sm),tone(blue=.72,grey=.5,key=.50)*(1 if base is None else base),True)
    if rx>14: T=np.where(T>.05,T+(.09*noise(n,n,(2.6,rx*.10+3),seed+12))[...,None],T)
    S.lay((int(cx)-R,int(cy)-R,m),np.clip(T,0,1).astype(np.float32))
    if rx>11:                                             # the point goes round it, heavier in the shade, lifted here and there
        t=np.linspace(0,2*math.pi,90 if rx>60 else 36,endpoint=True);wo=1+0*t;r2=_r(seed)
        wo=1+sum(r2.normal(0,.10/k**.8)*np.cos(k*t+r2.uniform(0,6.3)) for k in(1,2,3,4,5));ca,sa=np.cos(t),np.sin(t);rad=wo/(np.abs(ca)**ang+np.abs(sa)**ang)**(1/ang);xx=rad*ca*rx;yy=rad*sa*ry
        p=np.stack([cx+xx*c-yy*s,cy+xx*s+yy*c],1);sd=(xx*c-yy*s)/rx*.7+(xx*s+yy*c)/ry*.7
        k=6 if rx>60 else 4
        for i in range(0,len(t)-k,k):
            d=sd[i+k//2]
            if d<-.35 and r.random()<.55:continue
            wd=(1.0+1.9*max(0,d+.25))*min(2.1,.55+rx/70);S.line(p[i:i+k+1],wd,tone(key=.9,blue=.8),wd,over=True,wob=.25)
def larch_branch(S,p,seed=3,w=15,tw=9,size=1.0,cones=6):
    """a bough of larch near by: knotty limb through the points p, hanging twigs, on them short spurs with rosettes of soft gold needles, small upright cones"""
    r=_r(seed);b=curve(p,14);S.line(b,w,tone(rust=.55,grey=.75,key=.72),3)
    S.line(b+[-1,-w*.18],w*.30,tone(grey=.5,gold=.35,rust=.2),1)
    for i in range(0,len(b)-2,2):S.line([b[i]+r.normal(0,w*.2,2),b[i]+[r.normal(0,4),r.uniform(1,w*.3)]],1.5,tone(key=1,rust=.4),.5)
    T=[]
    for i in range(tw):
        t=.10+.88*(i+r.uniform(-.25,.25))/max(1,tw-1);q=b[int(np.clip(t,0,1)*(len(b)-1))];ln=r.choice([.45,.75,1,1.15])*r.uniform(170,240)*size*(1.12-.45*t);dx=r.uniform(-.75,.22)*ln
        T.append(curve([q,q+[dx*.25,ln*.22],q+[dx*.75,ln*.66],q+[dx*1.1+r.normal(0,8),ln]],12))
    T.append(b[len(b)//3:])
    for tw_ in T:S.line(tw_,3.8*size,tone(rust=.7,gold=.4,key=.55),1.5*size)
    R=[]
    for tw_ in T:
        d=np.cumsum(np.r_[0,np.linalg.norm(np.diff(tw_,axis=0),axis=1)]);k=int(d[-1]/(16.5*size))
        for j in range(k):
            t=(j+.6)*d[-1]/k;q=np.float32([np.interp(t,d,tw_[:,0]),np.interp(t,d,tw_[:,1])]);R.append((q+r.normal(0,1.6,2),r.uniform(14,25)*size*(1 if j<k-2 else .8),1 if j%2 else -1))
    r.shuffle(R)
    for q,ln,s in R:
        a0=r.uniform(-.5,.5)+(0 if s>0 else math.pi);m=r.integers(11,17);u=r.random();
        for j in range(m):
            a=a0+(j-(m-1)/2)*(2.9/m)+r.normal(0,.10);l=ln*r.uniform(.75,1.1);e=q+[math.cos(a)*l,math.sin(a)*l+l*.14];up=-math.cos(a)*.5-math.sin(a)*.7+r.normal(0,.3)
            c=tone(gold=.70) if up>.62 else tone(gold=1,rust=.10) if up>0 else tone(gold=1,rust=.42) if up>-.5 else tone(gold=1,rust=.62,blue=.2)
            S.line([q,(q+e)/2+[0,-l*.05],e],1.3*size,c,.7*size,mid=1.95*size)
        S.line([q-[1,1],q+[1,1]],3.4*size,tone(rust=.8,key=.6))
    for i in range(cones):
        tw_=T[r.integers(0,len(T)-1)];q=tw_[int(r.uniform(.15,.75)*len(tw_))]+[r.uniform(-4,4),2];h=r.uniform(26,34)*size;w2=h*.34;rot=r.uniform(-.35,.35)
        ro=lambda p:np.float32([[q[0]+a*math.cos(rot)-b*math.sin(rot),q[1]+a*math.sin(rot)+b*math.cos(rot)] for a,b in p])
        S.lay(curve(ro([(0,1),(-w2*.8,-h*.18),(-w2,-h*.45),(-w2*.6,-h*.85),(0,-h),(w2*.6,-h*.85),(w2,-h*.45),(w2*.8,-h*.18)]),5,True),tone(rust=.95,gold=.6,grey=.4,key=.62))
        for row in range(4):
            hw=w2*(.80-.13*row)
            for c_ in((-.55,.35) if row%2 else (-.9,0,.7)):
                x_=c_*hw;y_=-h*(.20+.20*row);S.line(ro([(x_-3.6*size,y_-1),(x_,y_-3.4*size),(x_+3.6*size,y_-1)]),2.2*size,tone(rust=.45,gold=.55,grey=.2) if c_<.3 else tone(rust=.8,gold=.6,key=.2),.8*size)
def boat(S,x,y,w,seed=1):
    """a flat wooden rowing boat drawn up on the shore, bow to the left"""
    u=w/100.;P=lambda q,n=6,c=True:curve(np.float32([[x+a*u,y+b*u] for a,b in q]),n,c)
    S.lay(P([(0,-15),(20,-11),(55,-9.5),(98,-12),(94,-1),(75,2),(30,2),(10,-3)]),tone(rust=.75,gold=.6,blue=.35));S.lay(P([(0,-15),(20,-13.4),(55,-13),(98,-12),(70,-9),(30,-9)]),tone(rust=.6,gold=.5,key=.7))
    for b in(-7,-4,-1):S.line(P([(8-b*.5,b-1),(30,b+1.4),(60,b+1.8),(95,b-1)],6,False),.7*u,tone(rust=.8,key=.7))
    S.line(P([(0,-15),(20,-11),(55,-9.5),(98,-12)],6,False),1.7*u,tone(gold=.35,grey=.2))
def letters(S,text,x,y,size,font,t,weight=0,tremble=1.0,seed=5,align='l',track=0,spacing=1.0):
    """words written on the stone: outline of a free font, a little fatter (weight px), its edge unsteady like a brush's. (x,y) = left (or middle) of the baseline"""
    from PIL import Image,ImageDraw,ImageFont
    F=ImageFont.truetype(font,size*2);W=sum(F.getlength(c)+track*2 for c in text)-track*2 if track else F.getlength(text)
    im=Image.new('L',(int(W)+80,size*4),0);d=ImageDraw.Draw(im)
    if track:
        q=40
        for c in text:d.text((q,size*3),c,255,F,anchor='ls');q+=F.getlength(c)+track*2
    else:d.text((40,size*3),text,255,F,anchor='ls')
    a=np.asarray(im).astype(np.float32)/255;h,w=a.shape;Y,X=np.mgrid[0:h,0:w].astype(np.float32)
    a=cv2.remap(a,X+noise(h,w,size*.22,seed,2)*tremble*2,Y+noise(h,w,size*.22,seed+1,2)*tremble*2,1)
    if weight:
        a=cv2.dilate(a,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(int(weight*4)+1,)*2))
    a=cv2.GaussianBlur(a,(0,0),max(.8,size*.012));a=np.clip((a-.5)*3+.5,0,1);a=cv2.resize(a,(w//2,h//2),interpolation=cv2.INTER_AREA)
    ox=x-20-(W/4 if align=='c' else W/2 if align=='r' else 0);S.lay((int(ox),int(y-size*1.5),a),t);return W/2
