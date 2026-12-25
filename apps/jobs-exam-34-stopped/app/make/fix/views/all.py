"""Which are worth it? the sea she wants to live by, dug into the beach along its true coast and filled by the tide. python3 all.py [phone|desk] [day|night] [px] [out/]"""
from ground import *
from layout import grow, FORM, WO
import json
J=lambda w:('Josefin Sans',w); FL=('#d9b288','#8fb3ae','#2f6f98','#fff0d4')
def crown(b,x,y,state,seed=5,r=18.5):
    """the six groups: what stands or lies there tells them apart"""
    q=random.Random(seed); ni=b.night; Q=lambda c,n: c if not ni else n
    def tuft(S,cx,cy,k,z):                                                     # one plant of sea lavender from above: leaves, over them its cloud of small flowers
        for i in range(7): a=.8976*i+z.random()*.6; S.area(ribbon(curve([(cx,cy),(cx+k*.7*math.cos(a),cy+k*.7*math.sin(a)),(cx+k*1.25*math.cos(a+.2),cy+k*1.25*math.sin(a+.2))],3),k*.66,k*.34),Q(('#6f9a62','#86ad6c','#5a8560')[i%3],('#4f8a7c','#6aa085','#3f7474')[i%3]),rough=.03)
    def bloom(S,cx,cy,k,z):
        for i in range(9): a=2.39996*i+z.random()*.7; u=k*.98*math.sqrt((i+.35)/9); S.area(oval(cx+u*math.cos(a),cy+u*math.sin(a),k*.43,k*.35,turn=z.uniform(0,180)),Q(('#a183cc','#c6abe4','#8c6bb8','#e2d0f4','#b498d8')[i%5],('#8a66c4','#b99ae4','#6b4aa8','#e6c4ea','#a27ed4')[i%5]),rough=0)
    if state=='worth':                                                         # a full bed of sea lavender in bloom
        b.cover(b.mask([[lobed(x,y,r,seed,7,.13,off=-2.2)]])*.8,'bed'); b.groove([lobed(x,y,r,seed,7,.13)],1.15,2.4)
        P=[(0,0)]+[(6.7*math.cos(1.0472*i+.3),6.7*math.sin(1.0472*i+.3)) for i in range(6)]+[(12.3*math.cos(.5712*i+.1),12.3*math.sin(.5712*i+.1)) for i in range(11)]; P=[(x+u*r/18.5+q.uniform(-.7,.7),y+v*r/18.5+q.uniform(-.7,.7),q.uniform(2.9,3.7)*r/18.5) for u,v in P]
        for u,v,k in P: b.shade(oval(u-2.0,v+.4,k*1.02,k*.95),.5,.6)
        b.over.append(lambda S: [tuft(S,*p,q) for p in P]); b.lilac=lambda S: [bloom(S,*p,random.Random(8+i)) for i,p in enumerate(P)]
        if ni: b.lights.append((x,y,15,1.15))                                  # before dawn a small light burns in each that is worth it
    elif state=='perhaps':                                                     # half the bed is planted, the rest waits as holes
        b.groove([lobed(x,y,r*.90,seed,7,.14)],1.25,2.5); G=[]; H=[]; s_=r/18.5
        for u,v in ((-8.6,-4.6),(-9.4,3.2),(-3.4,-9.6),(-3.0,-1.6),(-3.8,6.6),(3.2,-6.2),(3.6,3.2),(3.0,10.2),(9.6,-1.8)): (G if u<0 else H).append((x+u*s_,y+v*s_))
        b.groove([oval(u,v,.9,.9) for u,v in H],1.05,2.3)
        for u,v in G: b.shade(oval(u-1.8,v+.3,2.9*s_,2.6*s_),.4,.7)
        b.over.append(lambda S: [tuft(S,u,v,3.0*s_,q) for u,v in G])
    elif state=='leave':                                                       # nothing is planted: a small dot of sand, raked over and left
        R=np.hypot(b.X-x,(b.Y-y)*1.06)+.5*b.n(6,33); b.g-=1.3*smooth(10.2,8.4,R); b.g+=1.0*np.exp(-((R-10.8)/1.5)**2)
        L=[]
        for i in range(-2,3): h_=math.sqrt(max(0,8.6**2-(i*3.3)**2)); L.append(curve([(x+i*3.1-h_*.30,y+h_*.92),(x+i*3.3+.8,y),(x+i*3.1+h_*.30,y-h_*.92)],5))
        b.groove(L,.9,1.7); b.groove([oval(x,y,10.6,10.0)],1.15,2.3)
    elif state in('sent','talks'):                                             # a young birch, set upright; talks: a ribbon in a bow, two leaves out
        x0,y0=x-2.5,y+9; b.groove([oval(x0,y0,6.6,5.6)],1.25,2.2); h=33.; d=(-.985,.17); b.shade(birch(x0,y0,h*.62,d),.3,.95); stick(b,x0,y0,h,seed,state=='talks')
    if ni and state in('perhaps','leave','sent','talks'):                      # the moon on the rim
        c_=lobed(x,y,r*.90,seed,7,.14,95,285,off=1.6) if state=='perhaps' else np.float32([(x+11.9*math.cos(a),y+11.3*math.sin(a)) for a in np.linspace(1.7,4.9,24)]) if state=='leave' else np.float32([(x-2.5+7.9*math.cos(a),y+9+6.8*math.sin(a)) for a in np.linspace(1.7,4.6,20)])
        b.over.insert(0,lambda S: (S.line(c_,1.1,'#8f9fd4',end=.3),[S.line(np.float32(l)+[-1.2,.1],.7,'#6f80bd',end=.3) for l in (L if state=='leave' else [])]))
    if state=='over':                                                        # a tongue of foam has taken half of the bed
        b.groove([lobed(x,y,r*.90,seed,7,.12,100,262)],1.25,2.4); G=[(x+u,y+v) for u,v in ((-10,-3.6),(-9.2,4.6),(-4.6,10.4))]
        for u,v in G: b.shade(oval(u-1.6,v+.3,2.6,2.3),.4,.6)
        E=[(19,-17),(10,-18.5),(2,-15.6),(-3.6,-11.4),(-5.2,-5.4),(-2.0,-1.0),(-4.4,4.0),(-1.2,8.6),(4.4,11.0),(8.6,15.6),(15,16.6),(20,13)]; E=[(x+u*r/18.5,y+v*r/18.5) for u,v in E]; e=np.float32(curve(E,8)); w=np.concatenate([e,curve([E[-1],(x+23,y+4),(x+23,y-8),E[0]],8)])
        m=b.mask([[w]]); b.cover(cv2.GaussianBlur(m,(0,0),1.4*b.k),'wet'); b.g=b.g*(1-m)
        def f(S):
            z=random.Random(4); fo=Q('#fffaf0','#c3cdec'); [tuft(S,u,v,2.7,z) for u,v in G]
            S.area(w,Q('#8fbccb','#33508f'),rough=.03); S.area(np.concatenate([e+[4.8,.6],curve([(x+22,y+11),(x+23,y+3),(x+22.4,y-9),(x+21,y-14)],6)]),Q('#5f9dbd','#284583'),rough=.03)
            S.line(e+[-.9,.7],1.1,Q('#7a6f8c','#151c48'),end=.6); S.line(e,3.0,fo,end=1.2)
            for i in range(13): u=e[int(3+i*(len(e)-7)/12)]; S.area(oval(*(u+[z.uniform(-.9,.9),z.uniform(-.9,.9)]),z.uniform(1.3,2.7),z.uniform(1.1,2.1),turn=z.uniform(0,180)),fo,rough=.02)
            S.line(e[6:-8]+[5.4,1.2],1.0,fo,end=.4); S.line(e[22:-24]+[9.4,1.0],.8,fo,end=.3)
        b.over.append(f)
RAMP['lav']=['#4b3f7c','#7b68a8','#a48fc6','#c9b5dd','#ece0f0']; RAMP['leaf']=['#28527a','#4f8a6c','#9cbc58','#cfd970','#f2efa6']; RAMP['bed']=['#37506e','#66806a','#96a673','#bcc58c','#e4e4ba']
BT=((.30,-1,.30,.30),(.40,1,.33,.32),(.50,-1,.30,.30),(.59,1,.29,.28),(.68,-1,.23,.25),(.77,1,.19,.22),(.86,-1,.12,.15))          # where a branch leaves the stem, its side, how far it goes out and up, in heights
def birch(x,y,h,d):
    """its shape laid along d"""
    n=(-d[1],d[0]); P=lambda a,u:(x+d[0]*u*h+n[0]*a*h,y+d[1]*u*h+n[1]*a*h); return [ribbon([P(0,0),P(0,1)],2.6,.7)]+[ribbon(curve([P(0,u),P(s*o*.6,u+w*.45),P(s*o,u+w)],4),1.1,.4) for u,s,o,w in BT]
def stick(b,x,y,h,seed,flag):
    def f(S):
        n=b.night; d=np.float32((.17,-.985)); m=np.float32((-d[1],d[0])); P=lambda a,u: tuple(np.float32((x,y))+d*u*h+m*a*h); w='#7a3a3a' if not n else '#8a7fae'; k='#3a2740' if not n else '#0f1538'
        for u,s,o,v in BT:
            L=curve([P(0,u),P(s*o*.62,u+v*.40),P(s*o,u+v)],5); S.line(L,1.25,w,end=.5)
            for t_ in (.45,.72): c=np.float32(L[int(t_*(len(L)-1))]); S.line([c,c+d*h*.085+m*s*h*(.05 if t_<.6 else -.035)],.75,w,end=.35)
        S.line([P(0,0),P(-.008,.5),P(0,1)],4.0,k,end=1.0); S.line([P(0,0),P(-.008,.5),P(0,1)],2.8,'#fbf1e2' if not n else '#dcdcf0',end=.5)
        for i in range(6): u=.07+i*.115; s=(-1)**i; S.line([P(s*.042,u),P(-s*.004,u+.012)],1.0,'#2a2342' if not n else '#1a2150')
        if flag:
            for c,a,l in (((-.27,.86),200,5.6),((.35,.70),-20,6.0)): c=P(*c); S.area(turned(curve([(0,0),(l*.35,-l*.34),(l,0),(l*.35,l*.34),(0,0)],5),*c,a-25),'#7fb04a' if not n else '#7fa07a',edge=.6,edge_colour='#3a6a3c' if not n else '#1c3350',rough=.02)
            r_,hi_,dk=('#d23a2c','#f59a7a','#7a1f2c') if not n else ('#e2694c','#ffb78c','#3a1838'); c=np.float32(P(0,.36)); T=lambda p,sg: [(c[0]+sg*a,c[1]+v) for a,v in p]
            for sg in (-1,1): S.line(curve(T([(0,0),(2.6,3.2),(3.0,6.2),(5.4,9.2 if sg>0 else 8.0)],sg),5),2.5,r_,end=2.0); S.area(curve(T([(0,0),(4,-4.2),(8.6,-4.0),(9.2,.6),(5,2.0),(0,0)],sg),5),r_,edge=.7,edge_colour=dk,rough=.02); S.line(curve(T([(2.4,-1.2),(5.2,-2.4),(7.2,-1.6)],sg),4),.9,hi_)
            S.area(oval(*c,2.0,2.1),r_,edge=.7,edge_colour=dk,rough=.02)
    b.over.append(f)
def rim(y): return 1003+9*np.sin(y/88)+4*np.sin(y/37+1)
def scene(form='phone',px=1,night=False,crowns=True,words=True):
    desk=form=='desk'; w,h=FORM[form]['w'],FORM[form]['h']; P,sd,riv,la,hi=grow(form); lamp=(984,684) if desk else (364,764)
    ex=0 if desk else 400; b=Ground(w,h+ex,px,seed=7,night=night,lamp=(*lamp,34,185 if desk else 120) if night else None,tan=.42,period=400,base=h)
    def z(a): a=cv2.resize(a,(b.W,h*b.k),interpolation=cv2.INTER_CUBIC) if a.shape!=(h*b.k,b.W) else a; return np.pad(a,((0,ex*b.k),(0,0)),mode='edge')
    d,riv,la,hi=z(sd),z(riv),z(la),z(hi)
    if desk: c=26*b.k; d[:,:c]=cv2.GaussianBlur(np.repeat(d[:,c:c+1],8,1),(0,0),9*b.k)[:,:1]*np.linspace(1,0,c)[None]+d[:,c:c+1]*np.linspace(0,1,c)[None]; riv[:,:c]=0; la[:,:c]=la[:,c:c+1]
    for x,y,ax,ay in P.values():                                                # each crown stands dry
        R=np.hypot(b.X-x,b.Y-y)-(22 if not desk else 24)+1.6*b.n(16,81); d=np.minimum(d,R+0)
    edge=rim(b.Y)
    if not desk: d=np.minimum(d,(818+7*np.sin(b.X/38)+6*b.n(50,85))-b.Y)                        # and here
    d=np.minimum(d,(b.Y-(146+5*np.sin(b.X/47)+5*b.n(60,82))) if not desk else (edge-b.X-7-9*b.n(34,86)-4*b.n(11,85)))      # here she stopped digging
    d=cv2.GaussianBlur(d+.5*b.n(9,83),(0,0),.45*b.k); wat=np.maximum(d,la-1.); b.film=FL; b.far=60; b.surf=1.
    dig=smooth(0,14,-((146+5*np.sin(b.X/47)+5*b.n(60,82))-b.Y)) if not desk else smooth(0,130,edge-b.X)
    land_end=smooth(842,790,b.Y) if not desk else 1; dig=dig*land_end; rv=cv2.GaussianBlur(riv,(0,0),.35*b.k)*(d<0)*dig; near=np.min([np.hypot(b.X-x,b.Y-y) for x,y,_,_ in P.values()],0); rv*=smooth(20,24,near)
    b.d=np.maximum(wat,(rv-.42)*3.); b.cover(np.ones((b.H,b.W)),'sand')
    wet=smooth(-9,-1,d+2.5*b.n(14,84)); b.cover(wet*.85,'wet')
    land=smooth(0,7,-d)*dig; soft=smooth(4,95,edge-b.X) if desk else 1.; b.g+=-5.5*smooth(-3.2,3.0,d)*soft+1.0*soft*np.exp(-((d+4.6)/2.0)**2)-1.6*np.clip(rv*1.5,0,1)
    m=smooth(120,1500,hi)*land*smooth(19,26,near); b.g+=m*(7+2.2*b.n(12,86)+.8*b.n(5,87)); b.g+=.22*b.n(3.2,88)*land
    b.cover(np.clip(m*1.1-.45,0,.42),'snow')
    for j,(x,y,ax,ay) in P.items():                                             # led off its town: a raked line to the true spot
        D=math.hypot(x-ax,y-ay)
        if D>25: u=((ax-x)/D,(ay-y)/D); s0=20; b.groove([[(x+u[0]*s0,y+u[1]*s0),(ax,ay)]],1.0,2.0); b.groove([oval(ax,ay,1.2,1.2)],1.5,2.6)
    if not desk:
        F_=smooth(812,840,b.Y); b.F=F_; b.g=b.g*(1-F_)+F_*(.45*np.sin(((b.Y-h)/400*44*2*np.pi)+2.2*b.wrap(60,1)+1.2*b.wrap(20,2))*np.clip(.30+.5*b.wrap(70,3),0,.8)+.22*b.wrap(5,4)); b.covers.append((F_,'sand')); b.pale=F_*.16; b.words_on=True; b.dim=(772,819); b.dimall=True
    if desk:                                                                    # her plan ends in a raked border, four teeth of the rake, open where she kneels
        z_=random.Random(5); ys=[-20.]
        while ys[-1]<735: ys.append(ys[-1]+z_.uniform(46,74))
        for i in range(3): b.groove([np.float32([(rim(y0+(y1-y0)*u)+10+i*5.6+11*math.sin(math.pi*u)**.6,y0+(y1-y0)*u) for u in np.linspace(0,1,14)]) for y0,y1 in zip(ys,ys[1:])],1.25,2.4)
    lantern(b,*lamp)
    if desk:
        b.tan=.74; nora(b,(1010,818),(-.46,-.89),1.02); b.tan=.42; tracks(b,[(1078,470),(1064,520),(1068,575),(1054,628),(1062,668)]); 
        GE=((300,330,96,-28,.0),(352,300,90,-34,.7),(372,368,92,-25,-.6)); F=((rule,(950,868,-12,1.15)),(flask,(886,878,-24,1.05)))
    else: GE=((88,268,70,-34,.0),(128,236,66,-40,.8)); F=((rule,(296,792,-14,1.25)),(flask,(120,792,-24,1.1))); tracks(b,[(150,822),(190,812),(236,806),(262,808)])
    b.words=[]
    if crowns:
        st=lambda j:{'worth':'worth','perhaps':'perhaps','leave':'leave'}.get(WO[j]['group']) or STATE[j]
        for i,(j,(x,y,ax,ay)) in enumerate(P.items()): crown(b,x,y,st(j),5,18.5*(1.08 if desk else 1))
    for g in GE: not night and b.shade(goose(*g),1.0,.62)
    for f,a in F: f(b,None,*a)
    CI='#3d2350' if not night else '#ffe3a8'; t,l=('Ten are worth it','A withy marks what is on its way.')
    if words:
        if desk: b.carve(t,J(700),50,1040,214,align='left',d=3.2)
        else: b.carve(t,J(700),43,195,92,d=3.2)
    S=b.print_(); lantern_top(S,*lamp,night)
    for f,a in F: f(b,Dim(S,b,a[0],a[1]) if night else S,*a)
    if words:
        if desk: S.words(t,J(700),50,1040,214,CI); S.words(l,J(600),19,1040,246,CI)
        else: S.words(t,J(700),43,195,92,CI,'middle'); S.words(l,J(600),17,195,120,CI,'middle')
    S.touched=np.abs(S.C-b.c0).max(-1); return b,S,P
class Dim:
    """by night a thing takes the light of its place"""
    def __init__(d,S,b,x,y): d.S=S; d.I=float(b.I[int(min(b.h-1,y)*b.k),int(min(b.w-1,x)*b.k)])
    def c(d,c): return dusky(np.dstack([rgb(c).reshape(1,1,3),np.ones((1,1,1))]).astype(np.float32),d.I)[0,0,:3]
    def area(d,sh,c,**k): k.pop('edge_colour',0); d.S.area(sh,d.c(c),**k)
    def line(d,p,w,c,**k): d.S.line(p,w,d.c(c),**k)
    def words(d,tx,f,z,x,y,c,*a,**k): d.S.words(tx,f,z,x,y,d.c(c),*a,**k)
    def strokes(d,L): d.S.strokes([(q[0],q[1],d.c(q[2]),*q[3:]) for q in L])
_JB=json.load(open('TRIALS/looks/exam-34-jobs-studio-1-1798149787/user/jobs/data/jobs.json'))['jobs']
STATE={j:{'applied':'sent','interview':'talks','rejected':'over','missed':'over'}.get(q['state'],'perhaps') for j,q in zip(WO,_JB)}
STATES=('worth','perhaps','leave','sent','talks','over')
def pressed(f,w,px,inks):
    """printed at double size and reduced: the grain stays finer than a petal"""
    z=crayon.Sheet(w,w,px=px*2,seed=3,inks=inks,light=(1,-.1)).piece(f,w,w); a=z[...,3:]; q=cv2.resize(np.dstack([z[...,:3]*a,a]).astype(np.float32),(w*px,w*px),interpolation=cv2.INTER_AREA); return np.dstack([q[...,:3]/np.maximum(q[...,3:],1e-3),q[...,3]]).astype(np.float32)
def cut(state,px=3,night=False,w=60,at=(30,33),r=18.5):
    """one crown on clear ground, w x w points"""
    out=[]
    for full in (1,0):
        b=Ground(w,w,px,seed=7,night=night,tan=.42); b.cover(np.ones((b.H,b.W)),'sand')
        if full: crown(b,*at,state,5,r); o=b.over; lil=getattr(b,'lilac',None)
        c=b.paint_(); out.append(c if b.k==px else cv2.resize(c,(w*px,w*px),interpolation=cv2.INTER_AREA))
    q=lifted(*out,soft=.02); q[...,3]*=np.clip(1+.16*noise(w*px,w*px,.8*px,5),0,1.1)*smooth(w/2,w/2-4,np.hypot(*(np.mgrid[0:w*px,0:w*px]/px-w/2)))       # painted, then a little tooth; nothing at the rim
    q[...,3]=np.clip(q[...,3],0,1)
    if not o: return q
    b.night=night; z=pressed(lambda t:[f(t) for f in o],w,px,INKN if night else INKG)
    if lil: v=pressed(lil,w,px,['#f7c768','#7d35c4','#b98be8','#4b2f8c','#ecd2f0','#2a2342']); A=v[...,3:]+z[...,3:]*(1-v[...,3:]); z=np.dstack([(v[...,:3]*v[...,3:]+z[...,:3]*z[...,3:]*(1-v[...,3:]))/np.maximum(A,1e-3),A]).astype(np.float32)
    if state=='over': yy_,xx_=np.mgrid[0:w*px,0:w*px]/px; z[...,3]*=np.where(xx_>at[0]-2,smooth(r*1.10,r*.62,np.hypot(xx_-at[0],yy_-at[1])*(1-.10*np.abs(yy_-at[1])/r)),1)**.8      # the tongue runs out in wet sand
    A=z[...,3:]+q[...,3:]*(1-z[...,3:])
    return np.dstack([(z[...,:3]*z[...,3:]+q[...,:3]*q[...,3:]*(1-z[...,3:]))/np.maximum(A,1e-3),A]).astype(np.float32)
def chosen(px,night,w=60,at=(30,33)):
    """a warm ring laid round the one that is touched"""
    def f(t):
        q=lobed(*at,24.4,5,7,.10); t.line(q,8 if night else 5.5,'#ffd06a' if night else '#ffe9b0',closed=True); t.line(q,3.0,'#fff0b8' if night else '#f5a623',closed=True)
        if not night: t.line(lobed(at[0]-1.6,at[1]+.8,25.4,5,7,.10),1.2,'#7a4a3c',closed=True)
    return crayon.Sheet(w,w,px=px,seed=3,inks=INKN if night else INKG,light=(1,-.1)).piece(f,w,w)
def full(piece,w,h,px,x,y,at=(30,33)):
    q=np.uint8(np.clip(piece,0,1)*255+.5); c=np.zeros((h*px,w*px,4),np.uint8); a,b_=int(round((x-at[0])*px)),int(round((y-at[1])*px)); c[b_:b_+q.shape[0],a:a+q.shape[1]]=q; return c
def spots(to='/tmp/nora/fix/all/spots.json'):
    R={}
    for form in FORM:
        P,*_=grow(form); R[form]={}; Q=np.float64([v[:2] for v in P.values()])
        for j,(x,y,ax,ay) in P.items():                                         # the side with most room for a word
            best=[]
            for sd,(dx,dy) in dict(r=(1,0),l=(-1,0),b=(0,1),t=(0,-1)).items():
                c=np.float64([x+dx*50,y+dy*30]); free=min(60,np.abs((Q-c)/[1.6,1.]).max(1)[np.abs(Q-[x,y]).sum(1)>1].min()); lim=(form=='phone' and ((dx>0 and x>300) or (dx<0 and x<92))); best.append((free-(99 if lim else 0),sd))
            R[form][j]=[x,y,max(best)[1]]
    os.makedirs(os.path.dirname(to),exist_ok=True); json.dump(R,open(to,'w'),indent=1); return R
def everything(out,forms=('phone','desk'),nights=(False,True),pxs=dict(phone=3,desk=2),parts=('whole','ground','pieces')):
    sv=lambda a,p:(os.makedirs(os.path.dirname(p),exist_ok=True),Image.fromarray(a).save(p,compress_level=4)); spots(out+'/spots.json'); fact={}
    for form in forms:
        w,h=FORM[form]['w'],FORM[form]['h']; px=pxs[form]
        for ni in nights:
            sf='-night' if ni else ''
            for part in [p for p in parts if p!='pieces']:
                b,S,P=scene(form,px,ni,part=='whole',part=='whole'); im=S.pull(); c=b.plain; k_=.5 if ni else .3; im=np.where((S.touched<.02)[...,None],im*(1-k_)+c*k_,im)
                if form=='phone': F=cv2.resize(b.F,(im.shape[1],im.shape[0]),interpolation=cv2.INTER_AREA)[...,None]; im=im*(1-.6*F)+cv2.GaussianBlur(im,(0,0),1.6*px)*.6*F
                im=np.uint8(np.clip(im,0,1)*255+.5); H=h*px; sv(im[:H],f'{out}/{"ground/" if part=="ground" else ""}{form}{sf}.png')
                if form=='phone' and part=='ground':
                    n=24*px; ft=im[H:H+400*px].copy(); a=np.linspace(0,1,n)[:,None,None]; ft[-n:]=np.uint8(ft[-n:]*(1-a)+im[H-n:H]*a); Image.fromarray(ft).save(f'{out}/foot{sf}.webp',quality=84,method=6); Image.fromarray(ft).save(f'{out}/foot{sf}.png'); fact['foot'+sf]='#%02x%02x%02x'%tuple(int(v) for v in np.median(ft.reshape(-1,3),0))
            if 'pieces' in parts:
                for st in STATES+('chosen',):
                    r=18.5*(1.08 if form=='desk' else 1); q=chosen(px,ni) if st=='chosen' else cut(st,px,ni,r=r); x,y=w/2 if form=='phone' else 470,h/2; sv(full(q,w,h,px,x,y),f'{out}/pieces/{form}{sf}/{"chosen.on" if st=="chosen" else "crown."+st}.png')
                    if form=='phone': sv(np.uint8(np.clip(q,0,1)*255+.5),f'{out}/small/{st}{sf}.png')
    if fact: json.dump(fact,open(out+'/foot.json','w'))
    json.dump({'keep':{'phone':[50,760],'desk':[60,820]},'crown':{'says':'one saved job','over':1,'first':None,'centre':{'phone':[195,422],'desk':[470,450]},'copies':'spots.json'},'chosen':{'says':'the one that is touched','over':2,'first':None,'centre':{'phone':[195,422],'desk':[470,450]}},
      'words':{'title':{'phone':[24,54,342,46],'desk':[1040,170,350,56],'font':'Josefin Sans','weight':700,'size':43,'colour':'#3d2350','night':'#ffe3a8','align':'center'},'line':{'phone':[24,104,342,22],'desk':[1040,230,350,24],'font':'Josefin Sans','weight':600,'size':17,'colour':'#3d2350','night':'#ffe3a8','align':'center'}}},open(out+'/pieces/pieces.json','w'),indent=1)
if __name__=='__main__':
    a=sys.argv[1:]; px=[int(x) for x in a if x.isdigit()]; out=([x for x in a if '/' in x] or ['/tmp/nora/fix/all'])[0]
    everything(out,[x for x in a if x in FORM] or list(FORM),[True] if 'night' in a else [False] if 'day' in a else [False,True],dict(phone=px[0],desk=px[0]) if px else dict(phone=3,desk=2),[x for x in a if x in('whole','ground','pieces')] or ('whole','ground','pieces'))
