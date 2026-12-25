"""brush.py: the gouache engine. Everything that lays paint. sRGB floats 0..1.
Canvas: .c colour (h,w,3), .h paint thickness, .g paper grain.
lay()      one brush mark along a polyline
region()   paints a picture 'ref' inside 'mask' with strokes along its form, large to small
tubes()/mix(): the palette, and the nearest colour that can be mixed from it
finish()   raking light on the thickness, paper grain"""
import numpy as np, cv2, math
from numba import njit
cv2.setNumThreads(1)

class Canvas:
    def __init__(s,w,h,ground=(.80,.74,.63),seed=1):
        r=np.random.default_rng(seed); s.w,s.h_=w,h
        s.c=np.ones((h,w,3),np.float32)*np.array(ground,np.float32); s.h=np.zeros((h,w),np.float32)
        g=cv2.GaussianBlur(r.random((h,w)).astype(np.float32),(0,0),1.1)+.7*cv2.GaussianBlur(r.random((h,w)).astype(np.float32),(0,0),2.4)*1.6
        g=(g-g.mean())/g.std(); s.g=np.clip(.5+g*.22,0,1).astype(np.float32); s.r=r
    def copy(s): 
        import copy; return copy.deepcopy(s)

@njit(cache=True,fastmath=True)
def _h(i,j,s):
    n=(i*374761393+j*668265263+s*1274126177)&0x7fffffff
    n=((n^(n>>13))*1274126177)&0x7fffffff
    return ((n^(n>>16))&0xffff)/65535.0
@njit(cache=True,fastmath=True)
def _n(x,y,s):
    i=math.floor(x);j=math.floor(y);fx=x-i;fy=y-j;fx=fx*fx*(3-2*fx);fy=fy*fy*(3-2*fy);i=int(i);j=int(j)
    return (_h(i,j,s)*(1-fx)+_h(i+1,j,s)*fx)*(1-fy)+(_h(i,j+1,s)*(1-fx)+_h(i+1,j+1,s)*fx)*fy

@njit(cache=True,fastmath=True)
def _lay(C,H,G,P,W,r,g,b,seed,dry,streak,op,rag,clip,cl):
    n=P.shape[0];h=C.shape[0];w=C.shape[1]
    wm=W.max()+2
    x0=max(0,int(P[:,0].min()-wm));x1=min(w,int(P[:,0].max()+wm)+2);y0=max(0,int(P[:,1].min()-wm));y1=min(h,int(P[:,1].max()+wm)+2)
    if x1<=x0 or y1<=y0: return
    L=np.zeros(n)
    for i in range(1,n): L[i]=L[i-1]+math.hypot(P[i,0]-P[i-1,0],P[i,1]-P[i-1,1])
    T=max(L[n-1],1e-3); nb=max(2.0,wm/1.5)
    for y in range(y0,y1):
        for x in range(x0,x1):
            if cl and clip[y,x]<.02: continue
            best=1e9;bs=0.;bd=0.;bw=1.
            for i in range(n-1):
                ax=P[i,0];ay=P[i,1];dx=P[i+1,0]-ax;dy=P[i+1,1]-ay;q=dx*dx+dy*dy
                if q<1e-9: continue
                t=((x-ax)*dx+(y-ay)*dy)/q
                tt=min(1.,max(0.,t));ex=x-ax-tt*dx;ey=y-ay-tt*dy;d=math.hypot(ex,ey)
                ww=W[i]+(W[i+1]-W[i])*tt
                if d-ww<best:
                    best=d-ww;bw=ww;bs=L[i]+tt*math.sqrt(q);bd=(dx*ey-dy*ex)/math.sqrt(q)
                    if (t<0 and i==0): bs=t*math.sqrt(q)
                    if (t>1 and i==n-2): bs=T+(t-1)*math.sqrt(q)
            if best>1.0: continue
            u=bd/max(bw,.5); br=_n((u+1)*nb*.5+7.3,bs/38.,seed); b2=_n((u+1)*nb*1.1,bs/90.,seed+5)
            bb=.6*br+.4*b2
            wob=(_n(bs/9.,3.1 if u>0 else 9.7,seed+9)-.5)*min(2.2,bw*.22)
            a=min(1.,max(0.,.5-best-wob-.3))
            if a<=0: continue
            s=bs/T
            # ragged end: each bristle lifts at its own place
            e=T+bw*.5-rag*min(1.,T/(2*bw))*bw*2.2*bb
            if bs>e: a*=max(0.,1-(bs-e)/1.5)
            f=-bw*.55+rag*min(1.,T/(2*bw))*bw*.7*b2
            if bs<f: a*=max(0.,1-(f-bs)/1.2)
            k=dry*min(1.,max(0.,s))**1.4*min(1.,T/(3*bw))
            if k>0:
                v=.55*bb+.45*G[y,x]; a*=min(1.,max(0.,(v-k*.85+.06)/.10))
            a*=op
            if cl: a*=clip[y,x]
            if a<=.003: continue
            rim=max(0.,1-abs(best+.8)/1.6)*min(1.,bw/5)
            end=max(0.,1-abs(bs-T)/(bw*.6+1))*.5
            m=1+streak*(bb-.5)*2-.035*rim+.02*end
            C[y,x,0]+=(min(1.,r*m)-C[y,x,0])*a;C[y,x,1]+=(min(1.,g*m)-C[y,x,1])*a;C[y,x,2]+=(min(1.,b*m)-C[y,x,2])*a
            H[y,x]+=(min(1.4,.35+bb*.5+.5*rim+.3*end)*min(1.,bw/6+.3)-H[y,x])*a

_no=np.zeros((1,1),np.float32)
def lay(cv,pts,w,col,seed=None,dry=.0,streak=.07,op=1.,rag=.5,clip=None,taper=(.7,1,.8),smooth=True):
    """One mark. pts: 2+ points; w: half width in px (or one per point); col: sRGB; dry 0..1: runs out over the paper; rag: ragged end; clip: soft mask."""
    P=np.asarray(pts,np.float64)
    if smooth and len(P)>2:
        t=np.linspace(0,1,len(P));q=np.linspace(0,1,max(8,len(P)*4)); 
        from scipy.interpolate import make_interp_spline
        P=make_interp_spline(t,P,k=min(2,len(P)-1))(q)
    n=len(P); W=np.interp(np.linspace(0,1,n),np.linspace(0,1,len(taper)),taper)*w if np.isscalar(w) else np.interp(np.linspace(0,1,n),np.linspace(0,1,len(w)),w)
    if seed is None: seed=int(cv.r.integers(1<<20))
    _lay(cv.c,cv.h,cv.g,P,W.astype(np.float64),*[float(v) for v in col],seed,dry,streak,op,rag,_no if clip is None else clip,clip is not None)

@njit(cache=True,fastmath=True)
def _trace(x,y,th,L,step,R,thr,bend,M,h,w,out):
    """walks both ways along the field and stops where the colour changes"""
    n=0;xi=int(x);yi=int(y);r0=R[yi,xi,0];g0=R[yi,xi,1];b0=R[yi,xi,2]
    k=max(1,int(L*.5/step)); buf=np.zeros((2,k+1,2));cnt=np.zeros(2,np.int64)
    for sgn in range(2):
        px=x;py=y;a=th[yi,xi]+(math.pi if sgn else 0.)
        for i in range(k):
            px+=math.cos(a)*step;py+=math.sin(a)*step
            ix=int(px);iy=int(py)
            if ix<0 or iy<0 or ix>=w or iy>=h: break
            if M[iy,ix]<.3: break
            d=abs(R[iy,ix,0]-r0)+abs(R[iy,ix,1]-g0)+abs(R[iy,ix,2]-b0)
            if d>thr: break
            buf[sgn,i,0]=px;buf[sgn,i,1]=py;cnt[sgn]+=1
            na=th[iy,ix]
            if math.cos(na-a)<0: na+=math.pi
            da=math.atan2(math.sin(na-a),math.cos(na-a)); a+=da*.5+bend*step
    for i in range(cnt[1]-1,-1,-1): out[n,0]=buf[1,i,0];out[n,1]=buf[1,i,1];n+=1
    out[n,0]=x;out[n,1]=y;n+=1
    for i in range(cnt[0]): out[n,0]=buf[0,i,0];out[n,1]=buf[0,i,1];n+=1
    return n

@njit(cache=True,fastmath=True)
def _many(C,Hh,G,X,Y,hw,L,th,R,thr,M,cols,seeds,bends,wj,dry,streak,op,rag,clip,cl):
    h=C.shape[0];w=C.shape[1];out=np.zeros((64,2))
    for k in range(X.shape[0]):
        n=_trace(X[k],Y[k],th,L[k],max(2.,L[k]/12),R,thr,bends[k],M,h,w,out)
        ww=hw*wj[k]
        if n<2:
            xi=int(X[k]);yi=int(Y[k]);a=th[yi,xi];out[0,0]=X[k]-math.cos(a)*ww*.5;out[0,1]=Y[k]-math.sin(a)*ww*.5;out[1,0]=X[k]+math.cos(a)*ww*.5;out[1,1]=Y[k]+math.sin(a)*ww*.5;n=2;ww*=.8
        W=np.zeros(n)
        for i in range(n):
            t=i/(n-1); W[i]=ww*(.72+.28*math.sin(math.pi*min(1.,t*1.25)))
        _lay(C,Hh,G,out[:n].copy(),W,cols[k,0],cols[k,1],cols[k,2],seeds[k],dry,streak,op,rag,clip,cl)

def field(ref,sig,theta=0.,trust=1.,coh0=.15):
    """Direction along the form: smoothed structure tensor of ref; where it says little, theta (number or array)."""
    g=cv2.cvtColor(ref.astype(np.float32),cv2.COLOR_RGB2GRAY); g=cv2.GaussianBlur(g,(0,0),max(1,sig*.3))
    gx=cv2.Sobel(g,cv2.CV_32F,1,0);gy=cv2.Sobel(g,cv2.CV_32F,0,1);B=lambda a:cv2.GaussianBlur(a,(0,0),sig)
    a,b,c=B(gx*gx),B(gx*gy),B(gy*gy); e=np.sqrt((a-c)**2+4*b*b)+1e-9; co=e/(a+c+1e-7)
    ph=.5*np.arctan2(2*b,a-c)+np.pi/2; k=np.clip((co-coh0)/.35,0,1)*trust*np.clip((a+c)/(np.percentile(a+c,60)+1e-9),0,1)
    vx=np.cos(2*ph)*k+np.cos(2*np.asarray(theta))*(1-k); vy=np.sin(2*ph)*k+np.sin(2*np.asarray(theta))*(1-k)
    return (.5*np.arctan2(vy,vx)).astype(np.float32)

# ---------- palette
TUBES=dict(white=(.965,.95,.91),naples=(.93,.80,.55),ochre=(.80,.58,.22),gold=(.89,.62,.10),sienna=(.60,.29,.13),red=(.76,.17,.12),rose=(.66,.35,.36),
           ultra=(.13,.20,.50),cerulean=(.20,.50,.72),olive=(.33,.37,.13),viridian=(.08,.33,.30),umber=(.25,.17,.13),payne=(.12,.16,.23))
def _lab(a): return cv2.cvtColor(np.asarray(a,np.float32).reshape(1,-1,3),cv2.COLOR_RGB2LAB)[0]
def tubes(t=TUBES):
    """All that two tubes and white give, mixed as paint (geometric mean), and a KD tree in Lab to find the nearest."""
    from scipy.spatial import cKDTree
    k=[np.array(v) for v in t.values()]; W=k[0]; out=[]
    for i in range(len(k)):
        for j in range(i,len(k)):
            for f in (0,.2,.4,.6,.8,1):
                m=np.exp((1-f)*np.log(k[i])+f*np.log(k[j]))
                for q in (0,.15,.3,.45,.6,.75,.88): out.append(m*(1-q)+W*q if q<.5 else np.exp((1-q)*np.log(m)+q*np.log(W))*.5+.5*(m*(1-q)+W*q))
    out=np.unique(np.round(np.array(out),3),axis=0).astype(np.float32); return out,cKDTree(_lab(out))
_pal=None
def mix(col,pull=.75):
    """col (n,3) drawn towards the nearest colour of the palette"""
    global _pal
    if _pal is None:_pal=tubes()
    col=np.clip(np.asarray(col,np.float32).reshape(-1,3),0,1); i=_pal[1].query(_lab(col))[1]
    return col*(1-pull)+_pal[0][i]*pull

def region(cv,ref,mask,sizes=(20,9,4),ratio=5,theta=0.,trust=1.,thr=.28,err=(0,.07,.09),dry=(.15,.25,.4),streak=.07,jit=.03,hue=.02,dens=1.,op=1.,rag=.5,interest=None,clip=None,sig=None,seed=0,bend=.012,order=None,pull=.75,spill=.35):
    """Paints ref (h,w,3) inside mask, a pass for each half width in sizes: first everywhere, then only where the picture still differs by err.
    ratio: length/width. theta: direction where the photograph says nothing. interest (h,w) 0..1: where small strokes may go. spill: how far beyond the mask a stroke may begin (soft edges). clip: hard frisket."""
    r=np.random.default_rng(seed+11); H,W=mask.shape
    ys,xs=np.where(mask>.3)
    if len(ys)==0: return
    pad=int(max(sizes)*3); y0,y1,x0,x1=max(0,ys.min()-pad),min(H,ys.max()+pad+1),max(0,xs.min()-pad),min(W,xs.max()+pad+1)
    S=(slice(y0,y1),slice(x0,x1)); R=np.ascontiguousarray(ref[S].astype(np.float32)); M=np.ascontiguousarray(mask[S].astype(np.float32)); C=np.ascontiguousarray(cv.c[S]);Hh=np.ascontiguousarray(cv.h[S]);G=np.ascontiguousarray(cv.g[S])
    cl=None if clip is None else np.ascontiguousarray(clip[S].astype(np.float32)); th0=np.broadcast_to(np.asarray(theta,np.float32),mask.shape)[S]
    I=None if interest is None else interest[S]
    E=pad if (y0==0 or x0==0 or y1==H or x1==W) else 0   # at the border of the sheet the brush runs over its edge
    if E:
        bd=lambda a,t=cv2.BORDER_REPLICATE:np.ascontiguousarray(cv2.copyMakeBorder(np.ascontiguousarray(a),E,E,E,E,t))
        R,M,C,Hh,G=map(bd,(R,M,C,Hh,G)); th0=bd(np.array(th0)); cl=None if cl is None else bd(cl); I=None if I is None else bd(I)
    m3=np.clip(M,0,1)
    for k,hw in enumerate(sizes):
        s=max(.8,hw*.45); w_=cv2.GaussianBlur(m3,(0,0),s)+1e-3; B=cv2.GaussianBlur(R*m3[...,None],(0,0),s)/w_[...,None]
        if B.ndim==2: B=B[...,None]
        th=field(B,sig or hw*1.6,th0,trust)
        st=hw*1.15/math.sqrt(dens); gy,gx=np.mgrid[st/2:M.shape[0]:st,st/2:M.shape[1]:st*1.5]
        X=(gx+r.uniform(-.5,.5,gx.shape)*st*1.5).ravel().clip(0,M.shape[1]-1.01);Y=(gy+r.uniform(-.5,.5,gy.shape)*st).ravel().clip(0,M.shape[0]-1.01); xi=X.astype(int);yi=Y.astype(int)
        ok=M[yi,xi]>spill
        e=err[min(k,len(err)-1)]
        if e>0:
            D=cv2.GaussianBlur(np.abs(C-B).sum(2),(0,0),hw*.6); q=D[yi,xi]>e*3*(1 if I is None else 1/np.clip(I[yi,xi],.05,1)); ok&=q
        X,Y,xi,yi=X[ok],Y[ok],xi[ok],yi[ok]
        if len(X)==0: continue
        c=B[yi,xi]; c=mix(c,pull); n=len(X)
        c=c*(1+r.normal(0,jit,(n,1)))+r.normal(0,hue*.5,(n,3))*np.array([1,.4,1])
        o=r.permutation(n) if order is None else np.argsort((c.sum(1) if order=='dark' else -c.sum(1) if order=='light' else Y)+r.normal(0,.25 if order!='far' else 15,n))
        _many(C,Hh,G,X[o].astype(float),Y[o].astype(float),float(hw),(hw*2*ratio*r.uniform(.55,1.3,n)).clip(2,None),th,B,thr,M,np.clip(c[o],0,1).astype(float),r.integers(1,1<<20,n),r.normal(0,bend,n)/max(1,hw/6),r.uniform(.7,1.2,n),dry[min(k,len(dry)-1)],streak,op,rag,_no if cl is None else cl,cl is not None)
    if E: C=C[E:-E,E:-E];Hh=Hh[E:-E,E:-E]
    cv.c[S]=C;cv.h[S]=Hh

def dabs(cv,X,Y,A,L,Wd,cols,dry=.1,streak=.06,op=1.,rag=.4,clip=None,bend=0.):
    """Many short marks: centre X,Y, angle A, length L, half width Wd, colour (n,3)"""
    r=cv.r;n=len(X);A=np.broadcast_to(A,n);L=np.broadcast_to(L,n);Wd=np.broadcast_to(Wd,n);b=r.normal(0,1,n)*bend
    for i in range(n):
        d=np.array([math.cos(A[i]),math.sin(A[i])]);q=np.array([-d[1],d[0]])*b[i]*L[i];p=np.array([X[i],Y[i]])
        P=np.array([p-d*L[i]/2,p-d*L[i]*.17+q*.8,p+d*L[i]*.17+q,p+d*L[i]/2])
        _lay(cv.c,cv.h,cv.g,P,Wd[i]*np.array([.6,1,.95,.55]),*[float(v) for v in cols[i]],int(r.integers(1<<20)),dry,streak,op,rag,_no if clip is None else clip,clip is not None)

def round_(P,k=2,q=.22):
    """corners of a polygon cut off k times: a drawn outline"""
    P=np.asarray(P,np.float64)
    for _ in range(k): N=np.roll(P,-1,0); P=np.stack([P*(1-q)+N*q,P*q+N*(1-q)],1).reshape(-1,2)
    return P
def poly(shape,pts,soft=.8,wob=0,seed=0):
    """soft mask of a polygon; wob: px of hand tremor along its edge"""
    P=np.asarray(pts,np.float64)
    if wob:
        r=np.random.default_rng(seed);Q=[]
        for a,b in zip(P,np.roll(P,-1,0)):
            m=max(2,int(np.hypot(*(b-a))/14)); Q+= [a+(b-a)*t for t in np.arange(m)/m]
        P=np.array(Q)+cv2.GaussianBlur(r.normal(0,1,(len(Q),2)),(1,3),0,sigmaY=1.)*wob*1.6
    m=np.zeros(shape,np.uint8); cv2.fillPoly(m,[np.round(P*16).astype(np.int32)],255,cv2.LINE_AA,4); m=m.astype(np.float32)/255
    return cv2.GaussianBlur(m,(0,0),soft) if soft else m

def finish(cv,relief=.03,grain=.022):
    """Raking light from the upper right over the thickness of the paint, and the tooth of the paper. Returns uint8 rgb."""
    h=cv2.GaussianBlur(cv.h,(0,0),.7); gx=cv2.Sobel(h,cv2.CV_32F,1,0,ksize=3)/4;gy=cv2.Sobel(h,cv2.CV_32F,0,1,ksize=3)/4
    l=1+np.clip((-gx+gy)*relief*4,-.09,.09)+(cv.g-.5)*grain*2
    return (np.clip(cv.c*l[...,None],0,1)*255+.5).astype(np.uint8)
