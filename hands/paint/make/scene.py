"""scene.py: Buttermere, an October afternoon, painted. Each function lays one thing on the canvas; places are arguments, so phone and desk are two compositions of one world."""
import os
from brush import *
from letters import write,width
from PIL import Image
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
def load(n,mode='RGB'): return np.asarray(Image.open(os.path.join(D,n)).convert(mode)).astype(np.float32)/255
def warp(im,w,h,A):
    """im placed on a w,h canvas; A 2x3 from source px to canvas px"""
    return cv2.warpAffine(im,np.array(A,np.float32),(w,h),flags=cv2.INTER_CUBIC if abs(A[0][0])>=1 else cv2.INTER_AREA,borderMode=cv2.BORDER_REPLICATE)
def noise(h,w,s,seed,sy=None):
    r=np.random.default_rng(seed);k=8 if s>24 else 1; n=cv2.GaussianBlur(r.normal(0,1,(h//k+2,w//k+2)).astype(np.float32),(0,0),s/k,sigmaY=(sy or s)/k); n=cv2.resize(n,(w,h),interpolation=cv2.INTER_CUBIC) if k>1 else n[:h,:w]; return n/n.std()
def planes(l,cuts,cols,wob=0.,seed=0):
    """A photograph's light and dark brought to a few flat tones: l (h,w), cuts between them, a colour for each."""
    if wob: l=l+noise(*l.shape,7,seed)*wob
    i=np.digitize(l,cuts); return np.asarray(cols,np.float32)[i]
def vgrad(h,stops):
    y=np.arange(h);k=[s[0] for s in stops];c=np.array([s[1] for s in stops]); return np.stack([np.interp(y,k,c[:,j]) for j in range(3)],1).astype(np.float32)[:,None,:]
class View:
    """a window of the canvas, for small things that need a frisket of their own"""
    def __init__(s,cv,x0,y0,x1,y1): x0,y0=max(0,int(x0)),max(0,int(y0)); s.x,s.y=x0,y0; S=(slice(y0,int(max(y0+1,min(cv.c.shape[0],y1)))),slice(x0,int(max(x0+1,min(cv.c.shape[1],x1))))); s.S=S;s.k=cv; s.c=np.ascontiguousarray(cv.c[S]);s.h=np.ascontiguousarray(cv.h[S]);s.g=np.ascontiguousarray(cv.g[S]);s.r=cv.r; s.shape=s.c.shape[:2]
    def back(s): s.k.c[s.S]=s.c; s.k.h[s.S]=s.h

def sky(cv,yh,stops):
    h,w=cv.c.shape[:2]; R=np.broadcast_to(vgrad(h,stops),(h,w,3)).copy(); R*=1+.02*noise(h,w,160,3,60)[...,None]
    m=np.zeros((h,w),np.float32);m[:yh+20]=1
    th=.12*noise(h,w,150,5)
    region(cv,R,m,(46,34),ratio=4.2,theta=th,trust=0,err=(0,0),dry=(.1,.32),streak=.022,jit=.012,hue=.008,seed=1,rag=.8,dens=1.1,thr=9,pull=.35)

def clouds(cv,src,A,cols,cuts=(.34,.5,.62,.74,.86),fade=None,sizes=(20,10,5),flip=True,seed=0,lim=None):
    """Cumulus after a photograph: what is not blue there is cloud; five tones; base lost in the sky. fade (y0,y1): where it dissolves."""
    h,w=cv.c.shape[:2]; im=src[:,::-1].copy() if flip else src
    im=warp(im,w,h,A); l=im.mean(2); white=im[...,0]/(im[...,2]+1e-3)
    m=np.clip((white-.70)/.13,0,1)*cv2.warpAffine(np.ones(src.shape[:2],np.float32),np.array(A,np.float32),(w,h))
    if lim is not None: m*=lim
    if fade: m*=np.clip((fade[1]-np.arange(h))/(fade[1]-fade[0]),0,1)[:,None]
    m=cv2.GaussianBlur(m,(0,0),3); lo,hi=np.percentile(l[m>.6],[3,97]) if (m>.6).any() else (0,1); l=(l-lo)/(hi-lo)
    mm=(m>.75).astype(np.float32)+1e-3; l=cv2.GaussianBlur(l*mm,(0,0),4.5)/cv2.GaussianBlur(mm,(0,0),4.5); R=planes(l,cuts,cols,.02,seed)
    R=cv2.GaussianBlur(R,(0,0),1.2)
    region(cv,R,(m>.45).astype(np.float32),sizes,ratio=2.3,theta=-.3,trust=.9,err=(0,.045,.05),thr=.16,dry=(.45,.3,.35),streak=.02,jit=.012,hue=.008,seed=seed+3,rag=.5,spill=.6,pull=.35)
    return m

def fells(cv,X0,YS,sx,sy,yh,ridge=None):
    """Fleetwith Pike and the fell on its left, after fell.jpg: its x 655,y 138 is the summit, its y 325 the shore"""
    h,w=cv.c.shape[:2]; im=load('src/fell.jpg'); A=[[sx,0,X0],[0,sy,YS-325*sy]]
    L=warp(im,w,h,A)
    # skyline: from the photograph, column by column
    blue=(im[...,2]>.5)&(im[...,2]>im[...,0]*.98); top=np.array([next((y for y in range(90,320) if not blue[y:y+4,x].any()),320) for x in range(1024)])
    top=np.where((np.arange(1024)>440)&(np.arange(1024)<520),np.maximum(top,235),top)
    top=cv2.medianBlur(top.astype(np.float32).reshape(1,-1),5)[0]
    xs=(np.arange(w)-X0)/sx; ty=YS+(np.interp(xs,np.arange(1024),top)-325)*sy; yy=np.arange(h)[:,None]
    ty=ty+1.5*np.interp(np.arange(w),np.arange(0,w,9),np.random.default_rng(1).normal(0,1,len(range(0,w,9))))
    land=((yy>ty)&(yy<YS)).astype(np.float32)
    px=(xs); peak=np.clip((yy*0+px-503+ (yy-YS)/sy*-.05),0,1) # right of the pass: the Pike
    far=(px>806)
    if ridge is not None:
        m0=poly((h,w),ridge,.6,1.6,4); region(cv,np.broadcast_to(np.array((.47,.57,.72),np.float32),(h,w,3)),m0*(yy<YS),(11,5),ratio=3,theta=.5,trust=0,err=(0,.05),thr=.3,streak=.03,dry=(.1,.2),seed=6)
        for a,b in zip(ridge[1:-1:2],ridge[2:-1:2]): lay(cv,[(a[0]+2,a[1]+5),(a[0]+(b[0]-a[0])*.7,a[1]+(b[1]-a[1])*.5+38)],6,(.60,.68,.78),dry=.7,clip=m0)
    m=land*far[None,:]; R=np.broadcast_to(np.array((.45,.55,.70),np.float32),(h,w,3)).copy(); R=np.where((noise(h,w,16,8,30)>.35)[...,None],np.array((.54,.62,.72),np.float32),R)
    region(cv,R,m,(13,6),ratio=3,theta=.35,trust=.2,err=(0,.05),thr=.1,streak=.03,dry=(.1,.2),seed=5)
    l=cv2.GaussianBlur(L.mean(2),(0,0),1.6); l=l+.6*(l-cv2.GaussianBlur(l,(0,0),14)); sat=L[...,0]-L[...,2]
    cutsP=(.17,.25,.32,.39,.48); P=[(.23,.28,.43),(.31,.35,.49),(.44,.41,.46),(.61,.49,.36),(.74,.62,.37),(.86,.76,.49)]
    cutsF=(.21,.31,.41,.49,.57); F=[(.31,.31,.37),(.43,.36,.33),(.60,.44,.27),(.73,.56,.27),(.81,.68,.34),(.90,.80,.50)]
    RP=planes(l,cutsP,P,.012,2);RF=planes(l,cutsF,F,.012,3)
    isP=(px>500)[None,:]&(yy<YS)
    R=np.where(isP[...,None],RP,RF); g=np.clip((L[...,1]-L[...,0])*7,0,1)[...,None]; R=R*(1-g*.55)+g*.55*np.array((.60,.64,.30))
    R=R*.92+L*.08; air=np.where(isP,.08,.02)[...,None]; R=(R*(1-air)+air*np.array((.62,.72,.84))).astype(np.float32)
    u=(land>.5); cv.c[u]=np.where(isP[...,None],np.array((.36,.38,.46),np.float32),np.array((.55,.43,.27),np.float32))[u] if isP.shape==u.shape else cv.c[u]
    slope=np.where(isP,np.where(px[None,:]<655,-.95,.62),.62).astype(np.float32)
    for mm,sd in ((land*isP*(~far)[None,:],21),(land*(~isP),22)):
        region(cv,R,mm.astype(np.float32),(17,7.5,3.4),ratio=3.6,theta=slope,trust=.8,err=(0,.035,.045),thr=.11,dry=(.1,.25,.5),streak=.03,jit=.025,hue=.018,seed=sd,rag=.6,pull=.6,clip=cv2.GaussianBlur(land,(0,0),1.))
    return ty,land

def bank(cv,YS,x0,x1,seed=0,h_=46):
    """the green fields at the head of the lake, with walls, hedges and small round trees"""
    r=np.random.default_rng(seed)
    for k in range(70):
        x=r.uniform(x0,x1);y=YS-r.uniform(3,h_); c=[(.62,.66,.30),(.72,.70,.36),(.50,.56,.26),(.80,.74,.42)][r.integers(4)]
        lay(cv,[(x-r.uniform(30,70),y+r.normal(0,2)),(x,y-2),(x+r.uniform(30,70),y+r.normal(0,2))],r.uniform(3,7),mix(c)[0],dry=.3,streak=.03)
    for k in range(5):
        y=YS-r.uniform(12,h_-6); x=r.uniform(x0,x1); lay(cv,[(x,y),(x+r.uniform(60,140),y+r.normal(0,8))],1.5,(.42,.40,.38),dry=.5)
    for k in range(int((x1-x0)/17)):
        x=r.uniform(x0,x1);y=YS-r.choice([4,6,24,38])+r.normal(0,2);s=r.uniform(7,17); c=np.array([(.33,.37,.16),(.55,.36,.16),(.70,.48,.16),(.24,.31,.20),(.46,.30,.18)][r.integers(5)])
        puff(cv,x,y-s*.8,s,c,r)
    lay(cv,[(x0,YS-1),((x0+x1)/2,YS),(x1,YS-1)],2.6,(.25,.24,.20),dry=.2)
def puff(cv,x,y,s,c,r):
    n=int(8+s*.8);a=r.uniform(0,6.3,n);d=np.sqrt(r.uniform(0,1,n))*s*.75;X=x+np.cos(a)*d*.8;Y=y+np.sin(a)*d
    lay(cv,[(x,y),(x+1,y+s*1.0)],max(1.2,s*.08),(.24,.18,.15))
    t=(X-x)/s*.7-(Y-y)/s*.7; cols=np.array([c*(.72 if q<-.15 else 1. if q<.3 else 1.35)+(0 if q<.3 else .05) for q in t])
    o=np.argsort(t); dabs(cv,X[o],Y[o],r.uniform(-1,1,n),s*.55,s*.2+.6,np.clip(cols[o],0,1),dry=.3)

def cottage(cv,x,y,s):
    """A whitewashed Lakeland farmhouse with a slate roof and a barn of bare stone, x,y the left lower corner, s px for its height to the eaves; sun from the right"""
    q=lambda P:[(x+a*s,y-b*s) for a,b in P]; sh=cv.c.shape[:2]
    def fill(P,c,ang,hw,seed,j=.03):
        P=q(P);m=poly(sh,P,.5,.5,seed); xs=[p[0] for p in P];ys=[p[1] for p in P]
        k=np.arange(min(ys)-hw,max(ys)+hw,hw*1.1) if ang==0 else np.arange(min(xs)-hw,max(xs)+hw,hw*1.1)
        for t in k:
            col=np.clip(np.array(c)*(1+cv.r.normal(0,j))+cv.r.normal(0,.008,3),0,1)
            if ang==0: lay(cv,[(min(xs)-3,t+1),(max(xs)+3,t)],hw,col,clip=m,streak=.03)
            else: lay(cv,[(t+ang,min(ys)-3),(t,max(ys)+3)],hw,col,clip=m,streak=.03)
    # barn, behind on the left
    fill([(-1.15,0),(-1.15,.72),(.05,.72),(.05,0)],(.52,.48,.45),0,s*.07,1,.12)
    fill([(-1.22,.70),(-1.05,1.22),(.05,1.22),(.05,.70)],(.36,.40,.48),3,s*.09,2,.08)
    fill([(-.72,0),(-.72,.46),(-.36,.46),(-.36,0)],(.20,.17,.17),2,s*.08,3)
    # house: long front in half shade, gable to the sun
    fill([(0,0),(0,1),(1.75,1),(1.75,0)],(.84,.84,.86),2,s*.09,4)
    fill([(1.72,0),(1.72,1),(2.12,1.62),(2.52,1),(2.52,0)],(.985,.95,.86),2,s*.09,5,.012)
    fill([(-.08,.96),(.28,1.64),(2.14,1.66),(1.74,.96)],(.40,.45,.55),-4,s*.10,6,.10)
    lay(cv,q([(1.72,.94),(2.12,1.63),(2.56,.95)]),s*.045,(.30,.33,.41),smooth=False)
    lay(cv,q([(.26,1.65),(1.2,1.67),(2.14,1.66)]),s*.03,(.62,.66,.72))
    for cx in (.42,1.86):
        fill([(cx,1.56),(cx,1.98),(cx+.22,1.98),(cx+.22,1.56)],(.90,.87,.80),1,s*.07,7); lay(cv,q([(cx-.03,1.99),(cx+.25,1.99)]),s*.03,(.35,.33,.35))
    for wx,wy in ((.22,.58),(.76,.58),(1.30,.58),(.22,.14),(1.30,.14),(2.02,.6),(2.02,.14)):
        fill([(wx,wy),(wx,wy+.26),(wx+.2,wy+.26),(wx+.2,wy)],(.17,.21,.28),1,s*.05,8); lay(cv,q([(wx-.03,wy-.02),(wx+.23,wy-.02)]),s*.018,(.97,.96,.92)); lay(cv,q([(wx+.1,wy+.25),(wx+.1,wy+.02)]),max(.7,s*.011),(.9,.9,.88))
    fill([(.78,0),(.78,.42),(1.0,.42),(1.0,0)],(.22,.38,.36),1,s*.05,9)
    return
def smoke(cv,x,y,s):
    """a thin plume that leans away from the wind and thins out"""
    for k,(c,w,o) in enumerate((((.66,.71,.80),.11,.55),((.80,.83,.87),.085,.6),((.92,.92,.91),.045,.6))):
        d=k*s*.03; lay(cv,[(x+d,y),(x+s*.10+d,y-s*.45),(x+s*.06+d,y-s*.85),(x+s*.34+d,y-s*1.3),(x+s*.62+d,y-s*1.62)],[w*s*.45,w*s*.8,w*s,w*s*1.35,w*s*.9],c,dry=.75,op=o,rag=.8,streak=.03)

KIND=dict( # dark to light, direction of the marks, their length and width against the tree's height, flip so that the sun is right
 pine=dict(c=[(.13,.20,.19),(.19,.29,.22),(.31,.41,.23),(.49,.55,.28)],b=[(.35,.21,.17),(.64,.37,.24),(.86,.55,.36)],a=.12,l=.036,w=.0078,cut=(.34,.62,.85)),
 larch=dict(c=[(.42,.25,.12),(.66,.42,.12),(.86,.60,.14),(.97,.79,.33)],b=[(.30,.20,.16),(.42,.28,.2)],a=.45,l=.05,w=.010,cut=(.22,.5,.8)),
 birch=dict(c=[(.55,.36,.16),(.74,.52,.18),(.90,.70,.26),(.98,.85,.47)],b=[(.72,.70,.68),(.93,.91,.86)],a=1.35,l=.038,w=.009,cut=(.25,.5,.78)),
 oak=dict(c=[(.25,.22,.13),(.44,.32,.14),(.63,.42,.17),(.80,.59,.27)],b=[(.24,.18,.15),(.40,.31,.24)],a=.5,l=.045,w=.014,cut=(.28,.55,.8)))
SRC=dict(pineC=('src/pineC.jpg',(0,40,768,745),1),pineD=('src/pineD.jpg',(30,170,740,900),1),pineB=('src/pineB.jpg',(390,50,830,650),0),larchB=('src/larchB.jpg',(70,60,600,540),0),larchA=('src/larchA.jpg',(60,20,420,1000),0),birchA=('src/birchA.jpg',(170,10,580,580),0),oakA=('src/oakA.jpg',(160,10,940,755),0))
_tc={}
STEMS=dict( # the stems of the pines, bottom to top, in parts of the tree's width and height; bush (rows below it are ground, not tree)
 pineB=(.74,[[(.45,1),(.45,.62),(.47,.36),(.46,.10)]]),pineC=(.93,[[(.56,1),(.57,.72),(.52,.45),(.42,.18)],[(.58,1),(.60,.70),(.66,.45),(.70,.20)]]),
 pineD=(.90,[[(.76,1),(.71,.70),(.63,.42),(.60,.16)],[(.50,1),(.49,.66),(.50,.40),(.47,.18)],[(.41,1),(.39,.62),(.37,.35)],[(.27,1),(.28,.66),(.26,.38),(.20,.15)]]))
def cut_tree(n):
    """alpha, light and bark of a tree that stands against the sky"""
    if n in _tc: return _tc[n]
    f,(a,b,c,d),fl=SRC[n]; im=load(f)[b:d,a:c]; l=im.mean(2); r,g,bl=im[...,0],im[...,1],im[...,2]
    if n=='larchA': al=np.clip((r-bl-.03)*9,0,1)
    elif n=='oakA': al=np.clip(((r-bl)*3+(.62-l)*4),0,1)
    else: al=np.clip(((r-bl)+.10)*8,0,1)*1.; al=np.maximum(al,np.clip((.23-l)*9,0,1)*(bl<.32))
    if n=='birchA': al=np.clip((r-bl+.02)*10,0,1)
    bark=((r>g*1.14)&(l>.16)&(l<.8)).astype(np.float32) if n[:4]=='pine' else np.zeros_like(l)
    if n in STEMS: al[int(STEMS[n][0]*len(al)):]=0; al=al*(1-bark*(np.arange(len(al))[:,None]>.5*len(al)))
    if fl: al,l,bark=al[:,::-1],l[:,::-1],bark[:,::-1]
    _tc[n]=(al.copy(),l.copy(),bark.copy()); return _tc[n]
def tree(cv,n,x,y,h_,tint=(1,1,1),seed=0,squash=1.,dim=1.,trunk=True):
    """One tree: x the middle of its foot, y its ground, h_ its height. Dark mass first, then lighter leaves on the side of the sun, stem and boughs, last lights."""
    al,l,bark=cut_tree(n); K=KIND[n[:-1]]; r=np.random.default_rng(seed); hh=int(h_); ww=int(al.shape[1]*h_/al.shape[0]*squash)
    A=cv2.resize(al,(ww,hh),interpolation=cv2.INTER_AREA);L=cv2.GaussianBlur(cv2.resize(l,(ww,hh),interpolation=cv2.INTER_AREA),(0,0),max(1,h_*.012));B=cv2.resize(bark,(ww,hh),interpolation=cv2.INTER_AREA)
    lo,hi=np.percentile(L[A>.6],[4,96]); T=np.clip((L-lo)/(hi-lo+1e-6),0,1); gx=np.linspace(-.13,.15,ww)[None,:]; T=T+gx
    x0,y0=x-ww/2,y-hh; col=np.array(K['c'])*np.array(tint); hw=max(1.5,K['w']*h_)
    cd={}
    def pas(level,thr,dens,sz,dry):
        st=max(1.6,hw*sz*1.5/dens); gy,gx=np.mgrid[st/2:hh:st,st/2:ww:st]; X=(gx+r.normal(0,st*.45,gx.shape)).ravel().clip(0,ww-1);Y=(gy+r.normal(0,st*.45,gy.shape)).ravel().clip(0,hh-1); xi,yi=X.astype(int),Y.astype(int)
        ok=(A[yi,xi]>(.58 if n[:4]=='pine' else .42))&(T[yi,xi]>thr)&((B[yi,xi]<.4)|(level==0)|(Y<hh*.4)); X,Y=X[ok],Y[ok]; k=len(X)
        if not k: return
        side=np.sign(X-ww/2+r.normal(0,ww*.1,k)); an=side*K['a']+r.normal(0,.35,k); c=col[level]*(1+r.normal(0,.05,(k,1)))+r.normal(0,.012,(k,3)); c=c*dim
        dabs(cv,X+x0,Y+y0,an,K['l']*h_*sz*r.uniform(.6,1.2,k),hw*sz*r.uniform(.7,1.2,k),np.clip(mix(c,.5),0,1),dry=dry,bend=.12)
    pas(0,-9,1.0,1.35 if n[:4]=='pine' else 1.55,.15)
    if trunk:
        if n[:4]=='pine':
            for P in STEMS[n][1]:
                Q=[(x0+u*ww+r.normal(0,1),y0+v*hh) for u,v in P]; w=h_*(.016 if n!='pineD' else .0125); b=np.array(K['b'])*dim
                lay(cv,Q,[w*1.15,w*.9,w*.7,w*.35],b[0],dry=0); lay(cv,[(a+w*.35,c) for a,c in Q],[w*.5,w*.45,w*.4,w*.2],b[1],dry=.25); lay(cv,[(a+w*.62,c) for a,c in Q[1:]],[w*.22,w*.25,w*.12],b[2],dry=.5)
                for t in (.45,.6,.74): 
                    q=np.array(Q[1])*(1-t)+np.array(Q[-1])*t; sg=r.choice([-1,1]); lay(cv,[q,q+[sg*h_*.05,-h_*.015],q+[sg*h_*.10,-h_*.05]],[w*.4,w*.3,w*.1],b[r.integers(0,2)])
        else:
            lx=x+{'larchB':-.02,'birchA':.02}.get(n,0)*h_; lay(cv,[(lx,y+1),(lx+h_*.008,y-h_*.3),(lx-h_*.006,y-h_*.62),(lx,y-h_*.9)],[h_*.017,h_*.012,h_*.006,h_*.002],np.array(K['b'][0])*dim,dry=0)

    if trunk and n[:4]!='pine':
        for k in range(7):
            t=r.uniform(.2,.75);s=r.choice([-1,1]); lay(cv,[(x,y-h_*t),(x+s*h_*.09,y-h_*(t+.07)),(x+s*h_*.17,y-h_*(t+.11))],[h_*.006,h_*.004,h_*.002],np.array(K['b'][-1 if n[:5]=='birch' else 0])*dim)
        if n[:5]=='birch': lay(cv,[(x+.02*h_,y),(x+.024*h_,y-h_*.3),(x+.014*h_,y-h_*.6)],[h_*.011,h_*.008,h_*.003],np.array(K['b'][1])*dim,dry=.3)
    pas(1,K['cut'][0],.95,1.2,.25); pas(2,K['cut'][1],.9,1.,.3); pas(3,K['cut'][2],.8,.8,.35)

def mirror(cv,YS,k=1.):
    h,w=cv.c.shape[:2]; y=np.clip(YS-1-(np.arange(h)-YS)*k,0,YS-1).astype(np.float32); return cv2.remap(cv.c,np.broadcast_to(np.arange(w,dtype=np.float32),(h,w)).copy(),np.broadcast_to(y[:,None],(h,w)).copy(),cv2.INTER_LINEAR)
def water(cv,YS,shore,deep=330,k=1.,far=2.4,near=10,seed=0,y1=None,bedcol=((.55,.47,.27),(.30,.42,.34),(.13,.30,.38))):
    """Still water: underpainting of the mirrored scene, then thousands of level strokes that each look up the scene where a ripple would, so that the picture breaks by itself. shore: y of the waterline for each x."""
    h,w=cv.c.shape[:2]; r=np.random.default_rng(seed); M=mirror(cv,YS,k); yy=np.arange(h)[:,None]
    M=cv2.GaussianBlur(M,(0,0),1.5,sigmaY=5); T=np.array((.15,.33,.44)); M=(M**1.12*.86+T*.07).astype(np.float32); m=((yy>=YS)&(yy<shore[None,:]+4)).astype(np.float32)
    dep=np.clip((shore[None,:]-yy)/np.minimum(deep,.92*(shore-YS))[None,:],0,1); region(cv,M,m,(24,),ratio=5,theta=0,trust=0,err=(0,),thr=.3,dry=(.05,),streak=.02,seed=seed+1,clip=cv2.GaussianBlur(m,(0,0),.7))
    return M,m,dep
def ripples(cv,M,m,YS,yb,far,near,n,seed,op=1.,calm=0.,dy=.05,lenk=1.,keep=None,streak=.03):
    h,w=cv.c.shape[:2]; r=np.random.default_rng(seed); t=np.sort(r.power(.9,n)); Y=YS+3+t*(yb-YS-3); X=r.uniform(0,w,n); f=(Y-YS)/(yb-YS); hw=far+(near-far)*f; L=(22+150*f)*lenk*r.uniform(.5,1.5,n)
    ox=r.normal(0,1,n)*(1+5*f); oy=r.normal(0,1,n)*(5+dy*(Y-YS)); xi=(X+ox).clip(0,w-1).astype(int); yi=(Y+oy).clip(YS,h-1).astype(int); c=mix(M[yi,xi],.35)*(1+r.normal(0,.02,(n,1)))
    ok=m[Y.astype(int).clip(0,h-1),X.astype(int)]>.5
    if keep is not None: ok&=r.random(n)<keep[Y.astype(int).clip(0,h-1),X.astype(int)]
    for i in np.where(ok)[0]:
        l=L[i];b=r.normal(0,.6+1.4*f[i]); P=np.array([(X[i]-l/2,Y[i]),(X[i]-l*.2,Y[i]+b),(X[i]+l*.2,Y[i]+b*.6),(X[i]+l/2,Y[i]-b*.4)])
        _lay(cv.c,cv.h,cv.g,P,hw[i]*np.array([.25,.9,1,.3])*r.uniform(.6,1.15),*[float(v) for v in c[i].clip(0,1)],int(r.integers(1<<20)),.3,streak,op,.4,m,True)
from brush import _lay

ROCK=[((.40,.44,.51),7),((.31,.34,.41),5),((.52,.55,.58),5),((.46,.49,.47),4),((.38,.42,.41),3),((.60,.52,.49),2),((.52,.42,.40),1.1),((.63,.59,.53),3),((.62,.52,.39),.9),((.80,.78,.74),.8),((.34,.31,.32),2),((.53,.49,.46),3)]
def pebble(cv,x,y,a,b,rot,col,r,under=0.,tint=(.42,.47,.33)):
    """One stone of the beach: its own outline, shadow to the lower left, body of two or three marks, a lit plane, a vein or speckles. under 0..1: seen through that much water"""
    V=View(cv,x-a*1.7,y-b*2.1,x+a*1.7,y+b*2.1); cx,cy=x-V.x,y-V.y; n=26; t=np.linspace(0,2*np.pi,n,endpoint=False); p=r.uniform(1.8,3.4)
    R=(np.abs(np.cos(t))**p+np.abs(np.sin(t))**p)**(-1/p); 
    for k in (1,2,3,4): R=R*(1+r.normal(0,.095/k**.35)*np.cos(k*t+r.uniform(0,6.3)))
    P=np.stack([np.cos(t)*R*a,np.sin(t)*R*b],1); c,s=math.cos(rot),math.sin(rot); P=P@np.array([[c,s],[-s,c]])+[cx,cy]; sh=V.shape
    f=1-under; col=np.array(col); W=np.array(tint); wet=lambda q:np.clip(np.array(q)*(1-under*.55)+W*under*.55 if under else q,0,1)
    m0=poly(sh,P+[-a*.13,b*.24],.9+a*.03); lay(V,[(cx-a*1.2,cy+b*.2),(cx+a*1.1,cy+b*.25)],b*1.6,wet((.20,.17,.19)),clip=m0*(.8 if not under else .45),dry=0)
    m=poly(sh,P,.55); dr=np.array([c,s]); nr=np.array([-s,c])
    lay(V,[(cx-dr[0]*a*1.2,cy-dr[1]*a*1.2),(cx+dr[0]*a*1.2,cy+dr[1]*a*1.2)],b*1.7,wet(col),clip=m,streak=.05,rag=0)
    q=nr*b*.62; k=(.80+.12*under); dk=np.clip(col*k*np.array([.95,.97,1.06]),0,1)
    lay(V,[np.array([cx,cy])+q-dr*a*1.1-nr*b*.4,np.array([cx,cy])+q*1.25,np.array([cx,cy])+q+dr*a*.8],b*r.uniform(.3,.5),wet(dk),clip=m,dry=.35,rag=.6)
    lt=np.clip(col*(1.17-.08*under)+np.array([.055,.045,.02])*f,0,1); u=np.array([cx,cy])-nr*b*r.uniform(.3,.55)+dr*a*r.uniform(.0,.3)
    lay(V,[u-dr*a*r.uniform(.35,.7),u-nr*b*.12,u+dr*a*r.uniform(.3,.6)],b*r.uniform(.24,.42),wet(lt),clip=m,dry=.45,rag=.8)
    z=r.random()
    if a>24 and z<.03:
        e=r.normal(0,.5); lay(V,[(cx-a*.9*e-a*.3,cy-b*1.1),(cx,cy+r.normal(0,b*.2)),(cx+a*.9*e+a*.2,cy+b*1.1)],r.uniform(.05,.11)*a+.4,wet((.78,.77,.74)),clip=m,dry=.5)
    elif a>13 and z<.33:
        for _ in range(int(a*.5)): xx,yy=cx+r.normal(0,a*.45),cy+r.normal(0,b*.42); lay(V,[(xx,yy),(xx+1.5,yy+.4)],r.uniform(.6,1.4),wet(np.clip(col*r.choice([.6,1.35]),0,1)),clip=m)
    if not under and a>12 and z>.6: lay(V,[u+dr*a*.1-nr*b*.1,u+dr*a*.4-nr*b*.02],max(.8,b*.07),np.clip(lt*1.12+.03,0,1),clip=m)
    V.back()
def pebbles(cv,inside,size,seed,under=None,avoid=None,dens=1.,yr=(0,9999),tint=(.42,.47,.33),big=.12):
    """A packed beach. inside(x,y) -> bool, size(x,y) half width px, under(x,y) -> depth 0..1. Large ones first claim their place, small ones fill the gaps; painted from far to near."""
    r=np.random.default_rng(seed); h,w=cv.c.shape[:2]; occ=np.zeros((h//2+2,w//2+2),np.uint8); pts=[]; W=np.array([q[1] for q in ROCK]);W=W/W.sum()
    y0,y1=max(0,yr[0]),min(h+20,yr[1]); area=(y1-y0)*w
    for rnd,(k,lo,hi) in enumerate(((big,1.5,2.3),(.9,.95,1.4),(2.4,.6,.9),(4.5,.36,.58))):
        N=int(area/ (np.mean([size(w/2,yy)**2 for yy in np.linspace(y0,y1,9)])*2.6)*k*dens*2.2)
        for x,y in zip(r.uniform(-10,w+10,N),r.uniform(y0,y1,N)):
            if not inside(x,y): continue
            a=size(x,y)*r.uniform(lo,hi); b=a*r.uniform(.5,.78); X,Y=int(x/2),int(y/2)
            if avoid is not None and avoid(x,y,a): continue
            A,B=max(1,int(a*.80/2)),max(1,int(b*.82/2)); s=occ[max(0,Y-B):Y+B+1,max(0,X-A):X+A+1]
            if s.size==0 or s.any(): continue
            cv2.ellipse(occ,(X,Y),(int(a*.96/2),int(b*.96/2)),0,0,360,1,-1); pts.append((y,x,a,b,r.normal(0,.28)))
    pts.sort()
    for y,x,a,b,ro in pts:
        c=np.array(ROCK[r.choice(len(ROCK),p=W)][0])*(1+r.normal(0,.10))+r.normal(0,.010,3); pebble(cv,x,y,a,b,ro,mix(c.clip(0,1),.4)[0],r,0 if under is None else under(x,y),tint)
    return len(pts)

def stone(cv,f,x,y,w_,outline,ramp,rot=0,seed=0,accents=None,tex=.10,thick=.17,box=(.2,.2,.8,.8)):
    """A flat throwing stone: outline (unit polygon, x -1..1, y -1..1 of its half width) drawn by hand, a top that takes the light and a side in shade; the markings of its rock come from the photograph f (box: the part used). ramp: six tones from dark to light."""
    p=int(w_*.22); P=round_(np.asarray(outline,float),3)*w_/2; c,s_=math.cos(math.radians(rot)),math.sin(math.radians(rot)); P=P@np.array([[c,s_],[-s_,c]]); lo=P.min(0);P=P-lo+p; W,H=(P.max(0)+p).astype(int); hh=H-2*p
    V=View(cv,x-W/2,y-H/2,x-W/2+W,y-H/2+H); sh=V.shape; a=poly(sh,P,.7); cc=P.mean(0); T=(P-cc)*[.965,1-thick*.9]+cc-[-w_*.008,hh*thick*.42]; top=poly(sh,T,.9,.8,seed)*a
    s=cv2.warpAffine(a,np.float32([[1,0,-w_*.05],[0,1,w_*.06]]),(sh[1],sh[0])); s=cv2.GaussianBlur(s,(0,0),3.5)
    for k in range(14): t=k/13; lay(V,[(6,p*.6+t*(sh[0]-p)),(sh[1]-6,p*.6+t*(sh[0]-p)-4)],w_*.055,(.15,.14,.18),clip=s*.92,dry=0)
    im=load(f,'RGBA')[...,:3]; h0,w0=im.shape[:2]; im=im[int(box[1]*h0):int(box[3]*h0),int(box[0]*w0):int(box[2]*w0)]; q=cv2.resize(im,(W,H),interpolation=cv2.INTER_CUBIC)[:sh[0],:sh[1]].mean(2); q=q-cv2.GaussianBlur(q,(0,0),w_*.09); q=np.clip(cv2.GaussianBlur(q,(0,0),1.3)/(q.std()+1e-6),-2.2,2.2)
    yy,xx=np.mgrid[0:sh[0],0:sh[1]]; u=(xx-cc[0])/(w_/2);v=(yy-cc[1])/(hh/2); l=np.where(top>.5,.60+.17*u-.13*v+tex*q,.20+.10*u+tex*.5*q); l=l+.03*noise(*sh,w_*.12,seed)
    R=planes(l.astype(np.float32),(.17,.32,.50,.66,.82),ramp,.0,seed); th=math.radians(rot)
    region(V,R,(a>.5).astype(np.float32),(w_*.05,w_*.021,w_*.0095),ratio=3.4,theta=th,trust=.55,err=(0,.03,.035),thr=.13,dry=(.1,.3,.5),streak=.035,jit=.02,hue=.012,seed=seed,clip=a,pull=.3)
    # the edge where top and side meet catches the sun, broken
    Q=T[np.argsort(-T[:,0])]; E=T; n=len(E); ang=np.arctan2((E-cc)[:,1],(E-cc)[:,0]); o=np.argsort(ang); E=E[o];ang=ang[o]
    for a0,a1,w in ((.05,.75,1.),(.95,1.35,.7),(-.75,-.12,.8)):
        k=(ang>a0)&(ang<a1); 
        if k.sum()>3: lay(V,E[k][::max(1,k.sum()//7)],w_*.010*w,np.clip(np.array(ramp[5])*1.05,0,1),dry=.6,clip=a)
    if accents: accents(V,top,sh,w_,cc,hh)
    V.back()
