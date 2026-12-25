"""The press: six stones, one tooth each, printed one over the other on cream paper.
Everything is drawn as PRESSURE (0 nothing .. 1 solid) on six stones; only pull() turns it into grains and colours."""
import numpy as np, cv2, math
INKS=['gold','rust','sky','blue','grey','key']; I={k:i for i,k in enumerate(INKS)}
FILM=np.array([[.965,.745,.27],[.86,.385,.245],[.575,.795,.875],[.17,.36,.56],[.70,.65,.655],[.125,.135,.215]],np.float32)
PAPER=np.array([.972,.948,.885],np.float32)
def tone(**k):
    """tone(sky=.4,key=.1) -> the six pressures; inks not named are left blank on their stone"""
    v=np.zeros(6,np.float32)
    for a,b in k.items(): v[I[a]]=b
    return v
def rank(a):
    """any field -> the same field with every value equally frequent, 0..1 (so that pressure c prints on the share c of the paper)"""
    s=np.sort(a.ravel()[::17]);return np.interp(a,s,np.linspace(0,1,len(s))).astype(np.float32)
def noise(h,w,scale,seed,octaves=1):
    """smooth noise, about -1..1; scale = size of its spots in pixels (a number, or (y,x))"""
    r=np.random.default_rng(seed);sy,sx=(scale if isinstance(scale,tuple) else (scale,scale));o=np.zeros((h,w),np.float32);a=1;t=0
    for k in range(octaves):
        g=r.normal(size=(max(4,int(h/sy)+4),max(4,int(w/sx)+4))).astype(np.float32)
        M=np.float32([[1/sx,0,1.5],[0,1/sy,1.5]]);o+=a*cv2.warpAffine(g,M,(w,h),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REFLECT);t+=a*a;a*=.5;sy=max(1.2,sy/2);sx=max(1.2,sx/2)
    return o/math.sqrt(t)*.9
def tooth(h,w,seed,size=1.25):
    """the grain of one stone: small irregular hills, worm-like, 0..1"""
    r=np.random.default_rng(seed);g=r.normal(size=(h,w)).astype(np.float32)
    a=cv2.GaussianBlur(g,(0,0),size)-cv2.GaussianBlur(g,(0,0),size*2.1)
    g2=r.normal(size=(h,w)).astype(np.float32);a=a/a.std()+.45*noise(h,w,size*4.5,seed+9)
    return rank(a)
def lic(vx,vy,length,seed,size=1.6):
    """crayon strokes along a field of directions: noise smeared along (vx,vy), about -1..1. vx,vy unit vectors per pixel"""
    h,w=vx.shape;r=np.random.default_rng(seed);n=cv2.GaussianBlur(r.normal(size=(h,w)).astype(np.float32),(0,0),size)
    Y,X=np.mgrid[0:h,0:w].astype(np.float32);o=n.copy();c=1
    for s in(1,-1):
        x,y=X.copy(),Y.copy()
        for k in range(length//2):
            x+=s*cv2.remap(vx,x,y,1)*1.5;y+=s*cv2.remap(vy,x,y,1)*1.5;o+=cv2.remap(n,x,y,1,borderMode=cv2.BORDER_REFLECT);c+=1
    return o/o.std()*.5
def ribbon(p,w0,w1=None,mid=None):
    """a line of points -> outline of a stroke of width w0 at its start, mid in the middle, w1 at its end"""
    p=np.asarray(p,np.float32);w1=w0 if w1 is None else w1
    if len(p)<2:return p
    d=np.gradient(p,axis=0);n=np.stack([-d[:,1],d[:,0]],1);n/=np.maximum(1e-3,np.linalg.norm(n,axis=1))[:,None]
    t=np.linspace(0,1,len(p));w=np.interp(t,[0,.5,1],[w0,mid if mid is not None else (w0+w1)/2,w1])[:,None]/2
    return np.concatenate([p+n*w,(p-n*w)[::-1]])
def curve(p,n=8,closed=False):
    """a smooth line (Catmull-Rom) through a few points"""
    p=np.asarray(p,np.float32);k=len(p);q=[]
    for i in range(k if closed else k-1):
        a,b,c,d=(p[(i-1)%k],p[i],p[(i+1)%k],p[(i+2)%k]) if closed else (p[max(0,i-1)],p[i],p[i+1],p[min(k-1,i+2)])
        t=np.linspace(0,1,n,endpoint=False)[:,None];q.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    if not closed:q.append(p[-1:])
    return np.concatenate(q)
class Sheet:
    def __init__(s,w,h,seed=1):
        s.w,s.h,s.seed=w,h,seed;s.C=np.zeros((h,w,6),np.float32);s.even=np.zeros((h,w),np.float32);s.r=np.random.default_rng(seed)
    def mask(s,polys):
        """outline(s) -> (x0,y0,mask 0..1) cropped to the sheet, or None"""
        if not isinstance(polys,list):polys=[polys]
        a=np.concatenate(polys);x0,y0=np.floor(a.min(0)).astype(int)-2;x1,y1=np.ceil(a.max(0)).astype(int)+3
        x0,y0,x1,y1=max(0,x0),max(0,y0),min(s.w,x1),min(s.h,y1)
        if x1<=x0 or y1<=y0:return None
        m=np.zeros((y1-y0,x1-x0),np.uint8);cv2.fillPoly(m,[np.round((p-[x0,y0])*16).astype(np.int32) for p in polys],255,cv2.LINE_AA,4)
        return x0,y0,m.astype(np.float32)/255
    def lay(s,m,t,over=False):
        """draw: m = outline(s) or (x0,y0,mask); t = six pressures, or an array (h,w,6) of them. over=False wipes what was there, True only adds ink"""
        if not isinstance(m,tuple):m=s.mask(m)
        if m is None:return
        x0,y0,a=m
        if x0<0:a=a[:,-x0:];t=t[:,-x0:] if np.ndim(t)==3 else t;x0=0
        if y0<0:a=a[-y0:];t=t[-y0:] if np.ndim(t)==3 else t;y0=0
        h,w=min(a.shape[0],s.h-y0),min(a.shape[1],s.w-x0)
        if h<=0 or w<=0:return
        a=a[:h,:w,None];t=t[:h,:w] if np.ndim(t)==3 else t;R=s.C[y0:y0+h,x0:x0+w]
        if over:np.maximum(R,a*t,out=R)
        else:R+=a*(t-R)
    def line(s,p,w,t,w1=None,mid=None,over=False,wob=0):
        p=np.asarray(p,np.float32)
        if wob:p=p+s.r.normal(0,wob,p.shape)
        s.lay(ribbon(p,w,w1,mid),t,over)
    def pull(s,grain=.88,film=.40,soft=.30,life=.07,wander=.9,slip=1.2,seed=50,quiet=()):
        """sheet.even (0..0.5, one number a pixel) lets the light inks lie smoother there, as on water. print: hand's tremble, uneven pressure, each stone its own tooth and a slightly wrong register; quiet = boxes (small words) where the hand is steady; film = share of the ink that lies as an even skin between the grains -> uint8 RGB"""
        h,w=s.h,s.w;Y,X=np.mgrid[0:h,0:w].astype(np.float32);r=np.random.default_rng(seed)
        dx=noise(h,w,9,seed+1)*wander+noise(h,w,40,seed+2)*wander;dy=noise(h,w,9,seed+3)*wander+noise(h,w,40,seed+4)*wander
        for a,b,c,d in quiet: dx[b:d,a:c]*=.25;dy[b:d,a:c]*=.25
        out=np.ones((h,w,3),np.float32)*PAPER
        out*=1+.012*noise(h,w,3,seed+5)[...,None]
        for i in range(6):
            ox,oy=(0,0) if i==5 else r.uniform(-slip,slip,2)
            c=cv2.remap(s.C[...,i],(X+dx+ox).astype(np.float32),(Y+dy+oy).astype(np.float32),1,borderMode=cv2.BORDER_REPLICATE)
            c=c*(1+life*noise(h,w,26,seed+20+i,3))+np.where((c>.04)&(c<.93),life*.55*noise(h,w,(5,14),seed+30+i),0)
            t=.05+.88*tooth(h,w,seed+60+i,grain);a=np.clip((c-t)/soft+.5,0,1);a*=np.clip(c*30,0,1);a=a*a*(3-2*a);fl=film+(0 if i in(3,5) else 1)*s.even;a=fl*np.clip(c,0,1)+(1-fl)*a
            a*=1-.05*np.clip(noise(h,w,2.2,seed+40+i),0,1.5)
            out*=1-a[...,None]*(1-FILM[i])
        return (np.clip(out,0,1)*255+.5).astype(np.uint8)
