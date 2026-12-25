"""Mountains out of heights, clouds out of puffs, still water out of what stands above it."""
import numpy as np, cv2, math
from press import *
from panorama import light
def range_(S,p,az,x0,yh,sun,snow=2380,trees=2130,seed=3,tick=1.0,haze=15000,lake=1797.5):
    """draw the land seen in p (panorama(), one column a pixel, rows from the horizon up) on sheet S: left edge x0, horizon at yh.
    snow lies above `snow` metres where it is not too steep, woods (larch gold, stone pine dark) grow below `trees`. Returns the mask of land."""
    d=p['dist'][::-1];e=p['elev'][::-1];gx=p['gx'][::-1];gy=p['gy'][::-1];h,w=d.shape;ok=np.isfinite(d)&(e>lake+1.5)
    f=lambda a:np.where(ok,a,0).astype(np.float32);d,e,gx,gy=f(d),f(e),f(gx),f(gy);d=np.maximum(d,200)
    a=np.radians(np.asarray(az,np.float32))[None];g=np.hypot(gx,gy)+1e-4;ux,uy=-gx/g,-gy/g
    rr=ux*np.sin(a)-uy*np.cos(a);tt=ux*np.cos(a)+uy*np.sin(a);vx=tt/d;vy=(g+(e-1799)/d*rr)/d;m=np.hypot(vx,vy)+1e-12;vx/=m;vy/=m
    vx=cv2.GaussianBlur(vx.astype(np.float32),(0,0),2);vy=cv2.GaussianBlur(vy.astype(np.float32),(0,0),2)
    gul=lic(vx,vy,34,seed,1.9);gul2=lic(vx,vy,16,seed+1,1.1);wide=lic(vx,vy,60,seed+2,4.2);wide/=wide.std()*2
    l=light(dict(gx=gx,gy=gy),*sun).astype(np.float32);lo,hi=np.percentile(l[ok&(e>2200)],[6,94]);l=np.clip((l-lo)/(hi-lo),-.3,1.3)
    n1=noise(h,w,16,seed+5,3);k=l+.34*wide+.16*gul+.10*n1;steep=g+.22*wide+.10*gul
    T=np.zeros((h,w,6),np.float32)
    def put(c,t,soft=None): T[c]=t
    sn=e+70*n1+55*wide
    lit=k>.52;mid=(k>.26)&~lit
    alp=sn<snow
    put(ok,tone(sky=.62,blue=.42,grey=.25));put(ok&mid,tone(sky=.55,blue=.10,grey=.12));put(ok&lit,tone(gold=.05))
    crag=noise(h,w,(9,15),seed+15,3);k=k+np.where(sn>snow-120,.13*crag+.10*gul2,0);lit=k>.52;mid=(k>.26)&~lit;rock=ok&~alp&(steep+.20*crag+.10*gul2>.86-.10*(l<.3));put(rock,tone(grey=.75,blue=.55,key=.42));put(rock&mid,tone(grey=.72,blue=.18,key=.28,rust=.08));put(rock&lit,tone(grey=.55,rust=.16,gold=.16,key=.10))
    put(ok&alp,tone(gold=.55,rust=.32,blue=.50,grey=.4,key=.12));put(ok&alp&mid,tone(gold=.62,rust=.34,blue=.14,grey=.35));put(ok&alp&lit,tone(gold=.62,rust=.22,grey=.12))
    dust=ok&alp&(sn>snow-170)&(gul2>.25);put(dust,tone(sky=.35,grey=.1))
    T=np.where(T>.06,np.clip(T+.13*gul[...,None]+.07*gul2[...,None],0,1),T)
    wood=ok&(e<trees+60*n1);W=cv2.GaussianBlur(wood.astype(np.float32),(0,0),1.2)[...,None]
    K=cv2.GaussianBlur(l+.30*wide,(0,0),7);stand=.75*noise(h,w,(30,70),seed+9,3)+.75*noise(h,w,(60,240),seed+10,2)+1.0*np.clip((e-1960)/170,-1,1);under=np.where((K>.42)[...,None],tone(gold=.72,blue=.40,rust=.14),tone(gold=.50,blue=.74,sky=.4,key=.06)).astype(np.float32);T=T*(1-W)+under*W
    hz=(1-np.exp(-np.maximum(d-1500,0)/haze))[...,None];T=T*(1-hz)+hz*tone(sky=.55,grey=.10)
    okf=ok.astype(np.uint8);A=cv2.GaussianBlur(okf.astype(np.float32),(0,0),.6)
    S.lay((x0,yh-h,A),T)
    # the woods, tree by tree, the far ones first
    r=np.random.default_rng(seed+7);ys,xs=np.nonzero(wood);n=int(len(ys)*.035*tick);j=r.integers(0,len(ys),n);ys,xs=ys[j],xs[j];o=np.argsort(ys-d[ys,xs]*0);
    ppd=abs(w/(az[-1]-az[0]))
    for q in o:
        y,x=ys[q],xs[q];D=d[y,x];H=np.clip(24*r.uniform(.6,1.25)/D*57.3*ppd*2.2,5,26);sh=K[y,x]<.42;L=r.random()<np.clip(.44+.62*stand[y,x],.02,.96)
        t=(tone(gold=.95,rust=.34,blue=.16) if sh else tone(gold=1,rust=r.uniform(.02,.30))) if L else (tone(gold=.55,blue=.92,key=.22) if sh else tone(gold=.82,blue=.72))
        z=1-math.exp(-max(D-1500,0)/haze);t=t*(1-z)+z*tone(sky=.55,grey=.1)
        X,Y=x0+x,yh-h+y;b=H*r.uniform(.17,.25)
        S.lay(np.float32([[X-b,Y],[X-b*.5,Y-H*.55],[X+r.uniform(-.3,.3),Y-H],[X+b*.55,Y-H*.5],[X+b,Y]]),t)
    # the point of the crayon along the ridges
    D=np.where(ok,d,60000);jump=(np.roll(D,1,0)>D*1.10+180);jump[0]=0
    for thr,wd in((0,1),):
        num,lab,st,_=cv2.connectedComponentsWithStats((jump&ok).astype(np.uint8),connectivity=8)
        for c in range(1,num):
            if st[c,4]<14:continue
            yy,xx=np.nonzero(lab==c);u=np.unique(xx);yv=np.array([yy[xx==q].min() for q in u],np.float32)
            for s0 in range(0,len(u),46):
                a,b=u[s0:s0+44:3],yv[s0:s0+44:3]
                if len(a)<4:continue
                Dm=float(np.median(d[np.clip(b.astype(int),0,h-1),a]));z=math.exp(-Dm/16000)
                S.line(np.stack([x0+a,yh-h+b],1),1.2,tone(blue=.85*z,key=.75*z)*(.45 if np.median(e[np.clip(b.astype(int)+4,0,h-1),a])<trees-60 else 1),1.0,r.uniform(1.8,3.2),over=True,wob=.35)
    return ok
def cloud(S,spine,seed=5,sun=(-.80,.50,.33),clip=None,depth=3,rough=1.0,flat=None,low=1.0):
    """a bank of cumulus: spine = [(x,y,radius),...]. Puffs grow on puffs, are lit, then drawn in three tones of crayon. low < 1 presses it down to a long roll. flat = y below which it is cut to a soft level base"""
    r=np.random.default_rng(seed);P=[]
    def grow(x,y,z,R,k):
        P.append((x,y,z,R))
        if k==0 or R<5:return
        for _ in range(9 if k>1 else 7):
            a=r.uniform(-.35,math.pi+.35);b=r.uniform(-.2,1.2);q=R*r.uniform(.30,.56)
            grow(x+math.cos(a)*math.cos(b)*R*.86,y-math.sin(a)*math.cos(b)*R*.80*low,z+math.sin(b)*R*.86,q,k-1)
    for x,y,R in spine:grow(x+r.normal(0,R*.15),y,r.normal(0,R*.3),R,depth)
    P=np.array(P);x0=int(P[:,0].min()-P[:,3].max()-20);x1=int(P[:,0].max()+P[:,3].max()+20);y0=int((P[:,1]-P[:,3]).min()-20);y1=int((P[:,1]+P[:,3]).max()+20)
    x0,x1=max(-40,x0),min(S.w+40,x1);w,h=x1-x0,y1-y0;Z=np.full((h,w),-1e6,np.float32);N=np.zeros((h,w,3),np.float32)
    for x,y,z,R in P:
        a,b=int(max(0,x-x0-R)),int(min(w,x-x0+R+1));c,e=int(max(0,y-y0-R*low)),int(min(h,y-y0+R*low+1))
        if a>=b or c>=e:continue
        Y,X=np.mgrid[c:e,a:b];u=(X+x0-x)/R;v=(Y+y0-y)/(R*low);q=1-u*u-v*v;zz=z+R*np.sqrt(np.maximum(q,0));m=(q>0)&(zz>Z[c:e,a:b])
        Z[c:e,a:b][m]=zz[m];n=np.stack([u,-v,np.sqrt(np.maximum(q,0))],-1);N[c:e,a:b][m]=n[m]
    M=(Z>-1e5).astype(np.float32);Zf=np.where(M>0,Z,Z[M>0].min());ao=np.clip((cv2.GaussianBlur(Zf,(0,0),22)-Zf)/40,-.6,1)
    l=N@np.float32(sun);yy=np.linspace(0,1,h)[:,None];l=l-.45*ao-.38*np.clip(yy*1.35-.35,0,1)
    l=cv2.GaussianBlur(l.astype(np.float32),(0,0),1.8);Y,X=np.mgrid[0:h,0:w].astype(np.float32)
    ns=34 if low==1 else (15,58);dx=(noise(h,w,ns,seed+1,4)*(9 if low==1 else 24))*rough;dy=(noise(h,w,ns,seed+2,4)*8)*rough
    l=cv2.remap(l,X+dx,Y+dy,1);M=cv2.remap(M,X+dx,Y+dy,1)
    if flat is not None:
        b=flat-y0+noise(h,w,(30,60),seed+4,3)*7;M=M*np.clip((b-Y)/7+.5,0,1);l=l-.35*np.clip(1-(b-Y)/46,0,1)
    st=noise(h,w,(3.2,13),seed+3,2)*.07;l=l+st
    k=lambda a,b:np.clip((l-a)/(b-a),0,1)[...,None]
    T=tone(gold=.07)*k(.38,.60)+(1-k(.38,.60))*(tone(gold=.10,grey=.20,sky=.12)*k(.05,.25)+(1-k(.05,.25))*(tone(grey=.48,sky=.34)*k(-.35,-.12)+(1-k(-.35,-.12))*tone(grey=.55,sky=.62,blue=.16)))
    if clip is not None:
        cc=np.zeros((h,w),np.float32);a,b=max(0,x0),min(S.w,x1);c,e=max(0,y0),min(S.h,y1);cc[c-y0:e-y0,a-x0:b-x0]=clip[c:e,a:b];M=M*cc
    S.lay((x0,y0,M),T.astype(np.float32));return x0,y0,M
def mirror(S,yh,y1,squash=1.0,still=1.0,seed=8,tint=None,deep=None):
    """still water from yh down to y1: the picture above yh turned over, its lines pulled apart sideways and up and down by small waves that grow towards us.
    squash>1 shortens the reflection. Returns nothing; draws on S."""
    n=y1-yh;w=S.w;S.even[yh:y1]=np.linspace(.12,.34,n)[:,None]
    Y,X=np.mgrid[0:n,0:w].astype(np.float32);t=(Y/n)
    wl=3+20*t; # wave length on the picture grows towards us
    ph=np.cumsum(1/(3+20*np.linspace(0,1,n)))[:,None]*2*math.pi
    a=noise(n,w,(26,150),seed,2);b=noise(n,w,(40,260),seed+1,2)
    wave=np.sin(ph+2.6*a)+.6*np.sin(ph*.61+3.1*b+1)
    dy=(1.2+15*t**1.2)*wave*.55*still*np.clip(.65+.6*b,.15,1.6);dx=(1+5*t)*np.cos(ph+2.6*a)*.7*still
    sy=np.clip(yh-1-(Y*squash+dy),0,yh-1);sx=np.clip(X+dx,0,w-1)
    for i in range(6): S.C[yh:y1,:,i]=cv2.remap(S.C[...,i],sx.astype(np.float32),sy.astype(np.float32),1)
    R=S.C[yh:y1];R[:]=cv2.GaussianBlur(R,(0,0),sigmaX=1.0,sigmaY=2.6);R[...,0]*=.80;R[...,1]*=.9;tint=tone(sky=.62,blue=.34) if tint is None else tint
    q=(.22+.20*t+.05*wave)[...,None];R*=(1-q);R+=q*tint
    np.maximum(R,(tone(sky=.55,blue=.10)*(.8+.0*t[...,None])),out=R)
    R*=1+(.16*noise(n,w,(2.6,46),seed+4,2)+.09*noise(n,w,(9,190),seed+5,2))[...,None]
    return wave
