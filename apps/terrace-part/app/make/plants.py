"""The nine of the terrace, the can, the bottle. Every plant is one function (v, state, at, seed) in centimetres, foot at `at`,
drawn with its own pot, its own shadow and, when it is due, its own blue bottle: v = View(sheet, Eye). u: across, z: up."""
import sys, math, numpy as np
import os; L=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../.brain/look/hands'); sys.path.insert(0,L)
from paint import *; from world import Eye, curve, ribbon, font, rgb, mix
from shapely.geometry import Polygon as _P, box as B; from shapely.ops import unary_union
WALL_Y=320.; TOP=330.; DOOR=(186,264,226); STEP=(184,340,100,16)     # x0 x1 z ; x0 x1 y0 height
rad=math.radians
Polygon=lambda q:_P(q).buffer(0)
def ov(x,z,rx,rz,seed=0,r=.1,n=26): q=lump(0,0,2*rx,2*rz,seed=seed,rough=r,n=n); return q-(q.min(0)+q.max(0))/2+(x,z)
def way(x,z,a,l,hang=0,n=10):
    "a stalk: from x,z in direction a (degrees), bending down by `hang` radians"
    p=[(x,z)]; a=rad(a); s=1 if math.cos(a)>=0 else -1
    for i in range(n):
        if math.sin(a)>-.985 or hang<0: a-=s*hang/n
        p.append((p[-1][0]+math.cos(a)*l/n,p[-1][1]+math.sin(a)*l/n))
    return np.array(p)
def halves(p,w,shape=(0,.7,1,.92,.6,0)):
    "a leaf along the line p, w wide: its two halves"
    p=curve(p,3) if len(p)<6 else np.asarray(p,float); d=np.gradient(p,axis=0); n=np.c_[-d[:,1],d[:,0]]/np.maximum(1e-6,np.hypot(*d.T))[:,None]
    k=np.interp(np.linspace(0,1,len(p)),np.linspace(0,1,len(shape)),shape)[:,None]*w/2
    return np.concatenate([p,(p+n*k)[::-1]]),np.concatenate([p,(p-n*k)[::-1]])
SUN=('#7d3350','#74304f','#93a2dd')      # what only the sun throws: gone after dark
def near(e,q,lo=22):
    "a polygon or a stroke cut off before it comes behind the eye"
    q=[np.float64(k) for k in q]; d=[(k-e.at)@e.fwd-lo for k in q]; n=len(q); out=[]
    if min(d)>=0: return q
    for i in range(n):
        j=(i+1)%n
        if d[i]>=0: out.append(q[i])
        if (n>2 or i==0) and d[i]*d[j]<0: out.append(q[i]+(q[j]-q[i])*d[i]/(d[i]-d[j]))
    return out if len(out)>1 else [e.at+e.fwd*lo+e.right*(9e2+3*i)+e.up*(i%2) for i in range(n)]
class Nothing:
    def __getattr__(o,k): return lambda *a,**b:None
class View:
    def __init__(v,s,e,mode='all'):
        v.s,v.e,v.mode,v.real=(Nothing() if mode=='shade' else s),e,mode,s; v.R=np.random.default_rng(1); r=e.right[:2]; v.r=r/np.linalg.norm(r); v.d=e.ray[:2]/np.linalg.norm(e.ray[:2]); v.n=np.array([v.d[1],-v.d[0]])
    def poly(v,P,f,c,**k):
        if v.mode=='body' or (v.real.night and c in SUN): return
        for g in getattr(P,'geoms',[P]):
            if g.geom_type=='Polygon' and g.area>3: v.real.area(v.e.p(near(v.e,[f(x,y) for x,y in g.exterior.coords])),c,**k)
    def flat(v,P,c,z=0,**k): k.setdefault('size',6); k.setdefault('gaps',.02); v.poly(P,lambda x,y:(x,y,z),c,**k)
    def wall(v,P,c,**k): k.setdefault('size',6); k.setdefault('gaps',.02); v.poly(P,lambda x,z:(x,WALL_Y,z),c,**k)
    def throw(v,shapes,at,zf=0,wall=True,op=.62):
        "the shadow: over the floor (or the step), up the west wall, not into the open door"
        x,y,z=at; k=v.e.ray; F_,W_=[],[]
        for q in shapes:
            q=np.asarray(q,float); X,Y,Z=x+q[:,0]*v.n[0],y+q[:,0]*v.n[1],z+q[:,1]; t=(Z-zf)/-k[2]; F_.append(Polygon(np.c_[X+k[0]*t,Y+k[1]*t]).buffer(.4)); t=(WALL_Y-Y)/k[1]; W_.append(Polygon(np.c_[X+k[0]*t,Z+k[2]*t]).buffer(.4))
        v.flat(unary_union(F_).intersection(B(0,-60,STEP[1] if zf else 420,WALL_Y)),'#7d3350',zf,along=15,op=op,under=True)
        if wall: v.wall(unary_union(W_).intersection(B(0,zf,420,TOP)).difference(B(DOOR[0]-4,0,DOOR[1]+4,DOOR[2])),'#93a2dd',op=.72)
    def at(v,at):
        x,y,z=at; r=v.r; e=v.e; v.m=e.size(at); return lambda q:e.p(np.c_[x+np.asarray(q)[:,0]*r[0],y+np.asarray(q)[:,0]*r[1],z+np.asarray(q)[:,1]])
    def dabs(v,f,q,l,w,cols,a): v.s.dabs(f(q),np.asarray(l)*v.m,np.maximum(1.1,np.asarray(w)*v.m),np.array([rgb(c) for c in cols]),-np.asarray(a))
    def pot(v,at,prof,dry,col='#c65f35',saucer=None,wet=True,bloom=False):
        s,e=v.s,v.e; x,y,z=at; r0=prof[0][0]
        if not dry and wet: v.flat(Polygon(ov(x+4,y-3,prof[-1][0]*1.5,prof[-1][0]*1.3,int(x),.22)),'#7a2f2c',z+.1,op=.72)
        v.flat(Polygon(ov(x+3,y+2,r0*1.45,r0*1.2,2,.05)),'#4d2440',z+.1,op=.6)
        c=tone(col,.34) if dry else col
        if saucer: T=e.turned([(saucer*.8,0),(saucer,3.4)],at); s.area(T.body,tone(c,-.12)); s.area(T.top,tone(c,-.42) if dry else '#5b2a35')
        at2=(x,y,z+(1.4 if saucer else 0)); T=e.turned(prof,at2); m=e.size(at); b=T.body; s.area(b,c,along=82,gaps=0)
        x0,x1=b[:,0].min(),b[:,0].max(); P=Polygon(b).buffer(0); y0,y1=b[:,1].min(),b[:,1].max(); w=x1-x0
        for a0,a1,cc,op in ((.62,1,tone(c,-.34),.75),(.82,1,tone(c,-.6),.7),(.1,.3,tone(c,.34),.8)):
            g=P.intersection(Polygon([(x0+w*a0,y0),(x0+w*a1,y0),(x0+w*(a1-.03),y1),(x0+w*(a0+.02),y1)]))
            if g.area>4 and g.geom_type=='Polygon': s.area(np.array(g.exterior.coords),cc,along=84,gaps=.12,op=op,under=False,dry=.5)
        if bloom:
            for i in range(4): q=ov(x0+w*(.25+.17*i),y1-(6+5*(i%2))*m*.5,w*.09,m*(3+i%3),i,.3); s.area(q,'#f0cfae',op=.55,under=False,gaps=.2)
        R,h=prof[-1]; s.area(T.top,tone(c,.2)); T2=e.turned([(R*.84,h-1.5),(R*.84,h-1)],at2); s.area(T2.top,'#d9b48c' if dry else '#43262a')
        if dry:
            c0=T2.top.mean(0); hw=np.ptp(T2.top[:,0])/2; hh=np.ptp(T2.top[:,1])/2
            for a in (.3,1.4,2.5,3.7,5.1): s.line([c0+(hw*.1*math.cos(a),hh*.1),c0+(hw*.5*math.cos(a+.3),hh*.5*math.sin(a+.3)),c0+(hw*.9*math.cos(a),hh*.9*math.sin(a))],max(.8,.7*m),'#8a5638')
        s.line(T.top[np.argsort(T.top[:,0])][:0].tolist() or [T.top[i] for i in range(len(T.top)//2,len(T.top))] ,max(1,.9*m),tone(c,.45)) if m>1.1 else 0
        return at2[2]+h-1
SH=lambda r,h:[[(-r*.75,0),(r*.75,0),(r*1.05,h),(-r*1.05,h)]]      # a pot's own outline for its shadow
PROF=lambda r,h:[(r*.68,0),(r*.95,h*.78),(r*1.09,h*.79),(r*1.1,h)]
def sun(u,z,W,H): return -.55*u/W+.6*z/H                             # how lit a leaf is in its crown, about -1..1
def pick(cols,k): return cols[int(np.clip((k*.5+.5)*len(cols),0,len(cols)-1))]

def bottle(v,at,k=1.,glow=True,zf=None):
    "the water that stood overnight: there only where one is due"
    s,e=v.s,v.e; x,y,z=at; d=v.d; n=np.array([-d[1],d[0]])
    if glow:
        lim=B(-20,-60,420,WALL_Y-1) if at[1]<WALL_Y else B(-20,-60,420,WALL_Y+60); g=lambda q:Polygon([(x+n[0]*-u*k+d[0]*w*k*1.55,y+n[1]*-u*k+d[1]*w*k*1.55) for u,w in q]).buffer(.3).intersection(lim)
        for q,c,op in ((curve([(-9,-1),(9,-1),(10.5,6),(10,17),(6,23),(3,27),(3,38),(-3,38),(-3,27),(-6,23),(-10,17),(-10.5,6)],5,True),'#2c50de',.78),(curve([(-5,4),(4,3),(6,10),(5,17),(1,24),(-4,20),(-7,12)],5,True),'#5c98ff',.85),(curve([(-3,6),(0,6),(2,12),(1,19),(-2,17),(-4,11)],5,True),'#d9efff',.95),(curve([(-.9,26),(.9,26),(.8,35),(-.8,35)],4,True),'#a5d0ff',.9)): v.flat(g(q),c,z+.2,op=op,size=2.6)
    f=v.at(at); K=lambda q:f(np.array(q)*k); m=v.m*k
    out=curve([(-9,-.6),(0,-1.6),(9,-.6),(10,4),(10,17),(6,23.5),(3,27),(2.8,33),(-2.8,33),(-3,27),(-6,23.5),(-10,17),(-10,4)],5,True)
    s.area(K(out),'#1c3fc4',along=88,gaps=0); s.area(K([(3,1),(9,1),(9.3,17),(5,23),(4,16)]),'#122a86',gaps=0); s.area(K([(-4,1),(2,1),(3,12),(-1,19),(-5,16)]),'#3f7bf5',gaps=.05); s.area(K([(-8.6,4),(-6,4),(-6,17),(-8.4,16)]),'#d4ecff',gaps=0)
    s.line(K([(-1.7,25),(-1.6,31)]),1.6*m,'#a9d2ff'); s.line(K([(-3.8,32),(3.8,32)]),2*m,'#6f9dff'); s.area(K([(-2.4,32.6),(2.4,32.6),(2.9,38),(-2.9,38)]),'#e2b271',gaps=0)

def aloe(v,st,at,seed=0,bot=(-6,-60)):
    R=np.random.default_rng(seed+3); s=v.s; dry=st=='thirsty'; r,h=18,22; lv=[]
    if dry: bottle(v,(at[0]+bot[0],at[1]+bot[1],at[2]),1.02)
    A=(176,6,166,16,152,30,140,42,126,57,112,70,101,84,92) 
    for i,a in enumerate(A):
        l=(40+i*.8+R.uniform(-2,2)); hang=(1.55+R.uniform(-.25,.35))*(1-.035*i) if dry else -.22
        a2=a if not dry else (a+90)/2 if i<8 else a; lv.append((way((a-90)/-22,h+1,a2,l*(1.12 if dry else 1),hang),8.4 if dry else 10,i))
    v.throw(SH(r,h)+[ribbon(p,w,.6,w) for p,w,_ in lv],at,zf=at[2]); v.pot(at,PROF(r,h),dry,'#b9552f',saucer=20); f=v.at(at); m=v.m
    lo,mi,hi=(('#5f5a3c','#6e5540','#586641'),('#94904f','#a5834f','#8a9a5a'),('#c9bd72','#d6aa6c','#bccb86')) if dry else (('#1f5a58','#24645c','#2c6f60'),('#3f8a78','#4d9a80','#5faa88'),('#8cc7a2','#a0d3a8','#b4deb0'))
    for p,w,i in lv:
        k=i%3; a,b=halves(p,w,(.9,1,.94,.8,.55,.05)); up=a if p[-1][0]>p[0][0] else b; dn=b if up is a else a
        s.area(f(np.concatenate([a[:len(p)],a[len(p):],b[len(p):][::-1]])) if 0 else f(dn),lo[k],gaps=0); s.area(f(up),mi[k],gaps=0)
        q=np.asarray(p); s.line(f(q[1:-1]+(0,w*.16)),w*.26*m,hi[k],end=.6)
        tip=q[-3:]; s.line(f(tip),1.6*m,'#8a3b2c' if dry else '#d9a05c',end=.5)
        d=np.gradient(q,axis=0); n=np.c_[-d[:,1],d[:,0]]/np.hypot(*d.T)[:,None]; kk=np.array([.98,.95,.9,.86,.8,.7,.6])*w/2
        if m>1.4: t=np.concatenate([q[2:9]+n[2:9]*kk[:,None],q[2:9]-n[2:9]*kk[:,None]]); v.dabs(f,t,1.9,.8,['#f1d9a8' if dry else '#e2efc4']*14,R.uniform(40,140,14))

def lemon(v,st,at,seed=0,bot=(-42,-44)):
    R=np.random.default_rng(seed+11); s=v.s; dry=st=='thirsty'; r,h=26,38; tw,lf=[],[]
    if dry: bottle(v,(at[0]+bot[0],at[1]+bot[1],0),1.15)
    trunk=curve([(0,h),(3,66),(-1,94)]); 
    for a,l,x,z in ((160,36,-1,92),(134,46,-1,94),(104,50,-1,94),(74,48,-1,94),(46,47,0,94),(20,36,0,92),(178,27,-1,88),(4,25,0,88)):
        p=way(x,z,a,l,(.5 if dry else .1)); tw.append((p,2.6))
        for j in (3,5,7,9):
            for sg in (-1,1):
                if R.random()<.88: q=way(*p[j],a+sg*R.uniform(28,62),R.uniform(8,15),.9 if dry else .15,5); tw.append((q,1.1)); lf+=[(*q[2],a),(*q[4],a),(*q[5],a)]
        lf+=[(*p[i],a) for i in (4,6,8,10)]
    lf=[(x+R.normal(0,1.6),z+R.normal(0,1.6),a) for x,z,a in lf]; R.shuffle(lf); P=[]
    for x,z,a in lf:
        aa=-90+R.normal(0,17)+(x*.25) if dry else (a*.5+R.uniform(-70,150)); P.append((way(x,z,aa,R.uniform(10,14),.1 if dry else .5,6),R.uniform(3.6,5) if dry else R.uniform(5.4,7),sun(x,z-124,46,46)+R.normal(0,.25)))
    v.throw(SH(r,h)+[ribbon(trunk,6,4)]+[ribbon(p,w,w) for p,w in tw]+[ribbon(p,1,.5,w) for p,w,_ in P],(at[0],at[1],at[2])); v.pot(at,PROF(r,h)[:2]+[(r*1.12,h*.8),(r*1.12,h)],dry,'#c8643a',saucer=30); f=v.at(at); m=v.m
    if v.e.size(at)>1.1:
        for u in np.linspace(-.75,.75,7): s.line(f(curve([(u*r-3,h*.62+abs(u)*0),(u*r,h*.56),(u*r+3,h*.62)])),1.2*m,'#a9502f' if not dry else '#c07a4e')
    s.line(f(trunk),6*m,'#6d5040',end=4.4*m); s.line(f(trunk+(-1,0)),2*m,'#c39a74',end=1.2*m)
    for p,w in tw: s.line(f(p),max(1,w*m),'#6b5a3a' if dry else '#5d5a34',end=max(.8,w*m*.4))
    C=('#5f6a30','#7d8238','#9c9a42','#bdb352','#dccb6c') if dry else ('#174a30','#236339','#36803f','#5a9e45','#94c455')
    for p,w,k in sorted(P,key=lambda q:q[2]+R.normal(0,.35)):
        a,b=halves(p,w); s.area(f(a),pick(C,k),gaps=0); s.area(f(b),pick(C,k-.42),gaps=0); s.line(f(p[1:-1]),max(.8,.5*m),tone(pick(C,k),.35))
    x,z=-17,83; s.line(f([(x+3,z+19),(x+1,z+14),(x,z+9)]),1.4*m,'#5d5a34')
    s.area(f(np.array([(x,z)])+1.3*curve([(-6,1),(-4.4,6),(0,7.6),(4.6,6),(6,0),(4.4,-6),(1.2,-8.4),(0,-10.4),(-1.4,-8.4),(-4.8,-5.4)],4,True)),'#ffce1a',round=1,gaps=0); s.area(f(ov(x-2.3,z+2.4,1.7,2.6)),'#fff3a6',gaps=0); s.area(f(halves(way(x+1,z+10,-25,11,.6),5)[0]),C[2],gaps=0); s.area(f(halves(way(x+1,z+10,-25,11,.6),5)[1]),C[3],gaps=0)

def strelitzia(v,st,at,seed=0,bot=(36,-24)):
    R=np.random.default_rng(seed+5); s=v.s; dry=st=='thirsty'; r,h=18,27; L_=[]
    if dry: bottle(v,(at[0]+bot[0],at[1]+bot[1],0))
    for i,(a,l,b) in enumerate(((119,44,38),(60,48,40),(111,64,44),(68,64,44),(104,80,46),(77,80,46),(95,92,42),(88,62,42))):
        q=way((90-a)/9,h,a,l+R.uniform(-2,3),.9 if dry else .16); d=q[-1]-q[-2]; aa=math.degrees(math.atan2(d[1],d[0])); L_.append((q,way(*q[-1],aa+(10 if a<90 else -10)*(-1 if not dry else 1),b*.86,1.7 if dry else .42),16 if not dry else 10,i))
    v.throw(SH(r,h)+[ribbon(q,2.4,2) for q,*_ in L_]+[ribbon(p,3,1,w) for _,p,w,_ in L_],at); v.pot(at,PROF(r,h),dry,'#d99a3c',saucer=23); f=v.at(at); m=v.m
    D,U,V=(('#5e6b43','#717a48'),('#8f9558','#a3a462'),'#d9cf96') if dry else (('#175a52','#1f6a5a'),('#3b9076','#56a784'),'#cfe6b4')
    for q,p,w,i in L_:
        s.line(f(q),3*m,'#7f9a4c' if not dry else '#9a955a',end=2*m); s.line(f(q+(-.6,0)),1*m,'#c6d28a')
        a,b=halves(p,w,(.12,.62,.95,1,.93,.7,.05)); lit,sh=(b,a) if p[-1][0]>p[0][0] else (a,b); lit,sh=(a,b) if a[len(a)*3//4][0]<b[len(b)*3//4][0] else (b,a)
        s.area(f(sh),D[i%2],gaps=0); s.area(f(lit),U[i%2],gaps=0); n=len(p)
        for j in (4,6,8):
            if (i+j)%3: e_=sh[len(sh)-1-j]; s.line(f([p[j-1]*.35+e_*.65,e_]),1.1*m,U[i%2])
        s.line(f(p),1.5*m,V,end=.7*m)
    if not dry: q=way(2,h,80,66,.1); s.line(f(q),2.4*m,'#6f8a4a'); t=q[-1]; s.area(f(ribbon([t,t+(9,3),t+(22,8)],5,.5,4.4)),'#3f6f62',gaps=0); s.line(f([t+(1,2),t+(20,8)]),1.2*m,'#d8563a')

def monstera_leaf(w,hang,turn,R):
    "a broad heart cut into fingers: deep slits that run in from the edge towards the rib"
    def side(sg):
        o=[(sg*.10,.16),(sg*.34,.20),(sg*.52,.06)]
        for i,(z,W) in enumerate(((-.02,.62),(-.22,.66),(-.43,.62),(-.64,.50),(-.83,.33))):
            o+=[(sg*W,z-.05),(sg*(W+.02),z-.13),(sg*(W-.15),z-.165)]
            if i<4: o+=[(sg*.17,z-.055),(sg*.16,z-.085)]
        return o
    q=np.array([(0,0)]+side(1)+[(0,-1.12)]+side(-1)[::-1])*w*(1-.12*hang,1); a=rad(turn); return q@np.array([[math.cos(a),math.sin(a)],[-math.sin(a),math.cos(a)]])
def monstera(v,st,at,seed=0,bot=(-34,-14)):
    R=np.random.default_rng(seed+8); s=v.s; dry=st=='thirsty'; r,h=20,32; v.pot(at,[(r*.8,0),(r*1.05,h*.6),(r,h)],dry,'#b98a4e',wet=False); f=v.at(at); m=v.m
    if dry: bottle(v,(at[0]+bot[0],at[1]+bot[1],at[2]),1.0)
    st_=curve([(0,h),(4,80),(-2,130),(3,176)]); s.line(f(st_),4.4*m,'#5a6b3c',end=3*m)
    for i,(z0,a,l,w,t) in enumerate(((86,150,26,34,-34),(98,28,24,34,30),(122,152,30,38,-30),(140,30,27,38,32),(160,140,22,36,-24),(172,62,20,33,20))):
        q=way(st_[int((z0-h)/144*(len(st_)-1)),0],z0,a,l,1.2 if dry else .4); s.line(f(q),1.8*m,'#7c9a52'); g=monstera_leaf(w*.92,1 if dry else 0,t*(.8 if dry else 1.7),R)+q[-1]
        new=i==5; c=('#a9cf58','#c9e27c') if new else (('#2c6a45','#4b8a52') if i%2 else ('#245c44','#3f7d4c')) if dry else (('#1f7a4a','#46a35c') if i%2 else ('#196a46','#3a9455'))
        s.area(f(g),c[0],gaps=0); c0=q[-1]; k=len(g)//2; s.area(f(np.concatenate([[c0],g[k:]])),c[1],under=True,gaps=0); tip=g[len(g)//2]; s.line(f([c0,tip]),1.1*m,'#b9d68c')
        for j in (.25,.45,.62): u=c0*(1-j)+tip*j; s.line(f([u,u+(9*(1-j*.6),-1.5)]),.7*m,'#b9d68c'); s.line(f([u,u+(-9*(1-j*.6),-1.5)]),.7*m,'#b9d68c')

def bougainvillea(v,st,at,seed=0,bot=(24,-48)):
    "at: where its stem leaves the ground, before the wall; the crown is given on the wall itself"
    R=np.random.default_rng(seed+2); s,e=v.s,v.e; dry=st=='thirsty'; X=at[0]
    f=lambda q:e.p(np.c_[X+np.asarray(q)[:,0],np.full(len(q),WALL_Y-10.),np.asarray(q)[:,1]]); m=v.m=e.size((X+80,WALL_Y,200))
    bl=[(ov(x,z,a,b,i,.24),k) for i,(x,z,a,b,k) in enumerate(((-24,248,26,26,.2),(6,268,38,36,.5),(-2,226,24,22,.1),(48,292,38,26,.6),(38,250,22,20,.1),(92,316,40,24,.5),(136,306,38,36,.2),(176,300,44,42,.1),(226,310,50,52,0),(140,262,20,18,-.3),(208,254,30,14,-.4)))]
    U=unary_union([Polygon(q).buffer(0) for q,_ in bl]); sh=Polygon([(X+x+16,z-20) for x,z in U.exterior.coords]).buffer(0); v.wall(sh.intersection(B(0,20,420,TOP)).difference(B(DOOR[0]-4,0,DOOR[1]+4,DOOR[2]-6)),'#93a2dd',op=.8)
    v.flat(Polygon(ov(X,at[1]-6,17,10,4,.2)),'#dcb58c' if dry else '#4b2a2c'); v.flat(Polygon(ov(X+5,at[1]-3,8,4,4,.2)),'#5d2c40',op=.6)
    for q,w in (([(0,0),(-5,60),(4,130),(-4,190),(-2,250)],8.5),([(2,40),(10,100),(2,160),(30,230),(60,285)],5.5),([(-2,120),(-16,180),(-22,240)],3.8),([(60,282),(110,306),(170,296),(230,300)],4.5)): c=curve(q); s.line(f(c),w*m,'#6b4a48',end=w*m*.5); s.line(f(c+(-w*.2,0)),w*m*.3,'#c4977c',end=w*m*.12)
    U2=np.array(U.exterior.coords); s.area(f(U2),'#5a1a52',size=9,gaps=.05); from shapely import contains_xy
    a=U2.min(0)+R.random((5200,2))*np.ptp(U2,0); O=U.buffer(5); q=a[contains_xy(O,a[:,0],a[:,1])]
    lum=np.zeros(len(q))-1.
    for p,_ in bl: c=(p.min(0)+p.max(0))/2; w=np.ptp(p,0)/2; d=(q-c)/w; inn=(d**2).sum(1)<1.25; lum[inn]=np.maximum(lum[inn],-.5*d[inn,0]+.62*d[inn,1]-.25*(d[inn]**2).sum(1)) if 1 else 0
    lum+=R.normal(0,.2,len(q)); gr=q[:900]; v.dabs(f,gr,7.5,4,[('#2f5a34','#4f7d38','#7ea048')[i%3] for i in range(len(gr))],R.normal(-85,14,len(gr)) if dry else R.uniform(0,180,len(gr)))
    C=('#6a1258','#8f1a6c','#b32280','#cf3590','#e35aa4','#f08bbd') if dry else ('#74105f','#a01578','#cc1c8c','#ea35a0','#fa66b8','#ffa0d2')
    q,lum=q[900:],lum[900:]; o=np.argsort(lum+R.normal(0,.25,len(q))); q,lum=q[o],lum[o]; n=len(q); hang=R.normal(-88,20,n) if dry else R.uniform(0,180,n)
    v.dabs(f,q,R.uniform(5,8,n),R.uniform(3.6,5.6,n),[pick(C,k*1.25+.12) for k in lum],hang)
    if dry:     # tresses that hang, and what has already dropped
        for x0,z0 in ((-34,222),(-8,206),(14,212),(36,232),(136,246),(152,250),(196,244),(228,242)):
            t=np.arange(0,R.uniform(16,30),2.6); z=np.c_[x0+np.sin(t/7)*2+R.normal(0,1.8,len(t)),z0-t]; v.dabs(f,z,6,4,[C[int(i)] for i in R.integers(1,5,len(t))],R.normal(-88,14,len(t)))
        k=46; y=np.minimum(WALL_Y-6,WALL_Y-abs(R.normal(0,48,k))-4); x=np.clip(X+R.normal(35,60,k),6,178); g=e.p(np.c_[x,y,np.full(k,.5)]); s.dabs(g,6*m,3*m,np.array([rgb(C[int(i)]) for i in R.integers(2,6,k)]),R.uniform(-30,30,k))
    if dry: bottle(v,(X+bot[0],at[1]+bot[1],0),1.3)


def star(r,R,n=5):
    q=[]
    for i in range(n): a=rad(90+(i-(n-1)/2)*(250/n)); q+=[(math.cos(a-.42)*r*.34,math.sin(a-.42)*r*.34),(math.cos(a-.2)*r*.8,math.sin(a-.2)*r*.8),(math.cos(a)*r,math.sin(a)*r),(math.cos(a+.2)*r*.8,math.sin(a+.2)*r*.8)]
    return np.array(q+[(0,-r*.25)])
def passion(v,st,at,seed=0,bot=(-24,-16)):
    R=np.random.default_rng(seed+6); s,e=v.s,v.e; dry=st=='thirsty'
    if dry: bottle(v,(at[0]+bot[0],at[1]+bot[1],0),.95)
    v.pot(at,PROF(13,20),dry,'#b9552f'); g=v.at(at); m=v.m; t=np.linspace(0,1,90); zz=20+t*258; xx=8.5*np.sin(t*21)*(1-.2*t)+3; line=np.c_[xx,zz]
    lv=[(x+sg*R.uniform(6,14)*(1 if z>40 else .5),z+R.uniform(-3,3),sg,R.uniform(6.5,9.5)) for x,z in line[4::2] for sg in ((-1,1) if R.random()<.55 else (R.choice((-1,1)),))]
    v.throw([ov(x,z,w*.8,w*.8,1,.2,8) for x,z,_,w in lv],at,op=.4); s.line(g(line),2*m,'#4f7a34',end=1.2*m)
    for i in range(5,88,9): x,z=line[i]; sg=1 if i%2 else -1; k=np.linspace(0,13,34); s.line(g(np.c_[x+sg*(5+k*.95)+np.where(k>7,np.cos(k*3)*1.9*(1-k/16),0),z+4+k*.5+np.where(k>7,np.sin(k*3)*1.9*(1-k/16),0)]),max(.9,.6*m),'#a9c46a')
    C=('#5b6d38','#7d8646','#a39f58') if dry else ('#1c5a38','#2f7a40','#5da04c','#8fc25e')
    for x,z,sg,w in lv:
        p=star(w*(.8 if dry else 1),R)*((.6,1) if dry else (1,1)); a=(math.pi if dry else -sg*R.uniform(.2,1.2)); p=p@np.array([[math.cos(a),math.sin(a)],[-math.sin(a),math.cos(a)]])+(x,z); c=pick(C,-sg*.5+R.normal(0,.35)); s.area(g(p),c,gaps=0); s.line(g([(x,z),p[10]]),max(.8,.5*m),tone(c,.4))
    if not dry:
        x,z=-3,226
        for k,(rr,cc) in enumerate(((14,'#f7f3ff'),(13,'#dfe4ff'))):
            for i in range(5): a=rad(i*72+k*36+8); s.area(g(halves([(x+math.cos(a)*2,z+math.sin(a)*2),(x+math.cos(a)*rr*.5,z+math.sin(a)*rr*.5),(x+math.cos(a)*rr,z+math.sin(a)*rr)],6.2)[0]),cc,gaps=0); s.area(g(halves([(x+math.cos(a)*2,z+math.sin(a)*2),(x+math.cos(a)*rr*.5,z+math.sin(a)*rr*.5),(x+math.cos(a)*rr,z+math.sin(a)*rr)],6.2)[1]),'#ffffff',gaps=0)
        a=np.linspace(0,2*math.pi,30,endpoint=False); v.dabs(g,np.c_[x+np.cos(a)*6.4,z+np.sin(a)*6.4],4.6,1,['#3a49c8','#6a5ad8']*15,np.degrees(a)); s.area(g(ov(x,z,3,3)),'#5b2a6e',gaps=0); s.area(g(ov(x,z,1.9,1.9)),'#e6e08a',gaps=0)

def geranium(v,st,at,seed=0,bot=(-1,24,-33)):          # its bottle stands on the wall below the railing
    R=np.random.default_rng(seed+9); s=v.s; dry=st=='thirsty'; dry and bottle(v,(at[0]+bot[0],at[1]+bot[1],at[2]+bot[2]),.8,glow=False); r,h=11,16; f=v.at(at); m=v.m
    lv=[(R.normal(0,9.5),h+5+abs(R.normal(0,6.5)),R.uniform(4.2,5.8)) for _ in range(30)]; lv=[(x,z-(7 if dry else 0),w) for x,z,w in lv]; um=((-13,37,6.4),(1,43,7),(13,35,6),(-3,31,5))
    v.throw(SH(r,h)+[ov(x,z,w,w,1,.1,9) for x,z,w in lv+list(um)],at,zf=0); v.pot(at,PROF(r,h),dry,'#c8623a',wet=False); f=v.at(at); C=('#6b6f38','#8f8c48','#b3a65a') if dry else ('#1f5e35','#36803f','#62a648','#9bcb5e')
    for x,z,w in sorted(lv,key=lambda q:-q[1]): c=pick(C,sun(x,z-24,18,14)+R.normal(0,.25)); p=ov(x,z,w,w*(.6 if dry else .82),int(w*99),.16,14); s.area(f(p),c,gaps=0); s.line(f(ov(x,z,w*.55,w*.42,1,.05,9)),max(.9,.9*m),tone(c,-.35))
    for x,z,w in um:
        dz=-9 if dry else 0; s.line(f([(x*.4,h+6),(x*.8,(h+z)/2+dz/2),(x,z+dz)]),1.2*m,'#7f9a4c'); n=20; a=R.uniform(0,6.28,n); d=np.sqrt(R.random(n))*w; q=np.c_[x+np.cos(a)*d,z+dz+np.sin(a)*d*.8]
        s.area(f(ov(x,z+dz,w,w*.8,3,.15,14)),'#a81420',gaps=0); v.dabs(f,q,4.2,3,[pick(('#b3121f','#d81e1e','#f2341f','#ff6a45'),sun(i-x,j-z-dz,w,w)+.1) for i,j in q],R.uniform(0,180,n))
def lavender(v,st,at,seed=0,bot=(-1,24,-33)):          # its bottle stands on the wall below the railing
    R=np.random.default_rng(seed+4); s=v.s; dry=st=='thirsty'; dry and bottle(v,(at[0]+bot[0],at[1]+bot[1],at[2]+bot[2]),.8,glow=False); r,h=12,17; f=v.at(at); n=330; a=R.uniform(8,172,n); d=np.sqrt(R.random(n)); q=np.c_[np.cos(np.radians(a))*d*17,h+3+np.sin(np.radians(a))*d*21-(5 if dry else 0)]
    v.throw(SH(r,h)+[ov(0,h+11,17,13,2,.12)],at,zf=0); v.pot(at,PROF(r,h),dry,'#e6cfa2',wet=False); f=v.at(at); s.area(f(ov(0,h+9,15,10,2,.12)),'#5f6f62' if not dry else '#7d745c',gaps=0); s.line(f([(-4,h),(-7,h+7)]),2*v.m,'#6d5040'); s.line(f([(3,h),(6,h+8)]),2*v.m,'#6d5040')
    C=('#8d8264','#aea27c','#cdc29a') if dry else ('#56705f','#7a9480','#a3b89c','#ced9b9'); o=np.argsort(sun(q[:,0],q[:,1]-28,17,14)+R.normal(0,.3,n)); q,a,d=q[o],a[o],d[o]
    v.dabs(f,q,R.uniform(6,9,n),1.5,[pick(C,sun(x,z-28,17,14)*1.2+R.normal(0,.2)) for x,z in q],(-60 if dry else 1)*np.ones(n)*0+np.where(dry,-np.abs(a-90)-60,a))
def caper(v,st,at,seed=0,bot=None):
    "at: the crack in the inner face of the parapet, x = 0"
    R=np.random.default_rng(seed+7); s,e=v.s,v.e; f=lambda q:e.p(np.c_[np.full(len(q),2.),at[1]+np.asarray(q)[:,0],at[2]+np.asarray(q)[:,1]]); m=v.m=e.size(at)
    s.line(f([(-26,9),(-14,3),(-5,4),(0,0),(9,-4),(17,-1),(27,-7)]),2.2*m,'#55508a',end=.8); s.line(f([(-5,4),(-9,-6)]),1.2*m,'#55508a',end=.6)
    stm=[way(0,0,a,l,b,12) for a,l,b in ((164,33,1.3),(140,30,1.6),(196,27,.8),(238,30,.3),(20,32,1.3),(44,28,1.7),(-12,27,.8),(-52,31,.3),(90,17,1.4),(268,30,.1))]
    for p in stm: s.area(f(ribbon(p+(5,-6),2,1,7)),'#8d97d6',op=.6,gaps=.1)
    for p in stm:
        s.line(f(p),1.5*m,'#8c4f3c',end=.8*m)
        for j in range(2,13):
            for sg in (-1,1): x,z=p[min(j,len(p)-1)]; w=R.uniform(2.3,3.5)*(1.15-.03*j); q=ov(x+sg*2.9*R.uniform(.6,1),z+R.uniform(-2.4,2.4),w,w*.86,int(R.integers(99)),.06,12); c=('#3f7466','#5c9479','#8bbd94','#a9cf9c')[int(R.integers(4))]; s.area(f(q),c,gaps=0)
        x,z=p[-1]; s.area(f(ov(x,z,1.4,1.9)),'#d8dc9a',gaps=0)

def can(v,st,at,seed=0,flip=1):
    "zinc, long spout, brass rose: stands beside the one that has waited longest"
    s=v.s; x=np.array([1,1.]); S=lambda q:np.asarray(q,float)*(flip,1); body=curve([(-15,0),(0,-2.6),(15,0),(14,13),(12.6,26),(0,28),(-12.6,26),(-14,13)],5,True)
    sp=curve([(12,6),(23,15),(36,35)]); hd=curve([(-12,24),(-25,27),(-25,11),(-14,6)]); bow=curve([(-10,26),(-7,40),(5,41),(11,26)])
    v.throw([S(body),S(ribbon(sp,6,3)),S(ribbon(hd,2.4)),S(ribbon(bow,2.4)),S([(33,37),(41,33),(39,29),(32,33)])],at,zf=at[2]); f0=v.at(at); f=lambda q:f0(S(q)); m=v.m
    s.line(f(hd),3*m,'#3f6478'); s.line(f(hd+(-.6,.6)),1.1*m,'#cfe8ea'); s.line(f(sp),6.4*m,'#4f7a8c',end=3.4*m); s.line(f(sp+(-1,1.2)),2*m,'#d9eff0',end=1.1*m); s.line(f([(9,20),(24,19)]),1.5*m,'#3f6478')
    s.area(f(body),'#8fb6c0',along=88,gaps=0); s.area(f([(5,-1.6),(15,0),(14,13),(12.6,26),(6,27)]),'#547f92',gaps=.03,along=88); s.area(f([(11,-.6),(15,0),(14,13),(12.6,26),(10.6,26)]),'#d08a62',gaps=.1,along=88); s.area(f([(-11,-1),(-6,-2),(-5.6,25),(-10,25)]),'#eef8f2',gaps=.05,along=88)
    for z in (4,21): s.line(f(curve([(-14.6,z+.6),(0,z-2),(14.4,z+.6)])),1.5*m,'#46707f'); s.line(f(curve([(-14.4,z+2),(0,z-.6),(5,z-.4)])),.8*m,'#e4f3f0')
    s.area(f(ov(0,26.4,12.6,3.6,1,.01)),'#d5e8e6',gaps=0); s.area(f(ov(0,26.2,10.8,2.7,1,.01)),'#1f4560',gaps=0); s.area(f(ov(-3,25.8,5,1.1,1,.02)),'#6fb4e0',gaps=0)
    s.line(f(bow),2.8*m,'#46707f'); s.line(f(bow+(-.4,.6)),1*m,'#dff0ee'); s.area(f([(33,38),(42,34),(39,28.4),(32.6,33)]),'#d9a441',gaps=0); s.area(f([(39.6,36),(42.6,34.4),(39.8,28),(37.6,29)]),'#8f5f28',gaps=0)
