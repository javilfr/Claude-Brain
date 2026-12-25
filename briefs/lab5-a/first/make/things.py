"""Every single thing on Nora's beach. Drawn into the sand: tree(), prints(), tracks(). Lying on it, called twice: f(b, None, ...) throws its
shade before the ground is printed, f(None, s, ...) draws the thing after it. All in points; k = size, turn in degrees."""
from beach import *
import beach

class Lit(crayon.Sheet):
    """the sheet; by night every colour is seen in the light that reaches its place: s.at(b, x, y) before a thing, s.at(None) after"""
    here=None
    def at(s,b,x=0,y=0,more=0): s.here=None if b is None or not b.lamp else float(b.I[min(b.H-1,max(0,int(y*b.k))),min(b.W-1,max(0,int(x*b.k)))])+more
    def ink(s,c,glow=False):
        if s.here is not None and not glow and not (not isinstance(c,str) and np.shape(c)[-1]==6):
            a=np.power(rgb(c),2.2); g=(a@np.float32([.3,.55,.15]))[...,None]; I=s.here
            c=np.power(np.clip((a*.35+g*.65)*np.float32([.075,.15,.40])+a*np.float32([2.1,1.18,.5])*I+np.float32([.005,.012,.042]),0,1),1/2.2)
        return super().ink(c,glow)
    def pull(s):
        s.night=True; im=super().pull(); s.night=False; return im      # the stones are inked full: a fine tooth, no confetti on the sand
NIGHTINKS=['#f9b84e','#c8553c','#5f8fd0','#2c4796','#a8736a','#14163a']

# ================= the thirty-four: signs of a planting plan, no two alike
def wavy(x,y,r,a0,a1,n,d,ph=0): a=np.radians(np.linspace(a0,a1,max(12,int(abs(a1-a0)/3)))); q=r*(1+d*np.sin(a*n+ph)); return np.stack([x+q*np.cos(a),y+q*np.sin(a)],1)
def ray(x,y,a,r0,r1,bend=0): a1=a+bend; m=(r0+r1)/2; return np.float32(curve([(x+r0*math.cos(a),y+r0*math.sin(a)),(x+m*math.cos(a+bend*.35),y+m*math.sin(a+bend*.35)),(x+r1*math.cos(a1),y+r1*math.sin(a1))],5))
def sign(x,y,r,kind,q):
    """-> [(lines, width, depth), ...] of one tree as a planner draws it"""
    T=6.28318; o=q.random()*T; sd=q.randrange(9999); L=[]; dot=[(oval(x,y,r*.05+.5,r*.05+.5),)[0]]
    if kind=='oak':
        A,B,_=limbs(x,y,x,y,r*.92,sd,5,deep=2); return [([lobed(x,y,r,sd,7,.2)],1.25,2.1),(A,1.2,2.),(B,.8,1.4)]
    if kind=='pine': return [([ray(x,y,o+T*i/20,r*(.16 if i%2 else .34),r*(1.02 if i%2 else .8)*q.uniform(.93,1.05)) for i in range(20)],.75,1.7),(dot,1.3,2)]
    if kind=='birch':
        A,B,_=limbs(x,y,x,y,r*.8,sd,6,deep=2); return [([lobed(x,y,r,sd,15,.10)],.8,1.7),(A+B,.65,1.3)]
    if kind=='willow': return [([ray(x,y,o+T*i/11,r*.12,r*q.uniform(.92,1.05),1.05) for i in range(11)],.85,1.8),(dot,1.4,2.2)]
    if kind=='chestnut':
        for i in range(6):
            a=o+T*i/6; e=(x+r*math.cos(a),y+r*math.sin(a)); w=r*.30; m=(x+r*.6*math.cos(a),y+r*.6*math.sin(a)); n=(-math.sin(a)*w,math.cos(a)*w)
            for s_ in (-1,1): L.append(np.float32(curve([(x+r*.12*math.cos(a),y+r*.12*math.sin(a)),(m[0]+n[0]*s_,m[1]+n[1]*s_),e],6)))
            L.append(ray(x,y,a,r*.2,r*.8))
        return [(L,.8,1.8)]
    if kind=='spruce':
        for f in (1,.58): a=np.arange(25)*T/24+o; rr=r*f*np.where(np.arange(25)%2,1,.72); rr[-1]=rr[0]; L.append(np.stack([x+rr*np.cos(a),y+rr*np.sin(a)],1))
        return [(L,.9,1.9),(dot,1.2,2)]
    if kind=='larch':
        for i in range(8):
            a=o+T*i/8; L.append(ray(x,y,a,r*.1,r))
            for u in (.45,.68,.88):
                for s_ in (-1,1): c=(x+r*u*math.cos(a),y+r*u*math.sin(a)); L.append(np.float32([c,(c[0]+r*.2*math.cos(a+s_*.9),c[1]+r*.2*math.sin(a+s_*.9))]))
        return [(L,.7,1.6)]
    if kind=='poplar': return [([wavy(x,y,r*f,0,360,7,.03,o+f) for f in (1,.68,.36)],.95,1.9)]
    if kind=='apple': return [([lobed(x,y,r,sd,8,.13)],1.1,2.),([oval(x+r*f*math.cos(o+i*2.4),y+r*f*math.sin(o+i*2.4),.5,.5) for i,f in enumerate((.1,.35,.45,.52,.6,.66,.7,.34))],1.0,2.1)]
    if kind=='linden':
        for i in range(-3,4): h=r*.86*math.sqrt(max(0,1-(i/3.7)**2)); d=i*r*.24; L.append(np.float32([(x+d,y+max(-h*.9,d*.8)),(x+d,y+h)]))
        return [([lobed(x,y,r,sd,9,.13)],1.1,2.),(L[1:],.7,1.4)]
    if kind=='alder':
        A,B,_=limbs(x,y,x,y,r,sd,7,deep=2); return [(A,1.1,2.),(B,.8,1.6)]
    if kind=='clump':
        c=[(x+r*.45*math.cos(o+i*T/3),y+r*.45*math.sin(o+i*T/3)) for i in range(3)]; return [([p[np.min([np.hypot(*(p-np.float32(d)).T) for j,d in enumerate(c) if j!=i],0)>r*.56] for i,p in enumerate(lobed(*cc,r*.58,sd+i,7,.14) for i,cc in enumerate(c))],.95,1.9),([oval(*cc,.6,.6) for cc in c],1.,1.9)]
    if kind=='rowan': return [([wavy(x,y,r,0,360,10,.05,o)],.9,1.8),([oval(x+r*.62*math.cos(o+i*T/9),y+r*.62*math.sin(o+i*T/9),.4,.4) for i in range(9)],.9,1.8),(dot,1.1,1.8)]
    if kind=='thorn': return [([ray(x,y,o+T*i/9,r*.9,r*1.18) for i in range(9)],.7,1.5),([oval(x,y,r*.88,r*.88)],.9,1.8),(dot,1,1.7)]
    if kind=='ash': return [([ray(x,y,o+T*i/7,r*.1,r,.25*(-1)**i) for i in range(7)],1.,1.9),([wavy(x,y,r*.55,0,360,7,.1,o)],.7,1.4)]
    if kind=='hedge':       # a clipped row, r = half its length
        c,s_=math.cos(o),math.sin(o); n=max(4,int(r/3.6)); u=np.linspace(-r,r,n*8); v=np.abs(np.sin(np.linspace(0,n*math.pi,n*8)))*2.2+2.6
        up=[(a,b) for a,b in zip(u,v)]; dn=[(a,-b) for a,b in zip(u,v)]; f=lambda P: np.float32([(x+a*c-b*s_,y+a*s_+b*c) for a,b in P])
        return [([f(up),f(dn)],.9,1.9),([oval(*f([(-r+(i+.5)*2*r/n,0)])[0],.5,.5) for i in range(n)],1.,1.8)]
    n=('dot','ring','cross','star','three','leaf','spiral').index(kind)   # the seven better left: seeds and shoots
    if n==0: L=[oval(x,y,1.2,1.2)]
    if n==1: L=[oval(x,y,r*.7,r*.6)]
    if n==2: L=[ray(x,y,o+T*i/2,0,r*.8) for i in range(2)]+[ray(x,y,o+T*i/2+T/4,0,r*.8) for i in range(2)]
    if n==3: L=[ray(x,y,o+T*i/5,r*.25,r) for i in range(5)]
    if n==4: L=[oval(x+r*.6*math.cos(o+i*T/3),y+r*.6*math.sin(o+i*T/3),.9,.9) for i in range(3)]
    if n==5: L=[np.float32(curve([(x,y+r),(x-r*.6,y),(x,y-r)],6)),np.float32(curve([(x,y+r),(x+r*.6,y),(x,y-r)],6)),np.float32([(x,y+r*1.3),(x,y-r*.3)])]
    if n==6: a=np.linspace(0,2.3*T/1.3,40); L=[np.stack([x+r*a/11*np.cos(a+o),y+r*a/11*np.sin(a+o)],1)]
    return [(L,1.0,1.9)]
def tree(b,x,y,r,kind,finish='worth',seed=1):
    """finish: worth (whole), maybe (half raked), way (a real twig stands in it), over (washed out), left (a shoot)"""
    q=random.Random(seed)
    for i,(L,w,d) in enumerate(sign(x,y,r,kind,q)):
        if finish=='maybe':                                   # she broke off: a good half of the round, inside only begun
            a0=seed*1.7%6.283; keep=lambda p,c: ((np.arctan2(p[:,1]-y,p[:,0]-x)-a0)%6.283)<c
            L=[p[m] for p in L for m in [keep(np.float32(p),4.0 if i==0 else 2.3)] if m.sum()>2]; L=[z for p in L for z in np.split(p,np.where(np.hypot(*np.diff(p,axis=0).T)>r*.5)[0]+1) if len(z)>2]
        if finish=='way': 
            if i: continue
            w,d=w*.9,d*.75
        if finish=='over': w,d=w*1.7,d*.46
        b.groove(L,w*(1.12+.004*r),d*1.45,berm=.2 if finish=='over' else .38)
    if finish=='way': twig(b,None,x,y,r*2.5+q.random()*7,seed)
def crown_small(b,x,y,r,kind,seed):
    '''the small tree of one of the five groups, as other views call it'''
    names=dict(worth='oak pine birch willow chestnut larch linden',way='alder birch apple ash rowan',over='poplar oak thorn apple rowan',maybe='clump spruce poplar oak willow linden',left='dot ring cross star three leaf spiral')[kind].split(); tree(b,x,y,r,names[seed%len(names)],kind,seed)
def twig_shape(h,seed):
    """a slim birch shoot, foot at 0, u up: [(points (across, up), width, last width), ...]"""
    q=random.Random(seed); lean=q.uniform(-.05,.05); S=[([(0,0),(h*lean,h*.5),(h*lean*2.4,h)],h*.05+.5,.4)]
    for i in range(5):
        u=.26+.13*i+q.uniform(-.03,.03); sd=(-1)**i; l=h*(.42-.055*i)*q.uniform(.8,1.15); c=h*lean*2*u; e=(c+sd*l*.72,h*u+l*.70); S.append(([(c,h*u),(c+sd*l*.42,h*u+l*.32),e],.85,.35))
        if i<3: S.append(([(c+sd*l*.42,h*u+l*.32),(c+sd*l*.36,h*u+l*.80)],.6,.3))
    return S
def twig(b,s,x,y,h,seed):
    """stands upright in the sand, a small mound at its foot; seen a little from the south as everything that stands"""
    S=twig_shape(h,seed)
    if s is None:
        b.press(oval(x,y,2.2,1.7),1.,2.1,3.4); d,k=b.way(x,y); k=min(k,2.4); n=(-d[1],d[0])
        b.shade([ribbon([(x+d[0]*u*k+n[0]*a,y+d[1]*u*k+n[1]*a) for a,u in curve(p,4)],max(1.1,w0*1.1),.6) for p,w0,w1 in S],.3,.9 if not b.lamp else .75); b.twigs=getattr(b,'twigs',[])+[(x,y,h,seed)]; return
    f=lambda p:[(x+a+.10*u,y-u*.80) for a,u in p]
    for i,(p,w0,w1) in enumerate(S): s.line(f(p),w0+(.6 if i==0 else .25),'#5a2a38' if i==0 else '#7a3340',end=w1+.1)
    s.line(f([(.35,h*.02),(.3,h*.55)]),.75,'#f7e6d6',end=.4)
def prints(b,path,step=17,k=.62,wide=5.2,seed=3):
    """her boots, one after the other along a way: sole, heel, treads"""
    p=np.float32(curve(path,12)); d=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; q=random.Random(seed)
    for i in range(int(d[-1]/step)+1):
        u=i*step; x,y=np.interp(u,d,p[:,0]),np.interp(u,d,p[:,1]); x2,y2=np.interp(u+3,d,p[:,0]),np.interp(u+3,d,p[:,1]); x1,y1=np.interp(u-3,d,p[:,0]),np.interp(u-3,d,p[:,1]); a=math.degrees(math.atan2(y2-y1,x2-x1))+(-1)**i*8+q.uniform(-3,3); o=(-1)**i*wide*.5; x-=math.sin(math.radians(a))*o; y+=math.cos(math.radians(a))*o
        out,heel,tr=sole((-1)**i); T=lambda pts: turned(np.float32(pts)*k,x,y,a)
        b.press([T(out),T(heel)],1.9,.9,2.2); b.groove([T(t) for t in tr],.55*k/.6,-1.3,berm=0)
def sole(side=1):
    """a rubber boot's sole, 28 long, toe to the right: outline, heel, treads"""
    out=curve([(-4,-3.6),(2,-3.9),(8,-5.0),(13,-4.4),(15.6,-.6),(14,3.6),(8,4.9),(2,3.9),(-4,3.6)],5,closed=True); heel=curve([(-6,-3.7),(-10,-3.9),(-13,-2.6),(-13.8,0),(-13,2.6),(-10,3.9),(-6,3.7)],4,closed=True)
    tr=[[(x,-3.2+abs(x-8)*.08),(x+1.6,0),(x,3.2-abs(x-8)*.08)] for x in (-2,1,4,7,10)]+[[(-8,-2.8),(-8,2.8)],[(-10.6,-2.6),(-10.6,2.6)]]
    f=lambda P: np.float32([(a,c*side) for a,c in P]); return f(out),f(heel),[f(t) for t in tr]
def tracks(b,p,step=11,seed=2,k=1.):
    """a gull walked here: three toes and the web between them"""
    p=np.float32(curve(p,12)); d=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; L=[]; W=[]
    for i in range(int(d[-1]/step)):
        u=i*step; x,y=np.interp(u,d,p[:,0]),np.interp(u,d,p[:,1]); x2,y2=np.interp(u+2,d,p[:,0]),np.interp(u+2,d,p[:,1]); a=math.atan2(y2-y,x2-x+1e-6); o=(-1)**i*2.4*k; x-=math.sin(a)*o; y+=math.cos(a)*o; a-=(-1)**i*.15
        e=[(x+(5.4 if sd==0 else 4.6)*k*math.cos(a+sd),y+(5.4 if sd==0 else 4.6)*k*math.sin(a+sd)) for sd in (-.6,0,.6)]; L+=[[(x,y),q] for q in e]; W.append(curve([e[0],((e[0][0]+e[1][0])/2*.9+x*.1,(e[0][1]+e[1][1])/2*.9+y*.1),e[1],((e[2][0]+e[1][0])/2*.9+x*.1,(e[2][1]+e[1][1])/2*.9+y*.1),e[2]],3))
    b.groove(L,.6*k,1.5); b.groove(W,.45*k,.7,berm=.1)

# ================= Nora, kneeling: from above and a little from behind; cm, a forward, s to her right, z up
LEAN=.12                                      # what is high lies a little further up in the picture
def nora(b,at,way,k=1.,move=0):
    """thrown and modelled into the ground's heights; her fine lines come from nora_lines(). move: 0..2, the hand with the twig a little further"""
    n=math.hypot(*way); f=(way[0]/n,way[1]/n); r=(-f[1],f[0]); mv=(0,-3.2,3.0)[move]
    P=lambda a,s_,z=0: (at[0]+(f[0]*a+r[0]*s_)*k,at[1]+(f[1]*a+r[1]*s_-LEAN*z)*k)
    def cap(L,mat,**o): return b.capsules([(*P(*a[:3]),a[2]*k,a[3]*k,*P(*c[:3]),c[2]*k,c[3]*k) for a,c in L],mat,thrown=True,**o)
    foot=[turned(np.float32(sole(sd)[0])*k*.98,*P(-49,sd*13.5),math.degrees(math.atan2(-f[1],-f[0]))+sd*9) for sd in (-1,1)]; knee=[oval(*P(3,sd*20),10*k,11*k) for sd in (-1,1)]
    b.press(foot+knee+[oval(*P(-24,sd*15),7*k,16*k) for sd in (-1,1)],2.6,2.8,5.)
    cap([((4,-20,8,8.6),(-30,-15,9,6.8)),((4,20,8,8.6),(-30,15,9,6.8)),((3,-20,11,8.8),(-16,-9,40,12)),((3,20,11,8.8),(-16,9,40,12))],'jeans',smooth=1.2,crease=.7)
    cap([((-24,-15.6,9,7.4),(-38,-13.6,8,6.2)),((-24,15.6,9,7.4),(-38,13.6,8,6.2)),((-37,-13.6,7,5.6),(-57,-14.8,6,4.8)),((-37,13.6,7,5.6),(-57,14.8,6,4.8))],'boot',smooth=.8)
    X=lambda a,s_,z: (a+mv*.7,s_+mv,z)
    cap([((-15,-8,44,14.5),(-15,8,44,14.5)),((-24,-9,38,9.5),(-24,9,38,9.5)),((-12,0,50,15),(24,0,70,15.5)),((28,-13,70,10),(28,13,70,10)),
         ((28,-16,70,9.4),(52,-30,48,7.6)),((52,-30,48,7.6),(73,-19,13,5.6)),
         ((28,16,70,9.4),(54,28,52,7.6)),((54,28,52,7.6),(*X(74,15,19),5.6))],'coat',smooth=1.9,crease=.75,seed=3)
    cap([((23,-10,82,6.2),(12,-5,83,6.4)),((12,-5,83,6.4),(8,0,83,6.4)),((8,0,83,6.4),(12,5,83,6.4)),((12,5,83,6.4),(23,10,82,6.2))],'coat',smooth=1.6,crease=.6)     # the hood on her back
    cap([((37,0,90,8.8),(29,1,88,6.8)),((29,2,88,4.4),(16,6,90,3.9)),((16,6,90,3.9),(4,9,84,3.0)),((4,9,84,3.0),(-5,10,78,1.7))],'hair')
    cap([((38,0,92,11.4),(44,0,90,10.4))],'hat'); cap([((36,0,105,4.2),(36.4,.4,105,4.2))],'hat')
    S=lambda pts,w=.7,d=-.35,on=None: b.seam(curve([P(*q) for q in pts],8),w*max(1,k*.8),d,on)
    C=['coat']; z=60
    S([(-31,0,38),(-14,.6,56),(6,0,70)],.7,-.30,C); S([(-20,-24,30),(-17,-10,56),(-17,10,56),(-20,24,30)],.6,-.18,C)
    S([(-31.6,-15,30),(-33,0,34),(-31.6,15,30)],1.0,-.42,C)                              # the hem
    S([(26,-9,80),(19,-14,78),(13,-22,66)],.7,-.36,C); S([(26,9,80),(19,14,78),(13,22,66)],.7,-.36,C)
    S([(69,-25.5,16),(71.5,-14.5,16)],1.1,-.42,C); S([X(70,21,21),X(72,9.6,21)],1.1,-.42,C)
    for q in ([(-27,-19,34),(-18,-14,46),(-14,-6,56)],[(-28,17,34),(-19,12,46),(-12,8,56)],[(2,-15,62),(-6,-8,62),(-12,-7,58)],[(46,-34,48),(51,-28,54),(53,-22,50)],[(49,32,54),(53,26,58),(54,20,54)],[(60,-30,34),(63,-22,34)],[(62,26,38),(65,17,38)],[(8,15,66),(1,11,64),(-5,5,64)],[(15,-3,88),(12,0,89),(15,4,88)]): S(q,1.0,-.18,C)
    for i in range(-5,6): S([(30,i*2.2,97),(37,i*2.7,101),(45,i*2.5,99),(51,i*1.8,92)],.45,-.20,['hat'])
    S([(49.5,-9.0,88),(52,0,90),(49.5,9.0,88)],.8,-.4,['hat'])
    for i in range(8): u=i*3.4; S([(27-u,-1.4+i*1.1,90),(24.6-u,2+i*1.1,92),(27-u,5.4+i*1.0,90)],.5,-.30,['hair'])
    b.her=(P,k,f,foot,X); return P
def her_twig(b,angle,k):
    '''the twig goes through her right hand: tip and tail'''
    P,_,_,_,X=b.her; g=np.float32(P(*X(83,9,14))); d=np.float32([math.cos(math.radians(angle)),math.sin(math.radians(angle))]); return g-d*17*k,g+d*88*k
def nora_lines(b,s,tip,tail):
    """soles, hands and the twig she draws with: tip and tail in points"""
    P,k,f,foot,X=b.her
    s.at(b,*P(-50,0))
    for sd,o in zip((-1,1),foot):
        a=math.degrees(math.atan2(-f[1],-f[0]))+sd*9; T=lambda pts: turned(np.float32(pts)*k*.98,*P(-49,sd*13.5),a); out,heel,tr=sole(sd)
        s.area(T(out),'#d98a4e',edge=.7,edge_colour='#4a2c3a',rough=.05); s.area(T(heel),'#c47340',edge=.7,edge_colour='#4a2c3a',rough=.05)
        for t in tr: s.line(T(t),1.25*k,'#7a3f35',smooth=False)
        s.line(T([(-3,-2.9*1),(3,-3.2),(9,-4)]),.8*k,'#f3b67c')
    tip,tail=np.float32(tip),np.float32(tail); d=tail-tip; L=float(np.hypot(*d)); d/=L; n=np.float32([-d[1],d[0]]); at=lambda u,a=0: tip+d*u*L+n*a
    h=X(83,9,14); hx,hy=P(*h); g=tip+d*float((np.float32([hx,hy])-tip)@d); gu=float((g-tip)@d)/L
    s.at(b,*g)
    # the birch shoot: pale bark, dark bands, red-brown twigs at its far end
    q=random.Random(5)
    for u,sd,l,o in ((.36,1,.34,.55),(.47,-1,.36,.50),(.58,1,.36,.42),(.68,-1,.30,.46),(.78,1,.24,.40),(.86,-1,.17,.45)):
        l*=L; m=at(u+l/L*.45,sd*l*o*.62); e=at(u+l/L*.92,sd*l*o); s.line([at(u),m,e],1.15*k,'#7a3340',end=.4)
        for v,c in ((.45,-.55),(.7,.6)): z=at(u+l/L*.92*v,sd*l*o*(.62+.38*v)*min(1,v*1.7)); s.line([z,z+d*l*.30+n*sd*l*.22*c],.7*k,'#7a3340',end=.3)
    s.line([at(0),at(.35,.6*k),at(.7),at(1.0,-.8*k)],3.1*k,'#fbf4e8',end=.8); s.line([at(.02,1.15*k),at(.35,1.7*k),at(.66,1.*k)],.7*k,'#9a8494',end=.4)
    for i in range(9): u=.06+.075*i; s.line([at(u,-1.3*k),at(u+.004,.6*k)],.8*k,'#33233a')
    s.line([at(0),at(.05)],2.0*k,'#6a4038')
    # right hand, closed: the back of it, four fingers over the twig, the thumb along it
    w=np.float32(P(*X(75,14,18))); b0=g-w; b0/=np.hypot(*b0)+1e-6; ink='#7a3f3c'
    s.area(ribbon([w,w+(g-w)*.55,g-b0*1.0*k],7.2*k,8.6*k,8.8*k),'#e9ab84',edge=.6,edge_colour=ink,rough=.04)
    for i in range(4): c=g+d*(i-1.5)*2.35*k; s.line([c-b0*2.6*k,c+b0*1.6*k,c+b0*2.9*k],2.5*k,'#f3bd97',end=2.1*k); s.line([c-b0*2.2*k+d*1.2*k,c+b0*2.8*k+d*1.2*k],.5*k,ink)
    s.line([g-d*4.4*k-b0*3.2*k,g-d*7.0*k-b0*.4*k],2.6*k,'#f6c6a2',end=1.9*k); s.line([w-d*1.5*k,g-b0*3*k-d*1.*k],1.1*k,'#fbd5b4')
    # left hand, flat on the sand, bearing her weight
    w=np.float32(P(75,-18.5,11)); m=np.float32(P(82,-16,4)); s.at(b,*m); v=m-w; v/=np.hypot(*v); nn=np.float32([-v[1],v[0]])
    for a,l in ((-.34,5.4),(-.11,6.6),(.12,6.7),(.34,5.6)):
        c,s_=math.cos(a),math.sin(a); e=np.float32([v[0]*c-v[1]*s_,v[0]*s_+v[1]*c]); s.line([m-v*k+nn*a*6*k,m+nn*a*7*k+e*l*k],3.3*k,ink,end=2.8*k); s.line([m-v*k+nn*a*6*k,m+nn*a*7*k+e*(l-.3)*k],2.6*k,'#f3bd97',end=2.2*k)
    s.line([m-v*2*k+nn*3*k,m+v*2.2*k+nn*7.0*k],2.7*k,'#eeb48d',end=2.*k); s.area(ribbon([w-v*1*k,m-v*1.*k,m+v*1.6*k],6.4*k,7.4*k,8.4*k),'#edb18b',rough=.04)
    s.at(None)

# ================= birds, from above
def gull_shape(span,flap=0.):
    """black-headed gull in its winter dress, flying to the right -> (wing, wing, tail, body, head) outlines round (0, 0)"""
    f=flap; w=[(.13,.035),(.165,.10),(.185,.19),(.165,.27),(.10+.02*f,.37-.02*abs(f)),(.01+.05*f,.47-.05*abs(f)),(-.045+.05*f,.50-.05*abs(f)),(-.03+.03*f,.42-.03*abs(f)),(-.03,.33),(-.02,.24),(-.045,.15),(-.075,.07),(-.07,.03)]
    c=lambda P,m=5: np.float32(curve(P,m,closed=True))*span; up=c(w); dn=c([(a-.012*f,-b_*(1-.10*f)) for a,b_ in w])
    body=c([(.235,0),(.20,.034),(.10,.052),(-.04,.045),(-.13,.028),(-.17,0),(-.13,-.028),(-.04,-.045),(.10,-.052),(.20,-.034)]); tail=c([(-.13,.024),(-.235,.062),(-.245,0),(-.235,-.062),(-.13,-.024)],3)
    return up,dn,tail,body,c([(.29,0),(.265,.030),(.215,.034),(.19,0),(.215,-.034),(.265,-.030)])
def gull(b,s,x,y,span=84,turn=-150,flap=0.,high=70):
    G=gull_shape(span,flap); T=lambda p,X=x,Y=y: turned(p,X,Y,turn)
    if s is None:
        if not b.lamp: d=(-b.sun[0],-b.sun[1]); b.shade([T(p*.97,x+d[0]*high,y+d[1]*high+high*.28) for p in G],1.1,.85)
        return
    up,dn,tail,body,head=G; at=lambda a,c: tuple(turned([(a*span,c*span)],x,y,turn)[0]); f=flap
    s.at(b,x,y,.10); s.area(T(tail),'#fdf9ee',edge=.5,edge_colour='#8d97b4',rough=.03)
    for w,sd in ((up,1),(dn,-1)):
        q=(1 if sd>0 else 1-.10*f); s.area(T(w),'#c3cedd',edge=.6,edge_colour='#6f7ca2',along=turn+90,rough=.08)
        m=lambda a,c: at(a,sd*c*q)
        s.area([m(.165,.27),m(.10+.02*f,.37-.02*abs(f)),m(.0+.05*f,.475-.05*abs(f)),m(.015+.04*f,.40-.03*abs(f)),m(.085,.30)],'#fffdf4',rough=.03)       # the white wedge
        s.area([m(.02+.05*f,.455-.05*abs(f)),m(-.045+.05*f,.50-.05*abs(f)),m(-.03+.03*f,.42-.03*abs(f)),m(-.03,.345),m(-.012,.36),m(.0+.04*f,.43-.04*abs(f))],'#262a46',rough=.03)
        for i in range(8): u=i/7; s.line([m(.055-.02*u,.10+.27*u),m(-.045+.02*u,.085+.27*u)],.5,'#7f8db0')
        s.line([m(.13,.05),m(.172,.17),m(.15,.275)],1.5,'#eef1f2'); s.line([m(.03,.07),m(.055,.2),m(.02,.33)],.6,'#8e9bbb')
    s.area(T(body),'#e9edf0',rough=.03); s.area(T(np.float32(curve([(.13,0),(.08,.040),(-.05,.034),(-.10,0),(-.05,-.034),(.08,-.040)],5,closed=True))*span),'#c3cedd',rough=.05)
    s.area(T(head),'#fffdf6',edge=.5,edge_colour='#8d97b4',rough=.02); s.line([at(.285,0),at(.335,0)],span*.022,'#c8402f',end=span*.010); 
    for sd in (-1,1): s.area(oval(*at(.232,sd*.026),span*.008+.2,span*.008+.2,10),'#33304e',rough=0)
    s.at(None)
def sanderling(b,s,x,y,l=22,turn=0,stride=0):
    """runs along the foam; from above and a little behind"""
    T=lambda p: turned(np.float32(p)*l,x,y,turn); body=curve([(.30,0),(.22,.13),(.02,.20),(-.24,.13),(-.50,.02),(-.50,-.02),(-.24,-.13),(.02,-.20),(.22,-.13)],5,closed=True); head=oval(.35,0,.115,.10)
    if s is None:
        d,k=b.way(x,y); k=min(k,2.6); o=np.float32([d[0]*l*.30*k,d[1]*l*.30*k+l*.30]); b.shade([T(body)*.96+np.float32([x,y])*.04+o,T(head)+o,ribbon([T([(.42,0)])[0]+o,T([(.68,0)])[0]+o],1.2,.7)]+[ribbon([(x+sd,y+l*.30),T([(0,sd*.08)])[0]+o],.9,.8) for sd in (-1,1)],.3,.9); return
    s.at(b,x,y,.02)
    for i,sd in enumerate((-1,1)): e=(x+sd*l*.05+((-1)**(i+stride))*l*.13*math.cos(math.radians(turn)),y+l*.33+((-1)**(i+stride))*l*.05); s.line([T([(-.02,sd*.07)])[0],e],.8,'#1d1c30'); s.line([e,(e[0]+l*.08*math.cos(math.radians(turn)),e[1]+.4)],.8,'#1d1c30')
    s.area(T(body)+[0,l*.07],'#fffdf6',edge=.4,edge_colour='#8d97b4',rough=.02); s.area(T(body),'#cfd3dc',rough=.06) if False else s.area(T(body*np.float32([.98,.86])),'#aeb6c8',rough=.08)
    for sd in (-1,1): s.line(T([(.17,sd*.12),(.02,sd*.17),(-.22,sd*.11),(-.50,sd*.015)]),l*.055,'#4a4a66',end=.5); s.line(T([(.10,sd*.05),(-.15,sd*.07),(-.34,sd*.03)]),.6,'#7f84a0',end=.3)
    s.line(T([(.05,0),(-.25,0)]),.6,'#9aa0b6'); s.area(T(head),'#f6f4ee',edge=.4,edge_colour='#8d97b4',rough=.02); s.line(T([(.26,0),(.38,0)]),l*.09,'#d2d6de'); s.line(T([(.45,0),(.66,0)]),l*.055,'#1d1c30',end=.6)
    for sd in (-1,1): s.area(oval(*T([(.39,sd*.065)])[0],.55,.55,8),'#1d1c30',rough=0)
    s.at(None)

def goose(x,y,span,turn,flap,seed=0):
    """a brent goose from below: long neck, narrow pointed wings, short tail. turn 0 flies to the right"""
    w=lambda a,b_: (a-.10*flap*max(0,b_-.12),b_)
    h=[(.385,0),(.375,.013),(.345,.025),(.315,.026),(.285,.019),(.22,.021),(.165,.040),(.108,.066),(.122,.14),(.128,.215),(.095,.31),(.045,.41),(.012,.475),(-.004,.480),(-.012,.41),(-.020,.33),(-.036,.25),(-.060,.16),(-.072,.09),(-.11,.064),(-.150,.043),(-.200,.046),(-.206,.0)]
    h=[w(*q) for q in h]; h2=[(a+.05*flap*(b_>.12)*b_*4,-b_*(1-.22*abs(flap))) for a,b_ in h]
    p=np.float32(h+h2[::-1])*span; a=math.radians(turn); return p@np.float32([[math.cos(a),math.sin(a)],[-math.sin(a),math.cos(a)]])+[x,y]

# ================= tools
def rake(b,head,to,half=12,k=5,size=1.):
    d=np.float32(to)-np.float32(head); l=np.hypot(*d); d/=l; n=np.float32([-d[1],d[0]]); h=np.float32(head)
    if b.lamp:
        lies(b,[h-n*half,h+n*half,h+n*half+d*3,h-n*half+d*3],4*size)
        for u in np.linspace(0,l,9)[:-1]: w=h+d*u; lies(b,ribbon([w,w+d*l/8],5*size),3.4*size)
    b.capsules([(*(h-n*half),4,2.3*size,*(h+n*half),4,2.3*size)],'iron')
    for i in range(k): p=h+n*half*(i/(k-1)*2-1); b.capsules([(*p,4,1.1*size,*(p-d*5.5*size),1.5,.8*size)],'iron')
    b.capsules([(*h,3,1.7*size,*(h+d*12*size),3,2.0*size)],'iron'); b.capsules([(*(h+d*11*size),3,2.8*size,*(h+d*l),3,2.9*size)],'wood')
    for u in (.18,.33,.52,.71): b.seam([h+d*l*u+n*.8,h+d*l*(u+.09)-n*.3],.5,-.18,['wood'])
def lantern(b,x,y,k=1.):
    """a square brass lantern with four panes, standing; x, y = the middle of its foot"""
    b.press([(x-12*k,y-6*k),(x+12*k,y-6*k),(x+12*k,y+5*k),(x-12*k,y+5*k)],1.2,1.6,3.)
    if not b.lamp:
        d,l=b.way(x,y); n=np.float32([-d[1],d[0]]); d=np.float32(d); f=lambda a,u: np.float32([x,y])+n*a*k+d*u*k*l*.62
        b.shade([np.float32([f(-11,0),f(11,0),f(10,8),f(-10,8)]),np.float32([f(-10,6),f(-8,6),f(-8,34),f(-10,34)]),np.float32([f(10,6),f(8,6),f(8,34),f(10,34)]),np.float32([f(-1,6),f(1,6),f(1,34),f(-1,34)]),np.float32([f(-12,33),f(12,33),f(5,44),f(4,49),f(-4,49),f(-5,44)]),ribbon([f(-4,48),f(-7,56),f(0,62),f(7,56),f(4,48)],1.6*k)],.7,.85)
def lantern_top(s,x,y,lit=False,turn=0,k=1.,b=None):
    """two of its sides are seen: frame, glass, the flame on its wick, roof, chimney, ring"""
    A=lambda *p: np.float32([(x+a*k,y+c*k) for a,c in p]); D=('#6b3f2c','#a56a2e','#d99a3f','#f7cf73') if not lit else ('#2a1828','#5e3026','#a8602c','#ffd98a')
    if lit: s.area(oval(x,y-20*k,30*k,34*k),'#fff4c8',soft=11*k,rough=.02,glow=True,strength=.85)
    L,M,R=(-13,-3),(3,3),(13,-4); up=31; g=dict(glow=True) if lit else {}
    s.area(A((L[0]-1.5,L[1]-1),(M[0],M[1]+3.5),(R[0]+1.5,R[1]-1),(R[0]+1.5,R[1]-5),(M[0],M[1]-1.5),(L[0]-1.5,L[1]-5)),D[1],edge=.6,edge_colour=D[0],rough=.04,**g); s.line(A((L[0]-1,L[1]-4.6),(M[0],M[1]-1.2),(R[0]+1,R[1]-4.6)),1.1*k,D[3],smooth=False,**g)
    pane=lambda p,q: A((p[0],p[1]-5),(q[0],q[1]-5+3*(q is M)),(q[0],q[1]-up),(p[0],p[1]-up))
    if lit: s.area(pane(L,M),'#ffc848',rough=.02,glow=True); s.area(pane(M,R),'#f09a2e',rough=.02,glow=True); s.area(oval(x-3.5*k,y-17*k,5.5*k,9.5*k),'#fffbe0',soft=2.4*k,rough=0,glow=True)
    else:
        s.area(pane(L,M),'#cfe0e2',rough=.05); s.area(pane(M,R),'#9fb6c6',rough=.05); s.area(A((-11,-29),(-7,-28),(-10.4,-12)),'#ffffff',rough=.02); s.area(A((6,-26),(9,-27.5),(6.4,-14)),'#dfeaea',rough=.02)
    s.line(A((-2,-4),(-2,-11)),4.2*k,'#f6ead0' if not lit else '#ffe9b8',**g); s.line(A((-2,-11),(-2,-13)),.8*k,'#3a2026',**g)
    if lit: s.area(np.float32(curve(A((-2,-10.6),(-6.2,-15),(-4,-21),(-1.4,-29),(1,-21),(2.4,-15)),6,closed=True)),'#ff9a1e',rough=0,glow=True); s.area(np.float32(curve(A((-2,-11),(-3.8,-14.4),(-1.8,-21),(.2,-14.4)),6,closed=True)),'#fffbe6',rough=0,glow=True)
    else: s.area(np.float32(curve(A((-2,-12),(-4,-15.4),(-1.6,-23),(.4,-15.4)),6,closed=True)),'#f9a82c',rough=0); s.area(oval(x-1.9*k,y-15*k,1.0*k,2.0*k),'#fff3b8',rough=0)
    for p,w in ((L,1.9),(M,2.3),(R,1.9)): s.line(A((p[0],p[1]-2),(p[0],p[1]-up)),w*k,D[1],**g); s.line(A((p[0]-.5,p[1]-3),(p[0]-.5,p[1]-up)),.7*k,D[3],**g)
    s.line(A((-5,-17.4),(3,-15.2)),.0001,D[1])
    s.area(A((L[0]-3.5,L[1]-up+1),(M[0],M[1]-up+3.5),(1,-46),(-4,-45.5)),D[2],edge=.6,edge_colour=D[0],rough=.05,**g); s.area(A((M[0],M[1]-up+3.5),(R[0]+3.5,R[1]-up+1),(4.5,-46.2),(1,-46)),D[1],edge=.6,edge_colour=D[0],rough=.05,**g)
    s.line(A((L[0]-3,L[1]-up+1.4),(M[0],M[1]-up+3.6),(R[0]+3,R[1]-up+1.4)),1.*k,D[3],smooth=False,**g)
    s.area(A((-4.4,-45),(4.6,-45.6),(4.2,-51),(-4,-50.6)),D[1],edge=.6,edge_colour=D[0],rough=.05,**g); s.line(A((-3,-46),(-2.8,-50.4)),1.3*k,D[3],**g); s.line(A((-5.4,-51.2),(5.6,-51.6)),1.8*k,D[2],**g)
    s.line(oval(x,y-59*k,8*k,7.4*k),2.*k,D[0],closed=True,**g); s.line(np.float32(oval(x,y-59*k,8*k,7.4*k))[24:42],1.*k,D[3],**g)

# ================= the finds: why this one is worth it, laid in a row
def put_(s,p,c,w=.7,line='#4a2f3a',**k): s.area(p,c,edge=w,edge_colour=line,rough=k.pop('rough',.05),**k)
def lavender(b,s,x,y,turn=0,k=1.,seed=4):
    """water: sea lavender from the salt marsh (photograph 17), leaves at the foot; 56 high, x, y its middle"""
    q=random.Random(seed); D=[]; F=[]
    def go(p,a,l,g):
        e=(p[0]+l*math.cos(a),p[1]+l*math.sin(a)); m=((p[0]+e[0])/2+q.uniform(-.8,.8),(p[1]+e[1])/2); D.append(([p,m,e],(1.9,1.3,.9)[min(g,2)]))
        if g==2:
            for i in range(6): u=.15+i*.17; o=(-1)**i; F.append((p[0]+(e[0]-p[0])*u-math.sin(a)*o*1.2,p[1]+(e[1]-p[1])*u+math.cos(a)*o*1.2,a+o*.45))
        else:
            for sd in ((-.95,-.3,.35,.95) if g==0 else (-.65,.05,.7)): go(e if abs(sd)<.5 or g else (p[0]+(e[0]-p[0])*.72,p[1]+(e[1]-p[1])*.72),a+sd*q.uniform(.85,1.05),l*q.uniform(.52,.66)*(1 if g==0 else .95),g+1)
    go((0,24),-1.5708,24,0); f=lambda P: turned(P,x,y,turn,k)
    lv=[curve([(0,24),(sd*l*.45-2,22-h),(sd*l,20-h*1.5),(sd*l*.55+1,25-h*.4)],6,closed=True) for sd,l,h in ((-1,17,4),(1,16,6),(-1,9,9))]
    if s is None: 
        for p,w in D: lies(b,ribbon([f([u])[0] for u in p],w*k),1.8*k)
        for p in lv: lies(b,f(p),1.2*k)
        return
    for p,c in zip(lv,('#4f7a4a','#6b9455','#3f6a48')): put_(s,f(p),c,.6,'#24403a')
    for sd,l,h in ((-1,17,4),(1,16,6)): s.line(f([(0,24),(sd*l*.9,20.6-h*1.3)]),.6*k,'#cfe0a0')
    for p,w in D: s.line(f(p),w*k,'#3d6245',end=w*.7*k)
    for a,c,t in F: P=f([(a,c)])[0]; s.area(oval(*P,2.3*k,1.25*k,14,math.degrees(t)+turn),q.choice(('#6d3b9c','#8a4bb4','#a869c9','#c99ae0')),rough=.0)
def key(b,s,x,y,turn=0,k=1.):
    """home: the key of a front door, a small wooden house on its ring"""
    f=lambda P: turned(P,x,y,turn,k); bow=np.float32(oval(-1,-15,8,7.4)); hole=oval(-1,-16,4.4,3.9); shaft=ribbon([(-1,-8),(-1,24)],3.8); bits=[box(0,13,7.5,3.4),box(0,18.6,6,3.2)]
    house=np.float32([(7,0),(7,-13),(16,-22),(25,-13),(25,0)]); H=lambda P: f(np.float32(P)+[-2,6])
    if s is None: 
        for p in [f(bow),f(shaft),H(house)]+[f(p) for p in bits]: lies(b,p,1.7*k)
        return
    s.line(f([(-3,-20),(4,-26),(12,-20),(13,-13)]),1.3*k,'#4a5070'); 
    put_(s,H(house),'#c9512f',.8); s.area(H([(7,-13),(16,-22),(25,-13),(22.6,-12.6),(16,-18.8),(9.4,-12.6)]),'#8f2f2c',rough=.04)
    s.area(H(box(10,-9.4,4.2,4.6)),'#ffe7a8',rough=.02); s.line(H([(12.1,-9.4),(12.1,-4.8)]),.5*k,'#8f2f2c'); s.area(H(box(17.4,-9.4,4.6,9.0)),'#fff3d6',rough=.02); s.area(H(oval(16,-15.6,1.5,1.5,14)),'#fff3d6',rough=0)
    for p in bits: put_(s,f(p),'#b98a3a',.5)
    put_(s,f(shaft),'#d9ab4e',.6); m=crayon.several(f(bow)); put_(s,m,'#d9ab4e',.8); s.area(f(hole),'#dcc4a4',edge=.6,edge_colour='#4a2f3a',rough=.05); s.line(f([(-2.2,-7),(-2.2,22)]),.9*k,'#fbe3a0'); s.line(f(np.float32(oval(-1,-15,6.4,5.8))[24:40]),.9*k,'#fbe3a0'); s.line(f([(-3,-9),(1,-9)]),1.4*k,'#a87a30')
    s.line(f([(-3,-20),(-2.4,-13.5)]),1.3*k,'#4a5070')
def rule(b,s,x,y,turn=0,k=1.):
    """money: her folding rule (photograph 4), opened where it reads fifty-two"""
    A,B,C,E=(-22,18),(18,-3),(-19,-9),(17,-25); legs=[(E,C),(C,B),(A,B)]
    if s is None:
        for p,q in legs: lies(b,turned(ribbon([p,q],8.6),x,y,turn,k),2.2*k)
        return
    f=lambda P: turned(P,x,y,turn,k); F=('Josefin Sans',700)
    for i,(p,q) in enumerate(legs):
        p,q=np.float32(p),np.float32(q); d=(q-p)/np.hypot(*(q-p)); n=np.float32([-d[1],d[0]]); L=float(np.hypot(*(q-p))); w=4.5 if i<2 else 5.6
        o=[p-d*2.6-n*w*.6,p-d*1-n*w,q+d*1-n*w,q+d*2.6-n*w*.6,q+d*2.6+n*w*.6,q+d*1+n*w,p-d*1+n*w,p-d*2.6+n*w*.6]
        put_(s,f(o),('#e9b23c','#f3c552','#fbd566')[i],.7); m=int(L/2.1)
        for j in range(1,m): c=p+d*(j*L/m); up=n*w*(-1); s.line(f([c+up*.96,c+up*(.42 if j%5==0 else .66)]),.45*k,'#4a2433')
        if i==2:
            a=math.degrees(math.atan2(d[1],d[0]))+turn
            for u,z,c,sz in ((.13,'50','#4a2433',7.0),(.36,'51','#4a2433',7.0),(.62,'52','#c9301f',9.6),(.86,'53','#4a2433',7.0)): c0=f([p+d*u*L+n*w*.72])[0]; s.words(z,F,sz*k,*c0,c,'middle',turn=a)
    for p in (B,C): put_(s,f(oval(*p,2.1,2.1,18)),'#a9b4c4',.5); s.area(f(oval(p[0]-.5,p[1]-.5,.8,.8,10)),'#ffffff',rough=0)
def ticket(b,s,x,y,turn=0,k=1.):
    """a city with a train: a card ticket from Bremen, its line with the stops, one corner clipped"""
    f=lambda P: turned(P,x,y,turn,k); o=[(-26,-15.5),(26,-15.5),(26,10),(20.5,15.5),(-26,15.5)]
    if s is None: lies(b,f(o),1.2*k); return
    put_(s,f(o),'#fbeecb',.7,rough=.03); s.area(f([(-26,-15.5),(26,-15.5),(26,-5.4),(-26,-5.4)]),'#c9402f',rough=.04)
    F=('Josefin Sans',700); p=f([(0,-7.6)])[0]; s.words('BREMEN',F,9.4*k,*p,'#fff6e0','middle',turn=turn); s.calm(f(o))
    s.line(f([(-20,2.4),(-6,2.4),(3,-1.2),(13,-1.2),(19,2.4)]),1.7*k,'#2f6296',smooth=False)
    for a,c in ((-20,2.4),(-11,2.4),(-2,.8),(8,-1.2)): s.area(f(oval(a,c,1.6,1.6,14)),'#fff6e0',edge=.7,edge_colour='#2a2342',rough=0)
    s.area(f(oval(19,2.4,2.9,2.9,18)),'#c9402f',edge=.7,edge_colour='#2a2342',rough=0)
    for i in range(6): s.line(f([(-21+i*3.1,8),(-21+i*3.1,12)]),(1.1,.6,1.5,.6,.9,1.3)[i]*k,'#2a2342')
    s.line(f([(2,10.6),(15,10.6)]),.8*k,'#8a7f90'); s.area(f(oval(22,-2,.1,.1,6)),'#fbeecb')

# ================= the clipboard and the plan
def flask(b,s,x,y,turn,k=1):
    """her steel thermos, lying: green body, steel collar, the cup that screws on"""
    f=lambda P: turned(P,x,y,turn,k); body=curve([(-24,-6.6),(6,-6.8),(10,-4.8),(10,4.8),(6,6.8),(-24,6.6),(-26,0)],5,closed=True); cup=[(12.5,-5.6),(24,-5.0),(25,-3.6),(25,3.6),(24,5.0),(12.5,5.6)]
    if s is None: lies(b,f(body),6*k); lies(b,f(cup),5*k); return
    put_(s,f([(8,-4.6),(14,-4.6),(14,4.6),(8,4.6)]),'#8fa0b6',.6); put_(s,f(body),'#2f7566',.8); s.area(f([(-23,-4.8),(6,-5),(8,-3.6),(6,-2),(-23,-2)]),'#7fbfa6',rough=.04); s.area(f([(-23,3),(7,3),(6,5.8),(-23,5.6)]),'#1d4a50',rough=.04)
    s.area(f([(-25.6,-5.8),(-21.6,-6.4),(-21.6,6.4),(-25.6,5.8)]),'#a9b7c9',edge=.6,edge_colour='#2f3452',rough=.03); put_(s,f(cup),'#c3cedb',.7,'#2f3452'); s.area(f([(13,-4.2),(24,-3.8),(24,-1.6),(13,-1.8)]),'#ffffff',rough=.02); s.area(f([(13,2.6),(24,2.4),(23.6,4.4),(13,5)]),'#7d8ca6',rough=.03); s.line(f([(16,-5.3),(16,5.3)]),.6*k,'#5c6584')
    s.line(f([(-10,-3.4),(2,-3.4)]),.7*k,'#e6f4ea')
def quad(x,y,w,h,a): return [tuple(p) for p in turned([(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)],x,y,a)]
def clipboard(b,s,x,y,w,h,turn=0,k=1.):
    """the board and its steel clip; the paper is paper()"""
    f=lambda P: turned(np.float32(P)-[w/2,h/2],x,y,turn); r=4*k
    o=np.concatenate([np.stack([cx+r*np.cos(a),cy+r*np.sin(a)],1) for cx,cy,a0 in ((w-r,h-r,0),(r,h-r,1.57),(r,r,3.14),(w-r,r,4.71)) for a in [np.linspace(a0,a0+1.57,6)]])
    if s is None: lies(b,f(o),3.6*k); b.press(f(o),0,1.2*k,3*k); return
    s.at(b,x,y); put_(s,f(o),'#a8693f',.9,along=turn+4,rough=.14); s.line(f([(w-1.6*k,r),(w-1.6*k,h-r)]),1.2*k,'#d9a066'); s.line(f([(r,1.4*k),(w-r,1.4*k)]),1.2*k,'#e0ab72')
    p=lambda q: f(np.float32(q)*1.0+[6*k,7*k]); W,H=w-12*k,h-13*k
    s.area(p([(1.4*k,1.8*k),(W+1.4*k,1.4*k),(W+1.6*k,H+1.8*k),(1.4*k,H+1.6*k)]),'#7d5148',rough=.03); s.area(p([(0,0),(W,0),(W,H-9*k),(W-8*k,H),(0,H)]),'#fdf6e6',rough=.025,edge=.5,edge_colour='#8a7f90'); s.area(p([(W,H-9*k),(W-8*k,H),(W-7*k,H-8*k)]),'#d9cbb8',edge=.5,edge_colour='#8a7f90',rough=.03)
    s.at(None)
def clip(b,s,x,y,w,h,turn=0,k=1.):
    f=lambda P: turned(np.float32(P)*k+[0,-h/2],x,y,turn); s.at(b,x,y-h/2)
    put_(s,f([(-19,1),(19,1),(21,9),(-21,9)]),'#9aa9bd',.7,'#2f3452'); s.line(f([(-19.5,7.2),(19.5,7.2)]),1.5*k,'#eef3f5'); put_(s,f([(-9,2.5),(-7,-4.5),(7,-4.5),(9,2.5)]),'#c3cedb',.7,'#2f3452'); s.area(f(oval(0,-1.4,2,1.6,14)),'#5c6584',rough=0); s.line(f([(-6,-3),(6,-3)]),.8*k,'#ffffff'); s.at(None)
def paper(s,state,x,y,turn=0,w=122,h=126,k=1.,b=None):
    """what is drawn on today's sheet, in a strip under the clip: the open box in red, and what the work is: form, sketch, letter, talk. The words are the app's."""
    if b is not None: s.at(b,x,y)
    T=lambda P: turned(np.float32(P)*k-[w/2-10*k,h/2-13*k],x,y,turn); L=lambda P,wd,c='#33406e',**o: s.line(T(P),wd*k,c,**o); q=random.Random(4); red='#cf3b28'; W=w/k-20
    s.area(T(box(1,1.5,12.5,12.5)),'#fffdf4',edge=1.1*k,edge_colour='#33406e',rough=.02); L([(-3.5,4),(3,-2.6),(13,-1.6),(18,5),(15.5,14.6),(6,18),(-2.6,14),(-3.6,5),(1,-.6)],1.7,red,end=1.0)
    L([(-1,h/k-23),(W*.36,h/k-24.2),(W*.7,h/k-22.6)],1.2,red,end=.6) if state=='none' else None
    e=1.12; ox=W-41*e; M=lambda P: np.float32(P)*e+[ox,.4]
    if state=='form':
        s.area(T(M(box(0,-1,41,18))),'#e8eef0',edge=.6*k,edge_colour='#33406e',rough=.02)
        for r_ in range(3):
            c=(7,4,6)[r_]
            for i in range(c): s.area(T(M(box(10+i*4.1,1.2+r_*5.2,3.3,3.6))),'#fffdf4',edge=.45*k,edge_colour='#5a6a96',rough=0)
            L(M([(2,3.8+r_*5.2),(8,3.8+r_*5.2)]),.8,'#5a6a96')
        for i,g in enumerate('NORA'): s.words(g,('Josefin Sans',700),4.4*k,*T(M([(11.7+i*4.1,4.4)]))[0],'#cf3b28','middle')
        s.calm(T(M(box(0,-1,41,18))))
    elif state=='sketch':
        for a,c,r_ in ((4,4,4.4),(12,1.5,3.2),(37,12,4.6),(5,14,3)): s.area(T(M(oval(a,c,r_,r_,20))),'#cfe2b4',edge=.7*k,edge_colour='#3f7a55',rough=.04); s.area(T(M(oval(a,c,.7,.7,8))),'#3f7a55')
        L(M([(9,8),(17,6.5),(22,10),(21,16)]),2.,'#a86d44'); s.area(T(M(oval(14,13,4,2.4,20))),'#9cc0de',edge=.6*k,edge_colour='#2f6296',rough=.03); L(M([(25,-1),(41,-1),(41,6.5),(25,6.5)]),.9,red,closed=True,smooth=False); L(M([(33,-1),(33,6.5)]),.7,red); s.line(T(M(oval(33,2.8,2,2,14))),.7*k,red,closed=True)
    elif state=='letter':
        put_(s,T(M(box(6,-1.5,34,19))),'#f3e2bd',.7*k); L(M([(6,-1.5),(23,9),(40,-1.5)]),.9,'#6b5a5a',smooth=False); s.area(T(M(box(32,8.5,6,7))),'#2f6296',edge=.5*k,edge_colour='#fffdf4',rough=.02); L(M([(33,13),(35,10.5),(37,13)]),.8,'#fffdf4'); L(M([(11,13),(13,11.6),(15,13.4),(18,12),(24,12.6)]),.8,'#33406e')
    elif state=='talk':                                   # three people in the window of a video call
        s.area(T(M(box(1,-1.5,40,19))),'#3a4a7a',edge=.8*k,edge_colour='#2a2342',rough=.04)
        for i,(c,hc,co) in enumerate((('#e9ab84','#4a2a2c','#cf4f38'),('#d99a74','#d8c9a8','#4f7a4a'),('#f0bb95','#8a4a30','#f0bd4a'))): a=8.2+i*12.8; s.area(T(M(curve([(a-5.4,16.4),(a-3.6,11.4),(a+3.6,11.4),(a+5.4,16.4)],4))),co,rough=.03); s.area(T(M(oval(a,5.4,3.8,4.3,18))),hc,rough=.03); s.area(T(M(oval(a,6.6,2.9,3.6,18))),c,rough=.03)
    s.at(None)
def roll(b,s,x,y,w,h,turn=0,seed=5,text='All 34'):
    """the way to all 34: her planting plan, half unrolled, a mussel and a stone on its corners. x, y its middle"""
    k=h/38; f=lambda P: turned(np.float32(P)-[w/2,h/2],x,y,turn); c=np.linspace(0,1,14); sh=[(9*k,1.5*k)]+[(9*k+(w-15*k)*u,1.5*k+1.0*k*math.sin(u*7)) for u in c]+[(w-3*k,h*.45),(w-7*k,h-3*k)]+[(9*k+(w-16*k)*u,h-2*k+.9*k*math.sin(u*6+1)) for u in c[::-1]]
    if s is None: lies(b,f(sh),1.6*k); lies(b,f([(0,0),(14*k,0),(14*k,h),(0,h)]),6*k); return
    s.at(b,x,y,.14); s.area(f(sh),'#f6efdc',edge=.7,edge_colour='#8a7f90',rough=.03); s.area(f([(13*k,2.5*k),(24*k,2.8*k),(19*k,h-3*k),(13*k,h-3*k)]),'#cdbfae',rough=.03)
    lw=max(1,.95*k); red='#cf4f38'; g='#3f7a55'; tx=26*k; L=s.words(text,('Josefin Sans',700),25*k,*f([(tx,h*.5+8.4*k)])[0],'#2a2342',turn=turn)
    s.line(f([(tx,h-6.6*k),(tx+L*.5,h-5.4*k),(tx+L,h-6.8*k)]),1.5*k,red,end=.8)
    q=random.Random(seed); P=[]; x0=tx+L+9*k; s.line(f([(x0-4*k,h-4*k),(x0+12*k,h*.62),(w*.80,h*.55),(w-6*k,h*.25)]),2.6*k,'#b9d3e4')
    R=[4.6]*3+[3.9]*7+[3.0]*12+[1.5]*7+[2.4]*5
    for i,r in enumerate(R):                                  # thirty-four again, each where it finds room
        for t in range(3000):
            a,c_=q.uniform(x0+r*k,w-9*k-r*k),q.uniform((4+r)*k,h-(4.4+r)*k); 
            if all(math.hypot(a-u,c_-v)>(r+z+.35)*k for u,v,z in P): P.append((a,c_,r)); break
    for i,(a,c_,r) in enumerate(P):
        o=f(wavy(a,c_,r*k,0,360,(5,7,6)[i%3],.09,i)); s.area(o,(red if i<3 else '#bcd8a4' if i<10 else '#dfe9c8' if i<22 else '#f6efdc'),edge=.55*max(1,k*.8),edge_colour=g if i>2 else '#7d2f2c',rough=.02); r>2 and s.area(f(oval(a,c_,.6*k,.6*k,8)),g if i>2 else '#fff6e0',rough=0)
    # the rolled end
    s.area(f([(0,0),(13*k,0),(13*k,h),(0,h)]),'#e6d8bd',edge=.8,edge_colour='#4a2f3a',rough=.05); s.area(f([(2.2*k,1),(6*k,1),(6*k,h-1),(2.2*k,h-1)]),'#fffaec',rough=.03); s.area(f([(10*k,1),(13*k,1),(13*k,h-1),(10*k,h-1)]),'#b9a596',rough=.03)
    for v in (0,h): s.area(f(oval(6.5*k,v,6.6*k,2.4*k,24)),'#cdbb9f',edge=.7,edge_colour='#4a2f3a',rough=.03); s.line(f(oval(6.5*k,v,3.6*k,1.2*k,18)),.7,'#7a5f5a',closed=True)
    s.line(f([(-.2,h*.5),(6.5*k,h*.53),(13.1*k,h*.5)]),1.7*k,red); s.at(None)

# ================= what the sea left
def mussel(b,s,x,y,turn,l=8):
    o=lambda m=1: turned(np.float32(curve([(-.5,.02),(-.30,-.20),(.10,-.28),(.42,-.16),(.50,.05),(.34,.21),(-.05,.17)],5,closed=True))*l*m,x,y,turn)
    if s is None: lies(b,o(),l*.18); return
    s.at(b,x,y); s.area(o(),'#262b52',edge=.5,edge_colour='#14142c',rough=.05); f=lambda P: turned(np.float32(P)*l,x,y,turn); s.line(f([(-.32,-.12),(.08,-.19),(.34,-.10)]),l*.09,'#7f90c4',end=.5); s.line(f([(-.2,.05),(.12,.03),(.34,.08)]),.5,'#5566a0'); s.at(None)
def razor(b,s,x,y,turn,l=17):
    f=lambda P: turned(np.float32(P)*l,x,y,turn); top=[(-.5,-.04),(0,-.09),(.5,-.03)]; o=np.concatenate([curve(top,6),curve([(.52,.06),(0,.03),(-.5,.08)],6)])
    if s is None: lies(b,f(o),1.3); return
    s.at(b,x,y); s.area(f(o),'#b58f5c',edge=.5,edge_colour='#4a2f3a',rough=.05); s.line(f([(-.44,.0),(0,-.045),(.30,-.02)]),l*.055,'#efe0d4',end=.4); s.line(f([(.32,-.05),(.5,.0)]),l*.05,'#6b4a35'); s.at(None)
def cockle(b,s,x,y,turn,l=6):
    f=lambda P: turned(np.float32(P)*l,x,y,turn); o=curve([(0,.42),(-.46,.12),(-.40,-.28),(0,-.46),(.40,-.28),(.46,.12)],4,closed=True)
    if s is None: lies(b,f(o),1.2); return
    s.at(b,x,y); s.area(f(o),'#f6e6d4',edge=.5,edge_colour='#8a6a62',rough=.03)
    for a in (-.6,-.3,0,.3,.6): s.line(f([(0,.36),(a*.62,-.36+abs(a)*.25)]),.4,'#c08f7e')
    s.at(None)
def bladder(b,s,x,y,turn,l=26,seed=1):
    """a frond of bladderwrack (photographs 9 to 11): forks in two, a midrib, bladders in pairs"""
    q=random.Random(seed); R=[]; B=[]
    def go(p,a,ll,g):
        e=(p[0]+ll*math.cos(a),p[1]+ll*math.sin(a)); m=((p[0]+e[0])/2-math.sin(a)*ll*.08*q.uniform(-1,1),(p[1]+e[1])/2); R.append(([p,m,e],g))
        if g in (1,2):
            for sd in (-1,1): B.append((m[0]-math.sin(a)*sd*l*.036,m[1]+math.cos(a)*sd*l*.036,math.degrees(a)))
        if g<3:
            for sd in (-1,1): go(e,a+sd*q.uniform(.22,.62),ll*q.uniform(.70,1.0),g+1)
    go((-l*.5,0),q.uniform(-.2,.2),l*.26,0); f=lambda P: turned(P,x,y,turn)
    if s is None:
        for p,g in R: lies(b,ribbon(f(p),l*.09,l*.09),.8)
        return
    s.at(b,x,y)
    for p,g in R: s.line(f(p),l*(.062-.004*g)+.9,'#33291f',end=l*(.058 if g<3 else .085)+.9)
    for p,g in R: s.line(f(p),l*(.062-.004*g)+.2,('#5f4a22','#6f5a28','#80702e','#a89238')[g],end=l*(.058 if g<3 else .085)+.2)
    for p,g in R: g<3 and s.line(f(p),.5,'#d0b060')
    for a,c,t in B: P=f([(a,c)])[0]; s.area(oval(*P,l*.042,l*.031,12,t+turn),'#c99c3a',edge=.35,edge_colour='#33291f',rough=0); s.area(oval(P[0]-l*.012,P[1]-l*.012,l*.014,l*.012,8),'#fff0b8',rough=0)
    s.at(None)
def wrack(b,s,path,seed=1,k=1.,dens=1.,big=()):
    """an older tide line: crumbs of weed, shells here and there, on a thin damp rim. big: [(share of the way, what, size, turn)]"""
    p=np.float32(curve(path,14)); d=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; q=random.Random(seed); at=lambda u,o=0: (float(np.interp(u,d,p[:,0])),float(np.interp(u,d,p[:,1]))+o)
    if s is None: b.groove([p+[0,1.5]],1.9*k,1.0,berm=.5)
    T=[]
    for i in range(int(d[-1]*2.1*dens/k)):
        u=q.random()*d[-1]; cl=.5+.5*math.sin(u/(17*k)+seed)*math.sin(u/(41*k)); 
        if q.random()>cl**1.2+.22: continue
        x,y=at(u,q.gauss(0,.9*k)); a=q.uniform(-.7,.7); l=q.uniform(1.4,4.2)*k*(.6+.6*cl); T.append(([(x,y),(x+l*.5*math.cos(a)+q.uniform(-.8,.8),y+l*.5*math.sin(a)+q.uniform(-.9,.9)),(x+l*math.cos(a),y+l*math.sin(a))],q.choice((.6,.8,1.1))*k,q.choice(('#4a3a2c','#5d4a26','#7a5f2c','#33291f','#8a5a3a','#6b7040'))))
    if s is not None:
        for pts,w,c in T: s.at(b,*pts[0]); s.line(pts,w,c,end=w*.5)
        s.at(None)
    for i,(u,what,l,turn) in enumerate(big): 
        x,y=at(u*d[-1]); F=dict(bladder=bladder,mussel=mussel,razor=razor,cockle=cockle)[what]; F(b,s,x,y,turn,l,**({'seed':seed*10+i} if what=='bladder' else {}))
