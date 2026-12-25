"""Lake McDonald, Montana, 18 October, a quarter past five: the things of the picture, each a function on a Sheet of crayon.py."""
import sys, os, math
HERE=os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0,os.environ.get('LOOK','WORK/wt-studio/kits/look')+'/hands')
from crayon import *
from crayon import _f
import cv2
from people import figure

INK=['#f4bd3f','#cb4f38','#8accdf','#1f5f88','#b9a79f','#1d2239']
# argillite of the Grinnell (red) and Appekunny (green) formations, limestone of the Helena, sandstone, quartzite, diorite
RED=('#d9917c','#a94c3c','#5a2832'); MAU=('#c7a3a0','#8a6068','#4a3245'); GRN=('#b3c9ab','#5d8f80','#24484b'); TEAL=('#9cc3bd','#3f7f80','#1f3f4c')
BLU=('#a9bfc9','#5f7f95','#2c405a'); GRY=('#cfc6bd','#8f8c90','#474a5a'); TAN=('#ecd6a8','#c89c62','#74604b'); WHT=('#f6eedd','#d6cbb8','#96969a')
KIN=[RED]*5+[MAU]*3+[GRN]*4+[TEAL]*2+[BLU]*3+[GRY]*3+[TAN]*1+[WHT]*1

def bed(t, shape, size, dens, seed, edge, dry=.30, big=0):
    """pebbles of that lake: sorted by nothing but the waves, dull where dry, full of colour where the water has them. edge(x): the waterline"""
    r=np.random.default_rng(seed); p=np.float32(shape); lo,hi=p.min(0),p.max(0); Q=[]
    goal,a=dens*float(np.prod(hi-lo)),0
    patch=noise(int(hi[1]-lo[1])+9,int(hi[0]-lo[0])+9,(16,55),seed,2)
    while a<goal:
        x,y=r.uniform(lo,hi); k=(y-lo[1])/(hi[1]-lo[1]); w=patch[int(y-lo[1]),int(x-lo[0])]
        q=(size[0]+(size[1]-size[0])*k)*min(2.0,max(.3,r.lognormal(-.35+.28*w,.55))); a+=q*q*1.9
        Q.append((y+q*.3,x,y,q))
    Q=[q for q,k in zip(Q,inside([(q[1],q[2]) for q in Q],p)) if k]
    for _,x,y,q in sorted(Q):
        c=KIN[int(r.integers(len(KIN)))]; z=np.clip((y-edge(x)-7)/9,0,1)*dry
        c=c if z>0 else (c[0],tone(c[1],.08),tone(c[2],-.1))
        c=tuple(mix(rgb(u),v,float(z)) for u,v in zip(c,('#ded3c6','#b9aca1','#6d656b')))
        kind=('slate','plain','plain','brick')[int(r.integers(4))] if q>4 else 'plain'
        t.stone(kind,x,y,q,q*r.uniform(.42,.74),r.normal(0,16),int(r.integers(1<<30)),r.uniform(2.1,3.6),colours=c)

def flat_stone(s, kind, x, y, rx, ry, th, turn=0, seed=1, shadow=True):
    """a throwing stone as it lies: a disc worn by water, its flat face, its rounded rim, its edge towards us. ripple: red argillite with the ripples of an old sea floor; vein: green argillite with quartz; cabbage: limestone with a stromatolite"""
    r=np.random.default_rng(seed); px=s.px; R=int((rx+th)*px*1.2)+4; n=2*R+1
    Y,X=(np.mgrid[-R:R+1,-R:R+1]/px).astype(np.float32)
    c,q=math.cos(math.radians(turn)),math.sin(math.radians(turn))
    w=[(r.normal(0,.045/k**.7),r.uniform(0,6.3)) for k in range(1,5)]
    def rad(dy):
        u,v=(X*c+(Y-dy)*q)/rx,(-X*q+(Y-dy)*c)/ry; a=np.arctan2(v,u)
        return (np.abs(u)**2.25+np.abs(v)**2.25)**(1/2.25)/(1+sum(b*np.cos((k+1)*a+f) for k,(b,f) in enumerate(w))),u,v
    top,u,v=rad(0); body=np.minimum.reduce([rad(th*k)[0]/(1-.10*k*k) for k in np.linspace(0,1,7)])
    m=np.clip((1-body)*ry*px+.5,0,1)
    lay={'ripple':('#eeb8a2','#cd6a50','#a3473f','#54262f'),'vein':('#c3d8bd','#6ba291','#3b7270','#1f3f49'),'cabbage':('#e4dcc8','#a3b2b6','#66808f','#2f4058')}[kind]
    a,b,d,e=(to_lab(rgb(k)) for k in lay)
    big=noise(n,n,rx*px*.35,seed+1,3); fine=noise(n,n,(max(1,.8*px),rx*px*.12),seed+2,2)
    l=.60-.16*(u*.8+v*.6)+.08*big+.05*fine                                  # the face: matt, a little brighter towards the light
    rim=np.clip((top-.80)/.20,0,1)**1.4
    l=l-rim*(.36*(u*.75+v*.75))
    if kind=='ripple':
        f=(u*.93+v*.50+.05*np.sin(v*4+1)+.022*big)*16.5; g=np.mod(f*.95,2*math.pi)/(2*math.pi); k=.55-1.5*np.exp(-((g-.5)/.13)**2)+.55*np.exp(-((g-.24)/.12)**2)
        l=l+.24*k*np.clip(1.05-top**6,0,1)*(.85+.25*big)
    if kind=='cabbage':
        g=np.hypot((u+.16)*1.0,(v+.05)*1.05)+.050*big+.03*np.sin(np.arctan2(v+.05,u+.16)*7+big)
        l=l+.27*np.sin(g*30)*(.85+.25*fine)-.02
        g2=np.hypot(u-.66,v-.30)+.05*big; k=np.clip((.42-g2)*20,0,1); l=l*(1-k)+(.60+.27*np.sin(g2*34+2))*k
    def ramp(l):
        l=l[...,None]; t=lambda p,q:np.clip((l-p)/(q-p),0,1)
        return e+(d-e)*t(.10,.30)+(b-d)*t(.34,.56)+(a-b)*t(.68,.98)
    Q=ramp(l)
    if kind=='ripple':                                                       # a bed bleached green runs through it
        k=np.clip(1-np.abs(v+.42*u-.40+.05*big)/.10,0,1)[...,None]**.6; Q=Q*(1-.62*k)+to_lab(rgb('#a9bd9d'))*.62*k
    if kind=='vein':
        for a0,b0,k0,wd in ((.55,.02,.05,.060),(-.9,.30,-.12,.022),(.2,-.45,.05,.013)):
            z=v-a0*u-b0-k0*np.sin(u*5)-.05*big; k=np.clip((wd*(1+.5*fine)-np.abs(z))*rx*px*.55+.3,0,1)[...,None]
            Q=Q*(1-k)+(to_lab(rgb('#f8f1e2'))-np.array([.10,0,0])*(np.clip(z*18,0,1))[...,None])*k
        k=(noise(n,n,max(1,1.1*px),seed+9)>1.35)[...,None]*(top<.95)[...,None]; Q=np.where(k,d,Q)
    side=(top>1)[...,None]                                                   # the edge that faces us, in the shade, its layers level
    lv=np.sin((Y-np.abs(X/rx)**2*-3)*2.1+big)*.05
    sh=to_lab(np.clip(from_lab(ramp(.22-.12*u+lv+.05*big)),0,1)); Q=np.where(side,sh,Q)
    lip=np.exp(-((top-.985)/.022)**2)*np.clip(.5-(u*.3-v*.9)*.6,0,1)*.0
    Q[...,0]+=lip
    ox,oy=int(x*px)-R,int(y*px)-R; mm=s.mask((_f(m),ox/px,oy/px))
    if mm is None: return
    if shadow:
        k=_f(np.clip((1-rad(th*1.25)[0]*.96)*6,0,1))
        s.area((k,(ox+5.5*px)/px,(oy+2.2*px)/px),'#2a3350',rough=.05,over=True,strength=.62)
        s.shadow((_f(m),ox/px,oy/px),7,.8,toward=np.float32([rx*.13,th*.5]))
    T=s.ink(from_lab(Q)); T=np.where(T>.05,T+(.06*noise(n,n,(max(1,.9*px),7*px),seed+12))[...,None],T)
    cx,cy=mm[0]-ox,mm[1]-oy; s.lay(mm,_f(np.clip(T,0,1)[cy:cy+mm[2].shape[0],cx:cx+mm[2].shape[1]]))
    for o in cv2.findContours((m>.5).astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0][:1]:
        o=o[:,0][::max(1,int(1.5*px))]/px+[ox/px,oy/px]; s.edge(o,.95,'#1d2239',seed)

def log(s, y0, y1, seed=5):
    """a cedar the winter storms threw up, silver after years: y0(x) its back, y1(x) its belly"""
    r=np.random.default_rng(seed); xs=np.linspace(-6,s.w+6,60); a,b=np.float32([y0(x) for x in xs]),np.float32([y1(x) for x in xs])
    o=np.concatenate([np.stack([xs,a],1),np.stack([xs,b],1)[::-1]])
    s.area(np.concatenate([np.stack([xs,b-9],1),np.stack([xs+7,b+9+2*np.sin(xs/31)],1)[::-1]]),'#262b45',rough=.05,over=True,strength=.8)
    pa,pb=(lambda X:np.interp(X,xs,a)),(lambda X:np.interp(X,xs,b))
    knots=[(28,.62,7,3.6),(232,.80,6,3.0),(338,.16,5,2.2)]
    def col(X,Y):
        t=(Y-pa(X))/(pb(X)-pa(X)); h,w=X.shape
        g=t.copy()
        for kx,kt,kw,kh in knots:
            dx,dy=(X-kx)/(kw*3.2),(t-kt)*4.6; g=g+.085*np.sign(dy)*np.exp(-dx*dx-dy*dy*.8)
        f=noise(h,w,(1.1*s.px,90*s.px),seed,2)*.5+np.sin(g*58+1.2*noise(h,w,(30*s.px,120*s.px),seed+1))*.42+noise(h,w,(5*s.px,140*s.px),seed+3,2)*.4
        l=np.interp(t,[0,.10,.45,.70,.90,1],[.88,.98,.86,.62,.30,.16])+.12*f
        q=mix('#3f3f52','#8b8185',np.clip(l/.45,0,1)); q=np.where((l>.45)[...,None],mix('#8b8185','#d8cdbd',np.clip((l-.45)/.33,0,1)),q)
        return np.where((l>.78)[...,None],mix('#d8cdbd','#f7efdf',np.clip((l-.78)/.22,0,1)),q)
    s.area(o,col,along=0,length=40,mark=.7,rough=.06,seed=seed)
    at=lambda x,t:float(pa(x)+(pb(x)-pa(x))*t)
    for x,t,l,w in ((150,.10,120,1.5),(262,.55,96,1.9),(20,.33,70,1.2),(330,.42,70,1.3),(110,.72,130,1.6),(205,.36,60,1.0),(300,.88,90,1.3),(60,.90,80,1.2)):
        X=np.linspace(x,x+l,14); s.line([(u,at(u,t)+.8*math.sin(u/9+x)) for u in X],.2,'#33344a',.2,w)
        s.line([(u,at(u,t)+1.5+.8*math.sin(u/9+x)) for u in X],.2,'#fbf4e6',.2,.8)
    for kx,kt,kw,kh in knots:
        y=at(kx,kt); s.area(oval(kx,y,kw,kh),'#7d6a66',rough=.05,edge=.8); s.area(oval(kx+.6,y+.3,kw*.55,kh*.5),'#33303f',rough=.05)
        s.line(oval(kx,y,kw*1.35,kh*1.5)[4:26],.2,'#4a4656',.2,.7)
    s.edge(np.stack([xs,a],1),.8,'#3a3c52'); s.edge(np.stack([xs,b],1),1.3,'#1d2239')

def thermos(s, x, y, h):
    """the green steel bottle that every truck in Montana has: x, y its foot, h its height"""
    w=h*.165; u=h/100; k=lambda q:y-h*q
    def steel(dark,mid,light):
        def f(X,Y):
            t=(X-x)/w; l=np.interp(t,[-1,-.82,-.6,-.42,-.1,.45,.8,1],[.30,.55,1,.85,.5,.34,.08,.22])
            return np.where((l>.5)[...,None],mix(mid,light,np.clip((l-.5)*2,0,1)),mix(dark,mid,np.clip(l*2,0,1)))
        return f
    s.area(oval(x+w*1.2,y+1,w*2.0,3.4*u),'#262b45',over=True,rough=.05,strength=.75)
    s.line([(x+w*.8,k(.60)),(x+w*1.95,k(.58)),(x+w*2.0,k(.22)),(x+w*.85,k(.18))],4.2*u,'#23273c',4.2*u); s.line([(x+w*1.0,k(.605)),(x+w*1.8,k(.585)),(x+w*1.86,k(.4))],.3,'#8fa6a4',.2,1.1*u)
    body=[(x-w,k(.03)),(x-w,k(.70)),(x-w*.93,k(.735)),(x+w*.93,k(.735)),(x+w,k(.70)),(x+w,k(.03)),(x+w*.8,y+1.4*u),(x,y+2.2*u),(x-w*.8,y+1.4*u)]
    s.area(body,steel('#16342f','#2f6a55','#8fc2a0'),along=90,rough=.05,edge=.9)
    r=np.random.default_rng(3)                                               # hammered paint
    s.strokes([((oval(px_,py_,.55*u,.4*u,8)),None,tone('#2f6a55',k_)) for px_,py_,k_ in zip(r.uniform(x-w*.9,x+w*.9,170),r.uniform(k(.70),k(.06),170),r.choice([-.35,.28,.4],170))])
    s.area([(x-w*1.02,k(.10)),(x+w*1.02,k(.10)),(x+w*1.02,k(.03)),(x+w*.8,y+1.4*u),(x,y+2.2*u),(x-w*.8,y+1.4*u),(x-w*1.02,k(.03))],steel('#474c5e','#a5a8ac','#fbf6ea'),along=90,rough=.04,edge=.8)
    s.area([(x-w*.93,k(.735)),(x-w*.9,k(.77)),(x+w*.9,k(.77)),(x+w*.93,k(.735))],'#2b2f42',rough=.04)
    cup=[(x-w*.94,k(.765)),(x-w*.86,k(.965)),(x-w*.70,k(.993)),(x,k(1.0)),(x+w*.70,k(.993)),(x+w*.86,k(.965)),(x+w*.94,k(.765)),(x,k(.752))]
    s.area(cup,steel('#474c5e','#aeb0b2','#fdf8ec'),along=90,rough=.04,edge=.9)
    s.line([(x-w*.92,k(.80)),(x,k(.788)),(x+w*.92,k(.80))],.7,'#4a4f62',.7); s.line([(x-w*.84,k(.955)),(x,k(.968)),(x+w*.84,k(.955))],.4,'#5b6072',.4)
    s.area([(x-w*.60,k(.50)),(x+w*.30,k(.50)),(x+w*.30,k(.40)),(x-w*.60,k(.40))],'#d9d3bd',rough=.06,along=90); s.line([(x-w*.48,k(.465)),(x+w*.16,k(.465))],.8*u,'#2b4a44',.8*u); s.line([(x-w*.48,k(.435)),(x-w*.05,k(.435))],.7*u,'#2b4a44',.7*u)

def dock(s, P0, P1, w0, w1, posts, drop0=11, drop1=5):
    """the floating dock at Apgar: from P0 near to P1 far, w its breadth on the picture; brown steel posts with white caps"""
    P0,P1=np.float32(P0),np.float32(P1); L=lambda t,k:P0+(P1-P0)*(t/(t+(1-t)*1/ .62)) + np.float32([0,k*(w0+(w1-w0)*t/(t+(1-t)/.62))])
    dr=lambda t:np.float32([0,drop0+(drop1-drop0)*t])
    def draw(q,up=1):
        q.area([L(0,1),L(1,1),L(1,1)+dr(1)*up,L(0,1)+dr(0)*up],'#4b3036',rough=.05,along=-20,edge=.7)
        q.area([L(1,0),L(1,1),L(1,1)+dr(1)*up,L(1,0)+dr(1)*up],'#2a2436',rough=.05)
    draw(s)
    s.area([L(0,0),L(1,0),L(1,1),L(0,1)],'#c9b39a',rough=.07,along=80,edge=.7)
    s.strokes([([L(t,0),L(t,1)],.45,'#6b5750',.45) for t in np.linspace(.03,.97,26)])
    s.line([L(0,1),L(1,1)],1.6,'#8d6f61',1.0,smooth=False); s.line([L(0,0),L(1,0)],1.2,'#efe2cd',.6,smooth=False)
    for t,k,h,w in posts:
        x,y=L(t,k); y+=float(dr(t)[1])*(.6 if k>.5 else 0)
        s.area([(x-w,y),(x-w,y-h),(x+w,y-h),(x+w,y)],lambda X,Y:mix('#a5614a','#4a2730',np.clip((X-x+w)/(2*w)*1.25-.1,0,1)),along=90,rough=.05,edge=.6)
        s.area([(x-w*1.12,y-h),(x-w*.5,y-h-w*1.0),(x+w*.5,y-h-w*1.0),(x+w*1.12,y-h),(x,y-h+w*.5)],'#f8f1e2',rough=.02,edge=.6)

def canoe(s, x, y, w, up=1):
    """a wood and canvas canoe seen from the side and a little from above; x, y the middle of its waterline"""
    u=w/100; t=np.linspace(-1,1,41); sheer=lambda t:-(10+9.5*np.abs(t)**3.2)*u*up
    X=x+t*50*u; g=np.stack([X,y+sheer(t)],1); far=np.stack([x+t*48.5*u,y+sheer(t)-(4.4*(1-t*t)**.7)*u*up],1)
    k=np.stack([x+np.sign(t)*(np.abs(t)**.86)*49.5*u,y-(1-np.sqrt(np.maximum(0,1-np.abs(t)**7)))*13*u*up],1)
    s.area(np.concatenate([far,g[::-1]]),'#a8713f',rough=.06,along=0,edge=.6)
    for q in (-.52,.50): s.area([(x+q*50*u-3*u,y+sheer(q)-3.4*u*up),(x+q*50*u+3*u,y+sheer(q)-3.4*u*up),(x+q*50*u+3.6*u,y+sheer(q)+.4*u),(x+q*50*u-2.4*u,y+sheer(q)+.4*u)],'#e2c58d',edge=.4)
    s.area(np.concatenate([g,k[::-1]]),lambda X_,Y_:mix('#d2563f','#7d2b33',np.clip((Y_-(y-11*u))/(11*u),0,1)) if up>0 else mix('#7d2b33','#d2563f',np.clip((Y_-y)/(12*u),0,1)),rough=.06,along=0,edge=.8)
    s.line(g,1.5*u+.3,'#eccf98',1.5*u+.3); s.line(far,.7*u+.2,'#c99a5e',.7*u+.2)

def shore_wood(s, trees):
    for k,x,y,h,c,sd in sorted(trees,key=lambda q:(q[2],-q[3])): s.tree(k,x,y,h,colour=c,seed=sd)

def cotton_leaf(s, x, y, l, turn, colour, seed, afloat=False):
    """a leaf of the black cottonwood, long heart, yellow, fallen"""
    if afloat: s.area(oval(x+l*.4*math.cos(math.radians(turn))+1,y+l*.4*math.sin(math.radians(turn))+2.4,l*.42,l*.16),'#1f4a62',over=True,rough=.08,strength=.6)
    s.line([(x,y),(x-l*.25*math.cos(math.radians(turn)),y-l*.25*math.sin(math.radians(turn))+1)],.9,'#8d6a35',.5)
    s.leaf(x,y,l,l*(.42 if afloat else .55),turn,colour,bend=.1,veins=4,seed=seed)

def cloud_bank(s, spine, foot, seed=1, light='#fdf6e6', shade='#a9d3e2', deep='#86a9c4'):
    """fair-weather cloud of a cold afternoon: heaps on heaps, crisp towards the sun, dissolving at its level foot. spine: [(x, y, r), ...] in points"""
    r=np.random.default_rng(seed); px=s.px; p=np.float32(spine)
    x0,x1=p[:,0].min()-p[:,2].max()*2.2,p[:,0].max()+p[:,2].max()*2.2; y0,y1=(p[:,1]-p[:,2]).min()-12,foot+7
    w,h=int((x1-x0)*px),int((y1-y0)*px); Y,X=(np.mgrid[0:h,0:w]/px).astype(np.float32); X+=x0; Y+=y0
    a,b,c,d=(noise(h,w,k*px,seed+i,4) for i,k in enumerate((9,9,3.2,3.2)))
    Xq,Yq=X+1.5*a+.35*c,Y+1.2*b+.3*d; z=np.full((h,w),-1e3,np.float32)
    B=[]
    for x,y,q in spine:
        B.append((x,y,q)); 
        for _ in range(11):
            t=r.uniform(-math.pi*1.02,.02); k=q*r.uniform(.28,.62); B.append((x+math.cos(t)*q*.92,y+math.sin(t)*q*.86,k))
    for x,y,q in B:
        e=q*q-(Xq-x)**2-(np.where(Yq>y,.42,1.12)*(Yq-y))**2; z=np.maximum(z,np.where(e>0,np.sqrt(np.maximum(e,0))+q*.15,-1e3))
    m=np.clip(z*.9,0,1)*np.clip((foot-Y+.8*a)/3.2+.4,0,1)
    z=cv2.GaussianBlur(_f(np.maximum(z,0)),(0,0),.55*px); gy,gx=np.gradient(z,1/px)
    l=(.72*gx*1.0+.70*gy*1.0+.62)/np.sqrt(1+gx*gx+gy*gy)                        # light from the upper left
    t=np.clip((foot-Y)/max(6,foot-y0-12),0,1); l=l*.75+.42*t+.08*c
    Q=np.where((l>.55)[...,None],mix(shade,light,np.clip((l-.55)/.24,0,1)),mix(deep,shade,np.clip((l-.18)/.37,0,1)))
    s.area((_f(m),x0,y0),lambda X_,Y_:cv2.remap(_f(Q),_f((X_-x0)*px),_f((Y_-y0)*px),1,borderMode=cv2.BORDER_REPLICATE),along=-20,mark=.7,length=7,rough=.05)

def broken(s, x, y, l, w, colour, seed=1, lean=0):
    """an upright thing given back by water that moves a little: level strokes, closer and darker at its foot"""
    r=np.random.default_rng(seed); L=[]; q=0
    while q<l:
        t=q/l; a=w*(1-.3*t)*r.uniform(.9,1.1); o=lean*q+w*.5*math.sin(q*.33+seed)*(.15+t); g=1.5+.8*t
        L.append(([(x+o-a,y+q),(x+o,y+q+.25),(x+o+a,y+q)],.5,colour,.5,g*r.uniform(.8,1.15))); q+=g*(.55+max(0,t-.35)*1.7)
    s.strokes(L)

def skip_ring(s, x, y, r, drops=0, seed=1):
    """where the stone has touched: the ring it leaves, its near side in the light, its far side dark"""
    f=.25; g=np.random.default_rng(seed); L=[]
    s.area(oval(x,y,r*.98,r*f*.98),'#d8efe9',soft=r*.12,rough=.1,strength=.35)
    for k,w in ((1,1.0),(.66,.8),(.33,.65)):
        a=np.linspace(0,2*math.pi,49); o=np.stack([x+r*k*np.cos(a),y+r*f*k*np.sin(a)],1)*1; o+=g.normal(0,.12,o.shape); w=w*min(1.5,.72+r/30)
        L+=[(o[25:48]+[0,.55*w],.2,'#17506f',.2,1.15*w),(o[1:24]+[0,.7*w],.2,'#1d5f7d',.2,.9*w),(o[0:25],.3,'#fbf6e8',.3,1.5*w),(o[24:49],.3,'#e6f2ea',.3,.95*w)]
    s.strokes(L)
    for i in range(drops):
        a=g.uniform(-2.5,-.6); q=g.uniform(.25,.75)*r; s.area(oval(x+math.cos(a)*q,y+math.sin(a)*q*.75,g.uniform(.6,1.25),g.uniform(.7,1.5)),'#fdf8ea',rough=0)

# after Sheet.shallows of crayon.py, but clear to the bottom near the edge, as that lake is
def clear_water(s, draw, y0, y1, tint='#8dbfc8', clear=.9, seed=None, foam=True):
    """clear water over a bottom: draw(t) draws ground and stones on an empty sheet of the same size; it is seen through the water from y0 (not yet) to the edge y1 (a number or a function of x), and dry beyond it"""
    t_ = s.child(s.w, s.h)
    draw(t_)
    px, w = s.px, s.W
    sd = int(s.rng(seed).integers(1 << 30))
    edge = np.vectorize(y1 if callable(y1) else lambda x: y1, otypes=[np.float32])
    a = int(y0 * px)
    h = s.H - a
    Y, X = np.mgrid[a:s.H, 0:w].astype(np.float32)
    ln = edge(np.arange(w) / px)[None] * px
    d = ln - Y
    t = np.clip(1 - d / np.maximum(ln - y0 * px, 1), 0, 1)
    p = 2 * math.pi * Y / (px * (8.7 + 7.3 * t)) + 3 * noise(h, w, (13 * px, 60 * px), sd, 2)
    bot = s.seen(t_.C)
    b = cv2.remap(bot, _f(X + px * (.5 + 2 * (1 - t)) * np.sin(p)), _f(Y + px * (.3 + 1.3 * (1 - t)) * np.sin(p * .7 + 1)), 1, borderMode=cv2.BORDER_REPLICATE)
    u, v = noise(h, w, (5.7 * px, 15 * px), sd + 3, 2), noise(h, w, (5.7 * px, 15 * px), sd + 4, 2)
    net = np.clip(1 - np.minimum(np.abs(u), np.abs(v)) * 9 * (.6 + .8 * (1 - t)), 0, 1) * np.clip(d / (20 * px), 0, 1)
    k = (.05 + .72 * (1 - t) ** .95)[..., None]
    bb = to_lab(b)
    bb[..., 1:] *= 1.18
    q = bb * (1 - k) + to_lab(s.dusk(rgb(tint)) if s.night else rgb(tint)) * k
    q[..., 0] += .13 * net * (.4 if s.night else 1)
    f = np.clip((t - .06) / .50, 0, 1)
    f = f * f * (3 - 2 * f) * clear
    f = np.clip(f + .5 * np.sin(p) * f * (1 - f), 0, 1)[..., None]
    R = s.C[a:]
    wet = s.ink(from_lab(to_lab(s.seen(R)) * (1 - f) + q * f), True)
    z = np.clip(1 + d / (15 * px), 0, 1)
    g = to_lab(bot[a:])
    g[..., 0] -= .09 * z
    dry = np.where((z > 0)[..., None], s.ink(from_lab(g), True), t_.C[a:])
    R[:] = np.where((d > 0)[..., None], wet, dry)
    if not foam:
        return
    r = np.random.default_rng(sd)
    xs = np.arange(-4, s.w + 5, 3.)
    at = lambda x: edge(np.clip(x, 0, s.w))
    e = np.stack([xs, at(xs)], 1).astype(np.float32)
    q1, q2 = (np.interp(xs, np.linspace(0, s.w, 14), r.random(14) ** 1.6) for _ in range(2))
    s.area(np.concatenate([e + [0, .3], (e + np.stack([0 * xs, 1 + 1.4 * q1], 1))[::-1]]), '#33415a', rough=0, over=True)
    s.area(np.concatenate([e - np.stack([0 * xs, .5 + 2 * q2], 1), e[::-1]]), '#fdf6e6', rough=0)
    for j, off in enumerate((9, 20, 35)):
        for x in np.arange(0, s.w, 43.):
            if r.random() < .62:
                xx = np.linspace(x + r.uniform(0, 20), x + r.uniform(45, 80), 9)
                s.line(np.stack([xx, at(xx) - off + 1.7 * np.sin(xx / 20 + j) + r.normal(0, .4, 9)], 1), .27, '#eef3e8', .2, r.uniform(.8, 1.5))
