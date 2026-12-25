"""Real ground in Nora's hand: Beach (beach.py) with covers of land, houses with roofs, trees, still water, a night of moon, street lamps and her lantern.
Ground(w,h,px,night=...) -> cover(mask,ramp), houses(...), trees(mask,...), water(sd,colours), foot(kind,...), then print_()"""
import os, sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from beach import *
from geo import M, tiles, merc
import zlib
from world import spaced
RAMP.update({ # dark (blue shade) .. light (sun)
 'mead': ['#2f5068','#4f7a68','#8fa75a','#bcc66e','#e6e49a'], 'marsh':['#40507a','#7a7a70','#b9a257','#dcc273','#f6e6a6'],
 'park': ['#28496a','#3f7466','#76a05e','#a3bf6c','#d6dd94'], 'field':['#4a5684','#8a7f7c','#d0b06c','#ecd290','#fbecb8'],
 'pave': ['#4b5a92','#8a90b8','#d8bf9c','#f3deb6','#fff2d4'], 'quay': ['#4b5a92','#8b93b8','#cfc3b4','#efe4cc','#fff8e6'],
 'snow': ['#4a68a8','#93acd4','#d9dfe6','#f7f2e6','#fffdf4'], 'rock': ['#3c4a7c','#6f7690','#a89c94','#cfc0aa','#efe2c8'],
 'dune': ['#4a5a94','#9a94b4','#e2c08e','#f6dca4','#fff3cc'],
 'roofa':['#5a2540','#93362f','#c94f34','#e4754a','#f8a878'], 'roofb':['#4c2440','#7c3034','#a94335','#cc6045','#eb9068'],
 'roofc':['#262f60','#3f5484','#6480a6','#93abc4','#ccdae0'], 'roofd':['#5c4660','#94705c','#cf9c62','#ecc383','#fce4b0'],
 'roofe':['#4a5a94','#98a0c0','#e4d8c4','#fbf0d8','#fffaec'], 'copp': ['#1c4a5a','#2f7a78','#58a894','#8fcbb0','#d0ecd0'],
 'oak':  ['#33305a','#5e4a55','#94684a','#bf8c58','#e6bd84'], 'bush': ['#1f3f5a','#2f6458','#5a8a50','#88ab5c','#c0d084'],
 'pine': ['#17324e','#1f4e4c','#33705a','#5a9468','#9cc088'], 'hull': ['#3a2340','#7a3a30','#b8653c','#dc9354','#f6c88c'],
 'sail': ['#8a92bd','#c4c4d4','#f0e6d0','#fff6e0','#fffbee'], 'rail': ['#2a2a50','#4a4668','#7a6a72','#a89480','#d4c0a0'],
 'brown':['#3a2238','#5e3338','#8f5040','#b8745a','#dfa98a'], 'slate':['#34325a','#56587c','#7e8198','#a9abb6','#d8d6d2'],
 'stone_':['#3c4468','#686f8a','#a09a98','#c9bfae','#eae0cc'], 'gran': ['#465488','#838bb0','#c4bcb2','#e4dccb','#fbf4e2'],
 'moss': ['#1f3f5a','#386858','#688a4e','#9aa85a','#d0cc84'], 'wetg': ['#2a5470','#4a8274','#7fae62','#aece70','#dcea9c'],
 'straw':['#4a5a80','#7a8870','#b4b864','#dcd884','#f6f0b0'], 'heath':['#3a4668','#6a6a60','#a09058','#ccb878','#eee0a8'], 'gold':['#5a3a4a','#9a6436','#d4952e','#f0bd4c','#ffe49a'],
 'rsnow':['#5a74b0','#a4b8da','#e6e8ea','#fbf6ea','#fffdf6'], 'tram': ['#5a1f3a','#96282f','#cf3f33','#e4654a','#f79a78']})
class Mat:
    """what stands where: one byte a spot, spoken to by names"""
    def __init__(s,a,names=None): s.a=a; s.names=names if names is not None else ['']
    def i(s,n):
        if n not in s.names: s.names.append(n)
        return s.names.index(n)
    def __setitem__(s,k,v): s.a[k]=s.i(v)
    def __getitem__(s,k): return Mat(s.a[k],s.names)
    def __eq__(s,n): return s.a==s.i(n)
    def __array__(s,dtype=None,copy=None): return np.array(s.names)[s.a]
    def there(s,top): return [s.names[i] for i in np.unique(s.a[top])]
    def isin(s,L): return np.isin(s.a,[s.i(n) for n in L])
def smooth(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
class Ground(Beach):
    def __init__(s,w,h,px,seed=7,night=False,lamp=None,tan=.6,moon=(.9,-.35),period=0,base=0):
        super().__init__(w,h,px,seed,tan=tan,lamp=lamp); s.m=Mat(np.zeros((s.H,s.W),np.uint8)); s.win=None; s.flat=False; s.hill=None; s.keep=None; s.night=night; s.covers=[]; s.lights=[]; s.d=None; s.film=None; s.period,s.base=period,base; s.moon=moon; s.F=None
        s.over=[]                                                              # what is drawn with the chalk afterwards
    def mask(s,things,width=None):
        """areas (rings in points) or, with a width, lines -> 0..1"""
        q=np.zeros((s.H,s.W),np.uint8)
        for rs in things:
            rs=[np.int32(np.clip(np.float32(r)*s.k*8,-2e8,2e8)) for r in rs if len(r)>1]
            if not rs: continue
            if width: cv2.polylines(q,rs,False,255,max(1,int(round(width*s.k))),cv2.LINE_AA,3)
            else: cv2.fillPoly(q,rs,255,cv2.LINE_AA,3)
        return np.float32(q)/255
    def sd(s,m): m=np.uint8(m>.5); return (cv2.distanceTransform(m,cv2.DIST_L2,5)-cv2.distanceTransform(1-m,cv2.DIST_L2,5)).astype(np.float32)/s.k
    def cover(s,m,ramp): s.covers.append((np.float32(m),ramp))
    def wrap(s,scale,seed,sx=1.):
        """noise that repeats downward with the foot"""
        T=int(s.period*s.k); r=np.random.default_rng(s.seed*97+seed).normal(size=(T//2,s.W//2)).astype(np.float32); g=scale*s.k/2*.45
        pad=min(T//2,int(4*g)+2); q=np.concatenate([r[-pad:],r,r[:pad]]); q=cv2.GaussianBlur(q,(0,0),sigmaX=max(.4,g*sx),sigmaY=max(.4,g))[pad:pad+T//2]; q/=q.std()*2.2
        q=cv2.resize(np.concatenate([q[-2:],q,q[:2]]),(s.W,T+8),interpolation=cv2.INTER_LINEAR)[4:4+T]; i=(np.arange(s.H)-int(s.base*s.k))%T; return q[i]
    # ---------- houses: roofs with a ridge, each its colour
    def houses(s,rings,mpp,ramps=('roofa','roofb','roofd'),lift=1.,least=3.,big='roofc',flat=()):
        """rings: [(ring, metres high)]"""
        z=np.zeros((s.H,s.W),np.float32); ln=np.zeros((s.H,s.W),np.uint8); idx=np.zeros((s.H,s.W),np.uint8); names=list(ramps)+[big]
        for r,hm in sorted(rings,key=lambda q:-cv2.contourArea(np.float32(q[0]))):
            q=np.int32(np.round(np.float32(r)*s.k*8)); a=cv2.contourArea(np.float32(r)); 
            if a<least: continue
            hh=float(np.clip(hm,3,60))/mpp*lift; c=zlib.crc32(np.int32(np.float32(r).mean(0)/3).tobytes()); i=len(names) if a*mpp*mpp>2600 and hm<22 or a*mpp*mpp>6000 else c%len(ramps)+1
            cv2.fillPoly(z,[q],hh,cv2.LINE_8,3); cv2.fillPoly(idx,[q],i,cv2.LINE_8,3); cv2.polylines(ln,[q],True,255,1,cv2.LINE_8,3)
        m=np.uint8((z>0)&(ln==0)); D=cv2.distanceTransform(m,cv2.DIST_L2,5)/s.k; cap=np.where(idx==len(names),1.1,4.2)
        z=np.where(z>0,z+np.minimum(D,cap)*.62,0); z=cv2.GaussianBlur(z,(0,0),.25*s.k)*(z>0)
        for i,nm in enumerate(names): s.solid(np.where(idx==i+1,z,0),nm)
        s.add-=np.where((ln>0)&(z>0),.13,0).astype(np.float32); s.wall=(z>0)
    def cone(s,x,y,r,h,ramp,sides=0,turn=0,base=0):
        """a tower with a spire, seen from above, h points high at its tip"""
        a_,b_,c_,d_=max(0,int((x-r-1)*s.k)),max(0,int((y-r-1)*s.k)),min(s.W,int((x+r+1)*s.k)+1),min(s.H,int((y+r+1)*s.k)+1)
        if c_-a_<2 or d_-b_<2: return
        w=np.s_[b_:d_,a_:c_]; dx,dy=s.X[w]-x,s.Y[w]-y
        D=np.hypot(dx,dy) if not sides else np.max([dx*np.cos(turn+6.2832*i/sides)+dy*np.sin(turn+6.2832*i/sides) for i in range(sides)],0)
        z=np.where(D<r,base+(h-base)*np.clip(1-D/r,0,1)**.9+.5,0).astype(np.float32); q=(z>s.o[w])&(z>0); s.o[w][q]=z[q]; s.m[w][q]=ramp
    def block(s,quad,h,ramp,ridge=.6):
        p=np.float32(quad); a,b_=np.maximum(0,((p.min(0)-2)*s.k).astype(int)); c,d=((p.max(0)+2)*s.k).astype(int); c,d=min(c,s.W),min(d,s.H)
        if c-a<2 or d-b_<2: return
        m=np.zeros((d-b_,c-a),np.uint8); cv2.fillPoly(m,[np.int32(np.round((p*s.k-[a,b_])*8))],1,cv2.LINE_8,3); D=cv2.distanceTransform(np.pad(m,1),cv2.DIST_L2,5)[1:-1,1:-1]/s.k
        z=np.where(m>0,h+D*ridge,0).astype(np.float32); w=np.s_[b_:d,a:c]; q=(z>s.o[w])&(z>0); s.o[w][q]=z[q]; s.m[w][q]=ramp
    def slab(s,quad,h,mat,z=0): s.block(quad,h+z,mat,0)
    def trees(s,m,step,size,ramps,seed=1,h=1.,free=1.5):
        """bare winter crowns and evergreens, one by one, inside a mask"""
        d=s.sd(m) if m.dtype!=np.bool_ else s.sd(np.float32(m)); q=random.Random(seed); pts=[]
        ny,nx=int(s.h/step)+1,int(s.w/step)+1
        for j in range(ny):
            for i in range(nx):
                x=(i+.5+(j%2)*.5+q.uniform(-.42,.42))*step; y=(j+.5+q.uniform(-.42,.42))*step; u,v=int(x*s.k),int(y*s.k)
                if 0<=u<s.W and 0<=v<s.H and d[v,u]>free: pts.append((x,y,size*q.uniform(.68,1.25),ramps[q.randrange(len(ramps))]))
        s.tree(pts,h,seed); return pts
    def tree(s,pts,h=1.,seed=1):
        nz=s.n(2.6,300+seed); 
        for x,y,r,nm in pts:
            a,b_=max(0,int((x-r*1.3)*s.k)),max(0,int((y-r*1.3)*s.k)); c,d=min(s.W,int((x+r*1.3)*s.k)+1),min(s.H,int((y+r*1.3)*s.k)+1)
            if c-a<2 or d-b_<2: continue
            X,Y=s.X[b_:d,a:c],s.Y[b_:d,a:c]; R=np.hypot(X-x,Y-y)/r*(1+.24*nz[b_:d,a:c]); z=np.where(R<1,(np.sqrt(np.maximum(0,1-R*R))*.75+.35)*r*h+.5*nz[b_:d,a:c]*(r>3),0)
            o=s.o[b_:d,a:c]; w=(z>o)&(z>0); o[w]=z[w]; s.m[b_:d,a:c][w]=nm
    def boat(s,x,y,l,turn,ramp='hull',mast=True):
        w=l*.27; p=[(-.5,-.36),(-.35,-.46),(.05,-.5),(.32,-.32),(.5,0),(.32,.32),(.05,.5),(-.35,.46),(-.5,.36)]
        q=turned([(a*l,b_*w) for a,b_ in p],x,y,turn); m=(s.mask([[q]])>.4).astype(np.uint8); D=cv2.distanceTransform(m,cv2.DIST_L2,5)/s.k
        s.solid(np.where(m>0,2.6-np.clip(D-.8,0,1.2)*.8,0).astype(np.float32),ramp); c=turned([(-.30*l,-.22*w),(-.02*l,-.22*w),(-.02*l,.22*w),(-.30*l,.22*w)],x,y,turn); s.slab(c,3.6,'sail')
        if mast: s.shade(ribbon([(x,y),(x-s.sun[0]*l*.9,y-s.sun[1]*l*.9)],.8,.3),.25,.8); s.over.append(lambda S,x=x,y=y,l=l: S.line(turned([(-.05*l,0),(.42*l,0)],x,y,turn),.8,'#7a3a3a' if not s.night else '#1c2350'))
    # ---------- the still ground below
    def foot(s,kind,edge,fade=0):
        """edge: a line of points, everything below (or right of) it is the still ground; kind: sand marsh quay meadow snow"""
        e=np.float32(curve(edge,10)) if kind!='quay' else np.float32(spaced(np.float32(edge),3.)); s.e=e; f=-s.sd(s.mask([[e]]))
        if kind!='quay': f=f+3.0*s.n(44,70)+2.2*s.n(20,71)+1.1*s.n(8,72)+.5*s.n(3,73)
        s.f=f; s.F=F=smooth(-.4,.6,f); s.kind=kind; s.o=np.where(f>0,0,s.o); s.m[f>0]=''; s.g*=1-F; s.add*=1-F; s.up&=f<=0; s.d=np.where(f>0,-9,s.d) if s.d is not None else None
        s.extra=np.maximum(s.extra*(f<=0),0)
        s.extra=np.maximum(s.extra,(smooth(-6,-.5,f)*(f<0)*.75).astype(np.float32))
        s.covers.append((F,dict(sand='dune',marsh='marsh',quay='quay',meadow='mead',snow='snow')[kind]))
        w=lambda *a: s.wrap(*a)
        if kind=='quay':
            i=((s.Y-s.base)%s.period); st=np.zeros((s.H,s.W),np.float32); row=s.period/8; q=np.random.default_rng(s.seed)
            for r in range(8):
                y=r*row; st=np.maximum(st,np.exp(-(np.minimum(np.abs(i-y),s.period-np.abs(i-y))/.55)**2)); xs=np.cumsum(q.uniform(58,112,int(s.w/58)+2))-q.uniform(0,80)
                for x in xs: st=np.maximum(st,np.exp(-((s.X-x)/.55)**2)*((i>y)&(i<y+row)))
            g=-st*.55+.35*w(30,1)+.10*w(3,2); cop=smooth(0,1,f)*(1-smooth(17,18,f)); u=np.zeros_like(st); L=np.r_[0,np.cumsum(np.hypot(*np.diff(e,axis=0).T))]; near=(f>-1)&(f<20); along=np.zeros_like(f); along[near]=L[cKDTree(e).query(np.stack([s.X[near],s.Y[near]],1))[1]]; j=along%46; u=np.exp(-(np.minimum(j,46-j)/.6)**2)+np.exp(-((f-17.5)/.7)**2)
            s.g+=F*np.where(f<17.5,-1.5*np.clip(u,0,1)+.25*s.n(3,5),g)
        elif kind=='sand': s.g+=F*(.55*np.sin(((s.Y-s.base)/s.period*50*2*np.pi)+2.2*w(60,1)+1.2*w(20,2))*np.clip(.30+.5*w(70,3),0,.8)+.35*w(6,4)); 
        elif kind=='snow': s.g+=F*(1.1*w(50,1)+.35*w(12,2,2.)+.12*w(3,3))
        else: s.g+=F*(.30*w(3,1,.5)+.45*w(10,2)+.5*w(44,3))
        s.pale=dict(sand=.36,marsh=.52,quay=.42,meadow=.58,snow=.30)[kind]*F
    # ---------- the light, the colours
    def cast_(s,sun,tan,reach=120):
        H=np.where(s.up,0,s.o)+np.where(s.o>0,0,s.g); S=H; top=np.full_like(S,-99.); n=int(reach*s.k)
        for i in range(1,n,1 if n<500 else 2):
            if S.max()-i/s.k*tan<-2: break
            np.maximum(top,cv2.warpAffine(S,np.float32([[1,0,-sun[0]*i],[0,1,-sun[1]*i]]),(s.W,s.H),flags=cv2.INTER_LINEAR,borderValue=0)-i/s.k*tan,out=top)
        return cv2.GaussianBlur(np.clip((top-S)/.9,0,1),(0,0),.35*s.k)*(~s.up)
    def paint_(s):
        if not s.win or s.F is None: return s.paint1()
        import copy; r,c=int(s.win[1]*s.k),int(s.win[0]*s.k); w=np.s_[:r,:c]; A=copy.copy(s); B=copy.copy(s); A.H,A.W=r,c; A.win=B.win=None      # the place in its window, the still ground alone, joined along the edge
        for n in ('g','o','extra','up','add','X','Y','d','hill'):
            v=getattr(s,n); setattr(A,n,v[w] if v is not None else None)
        A.m=Mat(s.m.a[w],s.m.names); A.covers=[(m[w],n) for m,n in s.covers if m is not s.F]; A.F=None; A.dim=None
        B.covers=[q for q in s.covers if q[0] is s.F]; B.flat=True; B.d=B.hill=None; B.o=np.zeros_like(s.o); B.up=np.zeros_like(s.up); B.add=B.o
        out=B.paint1(); F=s.F[w][...,None]; out[w]=A.paint1()*(1-F)+out[w]*F; return out
    def shade(s,shape,soft=.6,k=1.):
        P=[np.float32(p) for p in crayon.several(shape)]; z=np.concatenate(P); a,b_=np.maximum(0,((z.min(0)-3*soft-1)*s.k).astype(int)); c,d=((z.max(0)+3*soft+2)*s.k).astype(int); c,d=min(c,s.W),min(d,s.H)
        if c-a<2 or d-b_<2: return
        im=np.zeros((d-b_,c-a),np.uint8)
        for p in P: cv2.fillPoly(im,[np.int32((p*s.k-[a,b_])*16)],255,cv2.LINE_AA,4)
        w=np.s_[b_:d,a:c]; s.extra[w]=np.maximum(s.extra[w],cv2.GaussianBlur(np.float32(im)/255,(0,0),soft*s.k)*k)
    def paint1(s):
        sun=s.moon if s.night else s.sun; n=math.hypot(*sun); sun=(sun[0]/n,sun[1]/n); cast=np.maximum(s.cast_(sun,s.tan),s.extra*(~s.up)) if not s.flat else s.extra*1.
        def lam(h,sg): gy,gx=np.gradient(cv2.GaussianBlur(h,(0,0),sg*s.k)); return -(gx*sun[0]+gy*sun[1])*s.k
        o,g=s.o,s.g; top=o>0
        t=np.where(top,.56+np.clip(lam(o,.32),-1.3,1.3)*.36,.63+np.clip(lam(g,.42),-1.3,1.3)*.40+np.clip(cv2.GaussianBlur(g,(0,0),.4*s.k),-3,0)*.125)+s.add
        nz=.035*s.n(70,1)+.02*s.n(11,2)
        if s.F is not None: nz=nz*(1-s.F)+s.F*(.030*s.wrap(80,11)+(.014 if not s.night else .004)*s.wrap(11,12))
        t=np.where(top,t,t+nz)
        if s.hill is not None: hx,hy=np.gradient(s.hill)[::-1]; t=t+np.clip(-(hx*sun[0]+hy*sun[1]*1.6)*s.k*.9,-.30,.24)*np.where(top&~s.m.isin(['oak','pine','bush','gold']),.4,1)*(1 if s.F is None else 1-s.F)*(1 if s.d is None else (s.d<0))
        t=np.clip(t,0,1); t=np.where(top,t*(1-.55*cast),np.minimum(t,1-.80*cast)) if not s.night else t
        def ramp(name,v):
            c=np.float32([crayon.to_lab(rgb(q)) for q in RAMP[name]]); f=np.clip(v,0,1)*4; f=np.floor(f)+np.clip((f-np.floor(f)-.5)*1.7+.5,0,1); f=np.clip(f,0,4); i=np.minimum(f.astype(int),3); u=(f-i)[...,None]; return c[i]*(1-u)+c[i+1]*u
        foot=None; cv=s.covers; C=np.zeros(t.shape+(3,),np.float32) if cv and cv[0][0].min()>.99 or s.flat else ramp('sand',t)
        for m,nm in cv:
            if s.F is not None and m is s.F: foot=nm; continue
            q=m>.003; m_=m[q][:,None]; C[q]=C[q]*(1-m_)+ramp(nm,t[q])*m_
        if s.d is not None: C=s.still(C,cast)
        if foot:
            c=ramp(foot,t); pl=(s.pale*(1-.9*cast))[...,None]; c=c*(1-pl)+crayon.to_lab(rgb({'snow':'#fffaf0','quay':'#fbf0da','sand':'#fdeccb','marsh':'#f9ecc0','mead':'#eef0bd'}.get(foot,'#fdeccb')))*pl; C=C*(1-s.F[...,None])+c*s.F[...,None]
        for nm in s.m.there(top) if top.any() else []: q=(s.m==nm)&top; C[q]=ramp(nm,t[q])
        if getattr(s,'ink',None) is not None: a=(s.ink*(0. if s.night else .93)*~top)[...,None]; C=C*(1-a)+(crayon.to_lab(rgb('#54305a'))*.8+C*.2)*a
        c=crayon.from_lab(C); return (s.dusk(c,cast) if s.night else np.clip(c,0,1))
    def still(s,C,cast):
        """water: clear at the edge, deep in the middle, wind and light on it. s.d = points from the shore, s.film=(edge, middle, deep, glint)"""
        d=s.d; lab=lambda c: crayon.to_lab(rgb(c)); f=[lab(c) for c in s.film]; q=lambda a:a[...,None]; surf=getattr(s,'surf',1.); far=getattr(s,'far',55.)
        wob=1.5*s.n(34,51)+1.1*s.n(13,52); a=np.clip(d/6,0,1); b_=smooth(3,far,d+7*s.n(60,53)); w=f[0]*q(1-a)+f[1]*q(a); w=w*q(1-b_)+f[2]*q(b_)
        r=np.clip(np.sin(d/3.1+wob),0,1)**4*np.clip(1-d/34,0,1)*np.clip(.55+.7*s.n(30,54),0,1); w=w+(f[3]-w)*q(r*.55*surf)
        v=s.n((2.0,9.0),55) if False else np.sin((s.Y*1.0+s.X*.22)/2.3+3.2*s.n(26,56)+1.6*s.n(9,57)); wind=np.clip(v,0,1)**5*np.clip(.15+1.1*s.n(48,58),0,1)*smooth(6,26,d); w=w+(f[3]-w)*q(wind*.42)
        w=w+(lab('#24407c')-w)*q(cast*.55); e=np.clip(1-np.abs(d-.9)/1.1,0,1)*np.clip(.62+.7*s.n(9,59),0,1); w=w+(lab('#fffaf0')-w)*q(e*.75*surf*(1-.6*cast))
        a=np.clip(d/.8+.2,0,1); return C*q(1-a)+w*q(a)
    def dusk(s,c,cast):
        """before dawn: full moon low, first blue; street lamps lie on the ground, her lantern is the warm one"""
        a=np.power(np.clip(c,0,1),2.2); I=np.zeros((s.H,s.W),np.float32); gy,gx=np.gradient(cv2.GaussianBlur(np.where(s.o>0,s.o,0),(0,0),.5*s.k)); top=s.o>0
        for x,y,r,k in s.lights:
            R=r*3; a0,b0,a1,b1=max(0,int((x-R)*s.k)),max(0,int((y-R)*s.k)),min(s.W,int((x+R)*s.k)),min(s.H,int((y+R)*s.k))
            if a1<=a0 or b1<=b0: continue
            sl=np.s_[b0:b1,a0:a1]; X,Y=s.X[sl]-x,s.Y[sl]-y; D=np.hypot(X,Y); i=k/(1+(D/(r*.5))**2.4)*np.clip(1.4-D/(r*2.1),0,1)
            I[sl]+=np.where(top[sl],i*.5,i)
        if s.lamp:
            L=s.lamp; D=np.hypot(s.X-L[0],s.Y-L[1]); i=1.0/(1+(D/(L[3]*.46))**2.3)*np.clip(1.25-D/(L[3]*3.0),0,1); face=np.clip(.45-(gx*(L[0]-s.X)+gy*(L[1]-s.Y))/(D+4)*s.k*.55,0,1.25); I+=np.where(top,i*face,i)*(1-.4*cast*top)
        fk=s.F if s.F is not None else 0; I*=1-(1 if getattr(s,'dimall',False) else fk)*smooth(s.dim[0],s.dim[1],s.Y) if getattr(s,'dim',None) else 1
        moon=np.where(top,np.clip(.75+(gx*-.9+gy*.35)*s.k*-.0+.35,.25,1.5),1.)*(1-.55*cast); g_=(a@np.float32([.3,.55,.15]))[...,None]; s.I=I
        wet=smooth(0,2,s.d)[...,None] if s.d is not None else 0
        lin=(a*.45+g_*.55)*np.float32([.085,.165,.40])*moon[...,None]*(1+.10*wet)+a*np.float32([2.1,1.18,.50])*(I*(1-.35*np.squeeze(wet)))[...,None]+np.float32([.006,.014,.046]); return s.deep(lin,fk)
    def deep(s,lin,fk):
        """the still ground of the night: dark enough for cream words"""
        c=np.power(np.clip(lin/(1+.25*lin),0,1),1/2.2).astype(np.float32); k=(np.squeeze(fk)*.30*(1-np.clip(s.I*3,0,1)))[...,None] if s.F is not None and getattr(s,'words_on',False) else 0; return c*(1-k)+np.float32([.035,.055,.165])*k
    def print_(s,seed=3):
        c=s.paint_()
        if s.k!=s.px: c=cv2.resize(c,(s.w*s.px,s.h*s.px),interpolation=cv2.INTER_AREA)
        S=crayon.Sheet(s.w,s.h,px=s.px,seed=seed,inks=INKN if s.night else INKG,light=(1,-.1)); S.night=False
        S.area(box(0,0,s.w,s.h),c,along=6,mark=.8,length=7,rough=.05); s.plain=c; s.c0=S.C.copy()
        for f in s.over: f(S)
        return S
INKG=INKS; INKN=['#f9b84e','#c8553c','#5f8fd0','#2c4796','#a8736a','#14163a']

def dusky(im,I=.62):
    """a cut piece (rgba 0..1) as it is before dawn"""
    a=np.power(np.clip(im[...,:3],0,1),2.2); g_=(a@np.float32([.3,.55,.15]))[...,None]; lin=(a*.45+g_*.55)*np.float32([.085,.165,.40])*1.2+a*np.float32([2.1,1.45,.80])*I+np.float32([.006,.014,.046])
    return np.dstack([np.power(np.clip(lin/(1+.25*lin),0,1),1/2.2),im[...,3]]).astype(np.float32)
def lifted(A,B,soft=.045):
    """what is in picture A and not in B, as rgba 0..1 on clear ground"""
    d=A-B; d=np.sign(d)*np.maximum(0,np.abs(d)-soft*.35); a=np.maximum(d/np.maximum(1-B,.02),-d/np.maximum(B,.02)).max(-1); a=np.clip(a*1.12,0,1); a=a*np.clip((a-.10)/.16,0,1)*(cv2.GaussianBlur(a.astype(np.float32),(0,0),2.2)>.05); q=np.maximum(a,1e-3)[...,None]
    return np.dstack([np.clip((A-(1-q)*B)/q,0,1),a]).astype(np.float32)
