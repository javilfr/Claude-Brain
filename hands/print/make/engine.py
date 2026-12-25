"""A colour print from photographs: every thing is cut into nested blocks, every ink has one plate, the plates are printed light to dark.
All sizes are in points; S is pixels per point."""
import numpy as np, cv2, os
from PIL import Image
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAPER=(242,234,216)
INKS=dict(pale=(172,205,212),gold=(226,160,44),stone=(150,146,158),green=(70,110,92),red=(188,66,42),blue=(44,104,146),night=(20,36,58))
ORDER=list(INKS)                      # light to dark: the order of printing

def noise(h,w,scale,seed,octaves=1):
    """smooth noise, about -1..1, features `scale` pixels wide"""
    r=np.random.default_rng(seed); out=np.zeros((h,w),np.float32); a=1
    for o in range(octaves):
        s=max(1.,scale/2**o); g=r.standard_normal((int(h/s)+4,int(w/s)+4)).astype(np.float32)
        out+=a*cv2.resize(g,(int(g.shape[1]*s),int(g.shape[0]*s)),interpolation=cv2.INTER_CUBIC)[:h,:w]; a*=.5
    return out/out.std()/2

def direction(tone,sigma,along=None,pull=0.):
    """unit vectors along the form (structure tensor of `tone`, smoothed over sigma); `along`=(x,y) with weight `pull` is mixed in"""
    g=cv2.GaussianBlur(tone,(0,0),max(1,sigma/4)); gx=cv2.Sobel(g,cv2.CV_32F,1,0); gy=cv2.Sobel(g,cv2.CV_32F,0,1)
    b=lambda a:cv2.GaussianBlur(a,(0,0),sigma); xx,yy,xy=b(gx*gx),b(gy*gy),b(gx*gy); n=xx+yy+1e-6
    c,s=(xx-yy)/n,2*xy/n                                    # doubled angle of the gradient
    if along is not None:
        t=2*np.arctan2(along[1],along[0])+np.pi; c=c*(1-pull)+pull*np.cos(t); s=s*(1-pull)+pull*np.sin(t)
    t=np.arctan2(s,c)/2+np.pi/2
    return np.cos(t).astype(np.float32),np.sin(t).astype(np.float32)

def gouges(vx,vy,gap,length,seed=1):
    """the field the gouge follows, -1..1: strokes `gap` pixels apart and about `length` long, along (vx,vy); a threshold over it gives tapered marks"""
    h,w=vx.shape; r=np.random.default_rng(seed).standard_normal((h,w)).astype(np.float32)
    n=cv2.GaussianBlur(r,(0,0),gap*.33)-cv2.GaussianBlur(r,(0,0),gap*.66); n/=n.std()
    X,Y=np.meshgrid(np.arange(w,dtype=np.float32),np.arange(h,dtype=np.float32)); acc=n.copy(); step=max(1.,gap*.45); k=max(2,int(length/2/step)); tot=1.
    for sgn in (1,-1):
        x,y=X.copy(),Y.copy(); px,py=vx*sgn,vy*sgn
        for i in range(k):
            x+=px*step; y+=py*step; f=1-(i+1)/(k+1)
            acc+=f*cv2.remap(n,x,y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT); tot+=f
            if i<k-1:
                ax=cv2.remap(vx,x,y,cv2.INTER_NEAREST,borderMode=cv2.BORDER_REPLICATE); ay=cv2.remap(vy,x,y,cv2.INTER_NEAREST,borderMode=cv2.BORDER_REPLICATE)
                d=np.where(ax*px+ay*py<0,-1,1).astype(np.float32); px,py=ax*d,ay*d
    acc/=np.sqrt(cv2.GaussianBlur(acc*acc,(0,0),gap*3))+1e-3
    return np.clip(acc/2,-1,1)

def knife(mask,least,facet,smooth):
    """a ragged mask -> the shape a knife leaves: specks and holes under `least` px² gone, outline smoothed, then small straight facets; soft 0..1 edge"""
    m=(mask>.5).astype(np.uint8)
    for v in (1,0):
        n,l,st,_=cv2.connectedComponentsWithStats((m==v).astype(np.uint8),connectivity=4); bad=np.zeros(n,bool); bad[1:]=st[1:,4]<least; m[bad[l]]=1-v
    if smooth>0: m=(cv2.GaussianBlur(m.astype(np.float32),(0,0),smooth)>.5).astype(np.uint8)
    p=cv2.copyMakeBorder(m,2,2,2,2,cv2.BORDER_REPLICATE)
    big=cv2.resize(cv2.GaussianBlur(p.astype(np.float32),(0,0),.8),None,fx=2,fy=2,interpolation=cv2.INTER_LINEAR)
    cs,_=cv2.findContours((big>.5).astype(np.uint8),cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE)
    out=np.zeros(big.shape,np.uint8); P=[cv2.approxPolyDP(c,facet*2,True) for c in cs]; P=[c for c in P if len(c)>2]
    if P: cv2.fillPoly(out,P,255)
    return cv2.resize(out,(p.shape[1],p.shape[0]),interpolation=cv2.INTER_AREA)[2:-2,2:-2].astype(np.float32)/255

def lab(a): return cv2.cvtColor((np.asarray(a,np.float32)/255).reshape(-1,1,3) if np.ndim(a)<3 else a.astype(np.float32)/255,cv2.COLOR_RGB2LAB)

def block_cut(rgb,mask,kinds,S,calm=1.,amp=.16,gap=2.,length=16.,least=2.,facet=.22,smooth=.35,form=5.,along=None,pull=0.,stretch=(2,98),seed=1,shade=0.):
    """One thing -> its blocks {ink: coverage}.
    kinds: list of (reference colour or None, [(ink, below), ...]); each pixel goes to the kind with the nearest reference colour, and there
    every ink is printed where the tone (0 dark..1 light within the thing) lies under `below`.  Between two inks: gouge marks of strength `amp`."""
    h,w=mask.shape; on=mask>.5; a=rgb.copy()
    for _ in range(2): a=cv2.bilateralFilter(a,0,28*calm,max(1.,1.1*S*calm))
    L=lab(a); t=L[...,0]; lo,hi=np.percentile(t[on],stretch); t=np.clip((t-lo)/(hi-lo+1e-3),0,1)
    t=np.where(on,t,cv2.GaussianBlur(np.where(on,t,.5).astype(np.float32),(0,0),4*S)).astype(np.float32)
    if shade: t=t-shade*np.clip(((np.arange(h)/h)[:,None]*.85+(1-np.arange(w)/w)[None]*.3)-.42,-.12,1).astype(np.float32)      # a round thing, the light from the right above
    vx,vy=direction(t,form*S,along,pull); G=gouges(vx,vy,gap*S,length*S,seed); T=t+amp*G
    refs=[k[0] for k in kinds]
    if len(kinds)>1:
        C=lab(np.array(refs,np.float32)).reshape(-1,3); W=np.array([.5,1.3,1.3],np.float32)
        who=np.argmin(np.stack([(((L-c)*W)**2).sum(2) for c in C]),0).astype(np.uint8); who=cv2.medianBlur(who,max(3,int(S*1.2)|1))
    else: who=np.zeros((h,w),np.uint8)
    out={}
    for i,(_,blocks,*own) in enumerate(kinds):
        if own and (on&(who==i)).sum()>50:      # its own contrast: a face is judged against itself
            q=on&(who==i); a0,a1=np.percentile(t[q],(3,97)); T=np.where(who==i,np.clip((t-a0)/(a1-a0+1e-3),0,1)+amp*G,T)
        for ink,below in blocks:
            out.setdefault(ink,np.zeros((h,w),bool)); out[ink]|=(who==i)&(T<below)
    edge=knife(mask,least*S*S*4,facet*S,smooth*S)
    return {k:np.minimum(knife(v&on|((~on)&(cv2.dilate((v&on).astype(np.uint8),np.ones((3,3),np.uint8))>0)),least*S*S,facet*S,smooth*S),edge) for k,v in out.items()},edge

class Press:
    """The plates of one print.  lay() puts a thing down: it cuts away what stood behind it, with a hair of bare paper round it."""
    def __init__(s,w,h,S): s.w,s.h,s.S=int(w*S),int(h*S),S; s.P={k:np.zeros((s.h,s.w),np.float32) for k in ORDER}
    def lay(s,blocks,edge,x,y,rim=.6,ragged=None):
        """x,y: upper left corner in points; rim: bare paper around, in points"""
        x,y=int(round(x*s.S)),int(round(y*s.S)); h,w=edge.shape; pad=int(np.ceil(rim*s.S))+1
        e=cv2.copyMakeBorder(edge,pad,pad,pad,pad,cv2.BORDER_CONSTANT); 
        if rim>0: r=rim*s.S; k=int(np.ceil(r))*2+1; yy,xx=np.mgrid[:k,:k]-k//2; e=cv2.dilate(e,((xx**2+yy**2)<=r*r+.6).astype(np.uint8))
        def put(dst,src,x,y,f):
            H,W=src.shape; a,b,c,d=max(0,x),max(0,y),min(s.w,x+W),min(s.h,y+H)
            if a<c and b<d: dst[b:d,a:c]=f(dst[b:d,a:c],src[b-y:d-y,a-x:c-x])
        for k in ORDER:
            put(s.P[k],e,x-pad,y-pad,lambda o,n:o*(1-n))
            if k in blocks: put(s.P[k],blocks[k],x,y,np.maximum)
    def pull(s,seed=4,off=.35,edge=.5):
        """printed sheet, uint8 RGB: each plate a hair off its place, edges a little uneven, the ink thinner in places"""
        h,w,S=s.h,s.w,s.S; r=np.random.default_rng(seed); X,Y=np.meshgrid(np.arange(w,dtype=np.float32),np.arange(h,dtype=np.float32))
        paper=np.array(PAPER,np.float32)/255; fib=noise(h,w,1.6*S,seed,2)*.5+noise(h,w,.5*S,seed+1)*.6
        out=paper*(1+.012*fib[...,None])
        for i,k in enumerate(ORDER):
            dx,dy=r.uniform(-off,off,2)*S if k!='night' else (0,0)
            wob=noise(h,w,5*S,seed+10+i)*edge*.35*S*.5; wob=wob.astype(np.float32); m=cv2.remap(s.P[k],(X+dx+wob).astype(np.float32),(Y+dy+np.roll(wob,int(9*S),0)).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
            grain=noise(h,w,.55*S,seed+30+i,2); lay=noise(h,w,34*S,seed+50+i,2)
            m=np.clip(m*(1.0+.0*lay)-.0,0,1)*np.clip(.955+.012*lay-.09*np.maximum(0,grain-.5),0,1)
            ink=np.array(INKS[k],np.float32)/255; under=out/paper
            out=out*(1-m[...,None])+m[...,None]*ink*(.86+.14*under)
        return (np.clip(out,0,1)*255+.5).astype(np.uint8)

def cut(name,width=None,height=None,S=1,flip=False,turn=0,squash=1.):
    """a cut-out at the size it has in the picture (points): rgb, mask"""
    im=Image.open(f'{R}/cut/{name}.png')
    if flip: im=im.transpose(0)
    if turn: im=im.rotate(turn,expand=True,resample=Image.BICUBIC); im=im.crop(im.getchannel('A').getbbox())
    k=(width*S/im.width) if width else height*S/im.height
    a=np.asarray(im).astype(np.float32); al=a[...,3:]/255; a[...,:3]*=al
    size=(max(2,round(im.width*k)),max(2,round(im.height*k*squash))); a=cv2.resize(a,size,interpolation=cv2.INTER_AREA if k<1 else cv2.INTER_CUBIC)
    m=np.clip(a[...,3]/255,0,1); rgb=np.clip(a[...,:3]/np.maximum(m,.05)[...,None],0,255)
    if (m<.5).any():      # colour of the thing carried a little beyond its edge
        b=cv2.GaussianBlur(a[...,:3],(0,0),2*S)/np.maximum(cv2.GaussianBlur(m,(0,0),2*S),.02)[...,None]; rgb=np.where(m[...,None]>.5,rgb,np.clip(b,0,255))
    return rgb.astype(np.uint8),m
