"""stitch.py: threads laid on cloth. Everything here serves any subject.

lay(canvas, S)                 draws stitches one after another, each a raised thread (shadow, body, sheen, twist)
stitch(...) / pack             one stitch as a row of numbers: x0 y0 cx cy x1 y1 width r g b gloss
flow(img, sigma, given)        direction of the threads out of a picture (edge tangent flow)
fill(img, mask, ang, ...)      long and short stitch over an area, colours and edges from a picture
split_line(pts, ...)           outline in split stitch along a line
satin(poly, angle, ...)        satin stitch over a shape
knot(x, y, r, col)             French knot
threads(img, n) / Threads      a box of n thread colours, nearest thread for a colour
linen(h, w, field)             dyed woven cloth
"""
import numpy as np, cv2, math
from numba import njit
N=11
LIGHT=np.array([-.5,-.62,.6]);LIGHT/=np.linalg.norm(LIGHT)

@njit(cache=True,fastmath=True)
def _lay(C,S,lx,ly,lz,depth):
    """C h×w×3 float 0..1, changed in place; S n×11."""
    H,W,_=C.shape; hx,hy,hz=lx,ly,lz+1.; q=math.sqrt(hx*hx+hy*hy+hz*hz); hx/=q;hy/=q;hz/=q
    px=np.empty(9);py=np.empty(9)
    for i in range(S.shape[0]):
        x0,y0,cx,cy,x1,y1,w,r,g,b,gl=S[i]
        rad=w*.5; m=8; L=0.
        for k in range(m+1):
            t=k/m;a=(1-t)*(1-t);bb=2*t*(1-t);c=t*t
            px[k]=a*x0+bb*cx+c*x1;py[k]=a*y0+bb*cy+c*y1
            if k: L+=math.hypot(px[k]-px[k-1],py[k]-py[k-1])
        if L<.5: continue
        so=max(.8,w*.28)
        for ps in range(2):
            ox=so*.75 if ps==0 else 0.; oy=so if ps==0 else 0.; R=rad+(so*.8 if ps==0 else 0.)
            ax=max(0,int(px[:m+1].min()+ox-R-1.5));bx=min(W-1,int(px[:m+1].max()+ox+R+2))
            ay=max(0,int(py[:m+1].min()+oy-R-1.5));by=min(H-1,int(py[:m+1].max()+oy+R+2))
            for y in range(ay,by+1):
                for x in range(ax,bx+1):
                    X=x-ox;Y=y-oy;bd=1e9;bt=0.;bs=0.;tx=1.;ty=0.
                    for k in range(m):
                        dx=px[k+1]-px[k];dy=py[k+1]-py[k];l2=dx*dx+dy*dy+1e-9
                        u=((X-px[k])*dx+(Y-py[k])*dy)/l2
                        u=0. if u<0 else (1. if u>1 else u)
                        ex=X-px[k]-u*dx;ey=Y-py[k]-u*dy;d=ex*ex+ey*ey
                        if d<bd:
                            bd=d;bt=(k+u)/m;l=math.sqrt(l2);tx=dx/l;ty=dy/l;bs=ex*-ty+ey*tx
                    d=math.sqrt(bd)
                    e=min(bt,1-bt)*L/(w+.01); tp=1. if e>1.1 else .55+.45*e/1.1
                    Rr=rad*tp
                    if ps==0:
                        cv=(Rr+so*.8-d)/(so*1.6); cv=0. if cv<0 else (1. if cv>1 else cv)
                        if cv>0:
                            f=1-depth*cv*cv
                            C[y,x,0]*=f;C[y,x,1]*=f;C[y,x,2]*=f+(1-f)*.12
                    else:
                        cv=Rr+.5-d; cv=0. if cv<0 else (1. if cv>1 else cv)
                        if cv<=0: continue
                        v=bs/(Rr+.35); v=-1. if v<-1 else (1. if v>1 else v)
                        hh=math.sqrt(1-v*v*.94); nx=-ty*v;ny=tx*v
                        df=nx*lx+ny*ly+hh*lz
                        ph=(.5-bt)*1.15; cp=math.cos(ph);tz=math.sin(ph)
                        th=tx*cp*hx+ty*cp*hy+tz*hz
                        sp=1-th*th; sp=sp*sp*sp; sp=sp*sp*sp
                        nh=nx*hx+ny*hy+hh*hz; nh=0. if nh<0 else nh
                        sp*=nh**10
                        tw=math.sin(6.2832*(bt*L/(w*1.15)+v*.42)) if w>2.6 else 0.
                        sh=.70+.52*(df if df>0 else 0.)+.045*tw
                        s=gl*sp*(.8+.3*tw)
                        for c,col in ((0,r),(1,g),(2,b)):
                            val=col*sh+s*(.45+.55*col)
                            C[y,x,c]=C[y,x,c]*(1-cv)+(val if val<1 else 1.)*cv

def lay(C,S,depth=.42):
    """Draw the stitches S (list of arrays or one n×11 array) on the canvas C in their order."""
    if isinstance(S,(list,tuple)):
        S=[np.atleast_2d(s) for s in S if len(s)]
        if not S: return C
        S=np.concatenate(S)
    if len(S): _lay(C,np.ascontiguousarray(S,dtype=np.float64),*LIGHT,depth)
    return C

def stitch(x0,y0,x1,y1,w,col,bend=0.,gloss=.35):
    """One stitch; bend = sideways sag in parts of its length."""
    mx,my=(x0+x1)/2,(y0+y1)/2;dx,dy=x1-x0,y1-y0
    return np.array([x0,y0,mx-dy*bend*2,my+dx*bend*2,x1,y1,w,col[0],col[1],col[2],gloss])

def knot(x,y,r,col,gloss=.4,rng=np.random):
    """French knot: three short turns wound over one another."""
    a=rng.uniform(0,3.14);o=[]
    for k in range(3):
        t=a+k*1.05;c,s=math.cos(t),math.sin(t)
        o.append(stitch(x-c*r*.8,y-s*r*.8,x+c*r*.8,y+s*r*.8,r*1.25,np.array(col)*(.86+.09*k),.28,gloss))
    return np.array(o)

def flow(img,sigma=6,given=None,power=None):
    """Edge tangent flow. img h×w×3 float. given: (angle map, weight map) from your own knowledge of how it grows.
    Returns angle map (radians, thread direction)."""
    g=cv2.GaussianBlur(img.astype(np.float32),(0,0),1.6)
    J=[0,0,0]
    for c in range(3):
        gx=cv2.Scharr(g[...,c],-1,1,0);gy=cv2.Scharr(g[...,c],-1,0,1)
        J[0]=J[0]+gx*gx;J[1]=J[1]+gy*gy;J[2]=J[2]+gx*gy
    a,b,c=[cv2.GaussianBlur(j,(0,0),sigma) for j in J]
    X=-(a-b);Y=-2*c                      # doubled angle of the tangent
    if given is not None:
        m=np.sqrt(X*X+Y*Y)+1e-9; k=np.minimum(1,m/np.percentile(m,80))
        ga,gw=given; X=X/m*k*(1-gw)+np.cos(2*ga)*gw; Y=Y/m*k*(1-gw)+np.sin(2*ga)*gw
    return .5*np.arctan2(Y,X)

class Threads:
    """A box of threads. pick(colours n×3, rng, loose) gives the nearest thread, now and then the second nearest."""
    def __init__(s,cols):
        s.rgb=np.asarray(cols,np.float32);s.lab=s._lab(s.rgb)
    @staticmethod
    def _lab(c): return cv2.cvtColor(np.asarray(c,np.float32).reshape(-1,1,3),cv2.COLOR_RGB2LAB).reshape(-1,3)
    def pick(s,c,rng,loose=2.5):
        L=s._lab(np.clip(c,0,1))+rng.normal(0,loose,(len(c),3))
        o=np.empty(len(c),int)
        for k in range(0,len(c),20000): o[k:k+20000]=((L[k:k+20000,None]-s.lab[None])**2).sum(2).argmin(1)
        return s.rgb[o]

def threads(img,n=40,extra=(),seed=3):
    """n thread colours out of a picture h×w×3 or a list of colours n×3 (k-means in Lab, rare strong colours counted more)."""
    p=(img if img.ndim==2 else cv2.resize(img,(160,int(160*img.shape[0]/img.shape[1])),interpolation=cv2.INTER_AREA)).astype(np.float32).reshape(-1,1,3)
    L=cv2.cvtColor(p,cv2.COLOR_RGB2LAB).reshape(-1,3)
    ch=np.hypot(L[:,1],L[:,2]);rng=np.random.default_rng(seed)
    L=L[rng.choice(len(L),12000,p=(ch+6)/(ch+6).sum())]
    cv2.setRNGSeed(seed)
    _,_,c=cv2.kmeans(L,n-len(extra),None,(3,60,.2),2,cv2.KMEANS_PP_CENTERS)
    c=cv2.cvtColor(c.reshape(-1,1,3),cv2.COLOR_LAB2RGB).reshape(-1,3)
    return Threads(np.vstack([c]+[np.atleast_2d(e) for e in extra]))

@njit(cache=True,fastmath=True)
def _trace(img,mask,ang,P,L,thr,step):
    """Follow the flow from every point both ways until the length is reached, the area ends or the colour changes."""
    H,W=mask.shape;n=len(P);O=np.zeros((n,6))
    for i in range(n):
        x,y=P[i];iy,ix=int(y),int(x);c0=img[iy,ix,0];c1=img[iy,ix,1];c2=img[iy,ix,2];a0=ang[iy,ix]
        for s in range(2):
            X,Y=x,y;a=a0+(math.pi if s else 0.);dx,dy=math.cos(a),math.sin(a);l=0.;turn=0.
            while l<L[i]*.5:
                nx=X+dx*step;ny=Y+dy*step;jx,jy=int(nx),int(ny)
                if jx<0 or jy<0 or jx>=W or jy>=H: 
                    X=nx;Y=ny;break
                if mask[jy,jx]<.5: break
                if abs(img[jy,jx,0]-c0)+abs(img[jy,jx,1]-c1)+abs(img[jy,jx,2]-c2)>thr and l>step*1.5: break
                b=ang[jy,jx];ex,ey=math.cos(b),math.sin(b)
                if ex*dx+ey*dy<0: ex=-ex;ey=-ey
                turn+=1-(ex*dx+ey*dy)
                if turn>.12: break
                dx,dy=ex,ey;X,Y=nx,ny;l+=step
            O[i,s*4]=X;O[i,s*4+1]=Y
        O[i,2]=x;O[i,3]=y
    return O

def points(mask,dens,rng):
    """Evenly scattered points in a mask; dens = map or number, points for each pixel."""
    H,W=mask.shape;d=np.broadcast_to(np.asarray(dens,np.float32),(H,W))
    g=max(1.,1/math.sqrt(max(d.max(),1e-9)))
    yy,xx=np.mgrid[0:H/g,0:W/g];n=yy.size
    y=((yy.ravel()+rng.uniform(0,1,n))*g);x=((xx.ravel()+rng.uniform(0,1,n))*g)
    k=(y<H)&(x<W);y,x=y[k],x[k];iy,ix=y.astype(int),x.astype(int)
    k=(mask[iy,ix]>.5)&(rng.uniform(0,1,len(x))<d[iy,ix]*g*g)
    return np.stack([x[k],y[k]],1)

def fill(img,mask,ang,box,rng,w=6.,length=46.,cover=2.2,thr=.42,gloss=.35,loose=2.5,vary=.035,order=None,need=None,angj=.05,soft=2.):
    """Long and short stitch over an area. img: the picture that gives colours; mask: where; ang: flow map;
    box: Threads; cover: how many layers of thread; need: map 0..1, where it is worth stitching (second, finer passes);
    order: 'up' (lower stitches last), 'down', or None for chance. Returns stitches."""
    im=cv2.GaussianBlur(img.astype(np.float32),(0,0),max(.6,w/soft/1.6))
    dens=cover/(w*length*.8)
    if need is not None: dens=need.astype(np.float32)*dens
    P=points(mask,dens,rng)
    if not len(P): return np.zeros((0,N))
    A=ang.astype(np.float32)
    if angj:
        nz=cv2.resize(rng.normal(0,1,(mask.shape[0]//24+2,mask.shape[1]//24+2)).astype(np.float32),mask.shape[::-1],interpolation=cv2.INTER_CUBIC)
        A=A+nz*angj
    L=length*rng.uniform(.55,1.35,len(P))
    O=_trace(im,mask.astype(np.float32),A,P,L,thr,max(1.5,w*.4))
    c=im[P[:,1].astype(int),P[:,0].astype(int)]
    c=box.pick(c,rng,loose)*(1+rng.normal(0,vary,(len(P),1)))
    x0,y0,x1,y1=O[:,0],O[:,1],O[:,4],O[:,5]
    cx=2*O[:,2]-.5*(x0+x1);cy=2*O[:,3]-.5*(y0+y1)
    # the middle point is where the seed lay only if both halves are equal: pull it to the chord otherwise
    l0=np.hypot(x0-O[:,2],y0-O[:,3]);l1=np.hypot(x1-O[:,2],y1-O[:,3]);k=np.clip(np.minimum(l0,l1)/(np.maximum(l0,l1)+1e-6),0,1)
    cx=cx*k+(1-k)*.5*(x0+x1);cy=cy*k+(1-k)*.5*(y0+y1)
    S=np.stack([x0,y0,cx,cy,x1,y1,w*rng.uniform(.82,1.18,len(P)),c[:,0],c[:,1],c[:,2],np.full(len(P),gloss)],1)
    S=S[np.hypot(x1-x0,y1-y0)>w*1.1]
    if order=='up': S=S[np.argsort((S[:,1]+S[:,5])*.5+rng.normal(0,length*.35,len(S)))]
    elif order=='down': S=S[np.argsort(-(S[:,1]+S[:,5])*.5+rng.normal(0,length*.35,len(S)))]
    return S

def split_line(pts,w,col,seg=22,gloss=.4,rng=np.random,taper=0):
    """Split stitch along a line of points (n×2): stitches that begin inside the one before."""
    p=np.asarray(pts,float);d=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]
    if d[-1]<2: return np.zeros((0,N))
    n=max(1,int(round(d[-1]/seg)));o=[]
    f=lambda s:(np.interp(s,d,p[:,0]),np.interp(s,d,p[:,1]))
    for k in range(n):
        a,b=k/n*d[-1],(k+1.28)/n*d[-1];b=min(b,d[-1]);x0,y0=f(a);x1,y1=f(b);mx,my=f((a+b)/2)
        c=np.asarray(col)*(1+rng.uniform(-.04,.04))
        o.append([x0,y0,2*mx-.5*(x0+x1),2*my-.5*(y0+y1),x1,y1,w*(1-taper*k/n),c[0],c[1],c[2],gloss])
    return np.array(o)

def satin(mask,angle,w,col,rng=np.random,gloss=.55,pitch=.72,shade=None,over=1.,jitter=.8,maxlen=None):
    """Satin stitch: parallel threads from edge to edge of a mask (h×w bool). angle in radians.
    col: colour, or shade(x,y)->colour. maxlen: longer runs are parted (long and short)."""
    H,W=mask.shape;ys,xs=np.nonzero(mask)
    if not len(xs): return np.zeros((0,N))
    c,s=math.cos(angle),math.sin(angle);v=-xs*s+ys*c;cx,cy=xs.mean(),ys.mean();o=[]
    R=math.hypot(xs.max()-xs.min(),ys.max()-ys.min())/2+4;t=np.arange(-R,R,.5)
    v0=-cx*s+cy*c
    for q in np.arange(v.min(),v.max()+.1,w*pitch):
        X=cx-s*(q-v0)+c*t;Y=cy+c*(q-v0)+s*t;ix=np.clip(X.astype(int),0,W-1);iy=np.clip(Y.astype(int),0,H-1)
        m=mask[iy,ix]&(X>=0)&(Y>=0)&(X<W)&(Y<H);e=np.flatnonzero(np.diff(np.r_[0,m.astype(int),0]))
        for a,b in zip(e[::2],e[1::2]):
            if (b-a)*.5<w*.5: continue
            ta,tb=t[a]-over-rng.uniform(0,jitter),t[min(b,len(t)-1)]+over+rng.uniform(0,jitter)
            cuts=[ta,tb]
            if maxlen and tb-ta>maxlen*1.4:
                k=int(np.ceil((tb-ta)/maxlen));cuts=[ta]+sorted(ta+(tb-ta)*(np.arange(1,k)+rng.uniform(-.38,.38,k-1))/k)+[tb]
            for f,g in zip(cuts[:-1],cuts[1:]):
                if len(cuts)>2: f-=w*.7;g+=w*.7
                x0,y0,x1,y1=cx-s*(q-v0)+c*f,cy+c*(q-v0)+s*f,cx-s*(q-v0)+c*g,cy+c*(q-v0)+s*g
                cc=np.asarray(shade((x0+x1)/2,(y0+y1)/2) if shade else col)*(1+rng.uniform(-.03,.03))
                o.append(stitch(x0,y0,x1,y1,w*rng.uniform(.92,1.08),cc,rng.uniform(-.012,.012),gloss))
    return np.array(o) if o else np.zeros((0,N))

def linen(h,w,field,rng,pitch=5.,strength=.16):
    """Woven cloth dyed with the colours of field (h×w×3)."""
    y,x=np.mgrid[0:h,0:w].astype(np.float32)
    def wob(sx,sy,a):
        n=rng.normal(0,1,(int(h/sy)+3,int(w/sx)+3)).astype(np.float32);return cv2.resize(n,(w,h),interpolation=cv2.INTER_CUBIC)*a
    X=(x+wob(60,160,1.1))/pitch;Y=(y+wob(160,60,1.1))/pitch
    ov=((np.floor(X)+np.floor(Y))%2)
    fx=np.abs((X%1)-.5)*2;fy=np.abs((Y%1)-.5)*2
    warp=(1-fx**2.2)*(.72+.28*(1-fy**2));weft=(1-fy**2.2)*(.72+.28*(1-fx**2))
    hgt=np.where(ov>0,warp,weft)
    slubx=cv2.resize(rng.normal(0,1,(h//160+2,int(w/pitch)+2)).astype(np.float32),(w,h),interpolation=cv2.INTER_NEAREST)
    sluby=cv2.resize(rng.normal(0,1,(int(h/pitch)+2,w//160+2)).astype(np.float32),(w,h),interpolation=cv2.INTER_NEAREST)
    slubx=cv2.GaussianBlur(slubx,(0,0),1,sigmaY=60);sluby=cv2.GaussianBlur(sluby,(0,0),60,sigmaY=1)
    t=(hgt-.55)*strength+np.where(ov>0,slubx,sluby)*.02
    return np.clip(field*(1+t[...,None]),0,1).astype(np.float32)
