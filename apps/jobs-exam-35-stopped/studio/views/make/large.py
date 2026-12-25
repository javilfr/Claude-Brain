"""One large thing on a page that only this job has: out of its place, its own words or her note, nothing invented. Each: f(s, v, x, y, w, h), seen from straight above like all that lies there."""
from things import *
import scene
def F(x,y,t,k=1.): c,n=math.cos(math.radians(t)),math.sin(math.radians(t)); return lambda a,b:(x+(a*c-b*n)*k,y+(a*n+b*c)*k)
def shade(s,v,q,d=9,k=.6): s.area([(a-v.sun*d,b+d*.6) for a,b in q],SH,strength=k,soft=1.8,over=True)
def sheet(s,v,x,y,w,h,t=0,c='#fdf6e4',d=7): q=turned(x,y,w,h,t); shade(s,v,q,d); s.area([(a,b+3) for a,b in q],'#a98a72',edge=.4); s.area(q,c,along=1,length=28,edge=.8); frosty(s,q); return q
def rect_(f,a,b,c,d): return [f(a,b),f(c,b),f(c,d),f(a,d)]
def marsk(s,v,x,y,w,h):
    """the gouge auger she takes into the field, turned out of the marsh: turf, clay, peat, sand with shells, as they lie under one another"""
    f=F(x+w*.5,y+h*.52,-7*v.sun,w/354); r=random.Random(3); shade(s,v,rect_(f,-166,-16,140,20),12); shade(s,v,[f(150,-66),f(166,-66),f(166,66),f(150,66)],10)
    s.area(rect_(f,120,-6,158,6),'#8fa0b4',along=0,edge=.9); s.line([f(122,-3),f(156,-3)],1.6,'#f0f6fa'); s.area([f(*p) for p in curve([(150,-62),(158,-68),(166,-62),(167,0),(166,62),(158,68),(150,62),(149,0),(150,-62)],5)],'#b9743a',along=88,edge=1); s.line([f(153,-56),f(152,0),f(153,56)],2.2,'#f0b878')
    s.area([f(-172,-3),f(-160,-19),f(118,-20),f(126,-8),f(126,8),f(118,20),f(-160,19),f(-172,3)],'#7d90a8',along=0,edge=1.1); L=[(-160,-104,'#4a3a34','#6a5040'),(-104,-52,'#e0c08a','#c99c5c'),(-52,16,'#3a2a2c','#5a3c34'),(16,78,'#a8a888','#83866c'),(78,116,'#6a4a34','#4f3828')]     # from the tip (deep) to the turf
    for a,b,c,d in L:
        n=8; e=[f(lerp(a,b,i/n),-13+1.6*math.sin(a+i*1.7)) for i in range(n+1)]+[f(b+3*math.sin(i*2+b),lerp(-13,13,i/4)) for i in range(5)]+[f(lerp(b,a,i/n),13+1.6*math.sin(b+i*1.3)) for i in range(n+1)]; s.area(e,lambda X,Y,c=c,d=d:mix(c,d,.5+.5*np.sin(X/7+Y/5)),along=0,length=9,rough=.15)
        for i in range(int((b-a)*.9)): u,z=r.uniform(a+2,b-2),r.uniform(-11,11); s.line([f(u,z),f(u+r.uniform(2,7),z+r.uniform(-2,2))],1.0,r.choice((tone(c,.35),tone(c,-.3),tone(d,.3))),end=.3)
    for i in range(9): u,z=r.uniform(-100,-56),r.uniform(-9,9); p=f(u,z); s.area(curve([(p[0]-4,p[1]+2),(p[0],p[1]-3.4),(p[0]+4,p[1]+2),(p[0]-4,p[1]+2)],4),'#fff6e4',edge=.6)
    for i in range(6): u,z=r.uniform(-50,12),r.uniform(-9,9); s.line([f(u,z),f(u+8,z+3),f(u+15,z)],1.5,'#c98a4a',end=.4)
    s.strokes([([f(r.uniform(82,116),r.uniform(-12,12)) for _ in (0,)]*1+[f(112+r.uniform(0,18),r.uniform(-22,22))],1.6,r.choice(('#8fae4c','#5c7f38','#d8c06a')),.3) for _ in range(46)]); s.line([f(-160,-15.5),f(116,-16.5)],1.8,'#eef5fa',end=.5)
    for a in(-104,-52,16,78): s.line([f(a,18),f(a,30)],1.2,'#fdf6ea'); 
    feather0(s,*f(-96,58)); feather0(s,*f(-40,64)); pebble_(s,v,*f(70,52),9,seed=4)
def bremen(s,v,x,y,w,h):
    """rain-garden plants in their crate, ready to be set out: what stands wet and what stands dry; rain in the zinc tub beside"""
    k=w/354; f=F(x+w*.40,y+h*.5,-2,k); r=random.Random(6); q=rect_(f,-134,-86,128,86); shade(s,v,q,13); s.area([(a,b+6) for a,b in q],'#6a4430'); s.area(q,'#c08a56',along=0,edge=1); s.area(rect_(f,-126,-78,120,78),'#4a3038')
    G=[('#5f9a4a','#8fbb58','#2f6a3c'),('#c98a42','#e9c47c','#8a4f2c'),('#7fa04a','#c9b25a','#4f7a34'),('#8f5a7a','#c98aa8','#5a3a5a')]
    for i in range(4):
        for j in range(3):
            c=G[(i+j*3)%4]; a,b=-95+i*62,-52+j*52; p=f(a,b); s.area([f(a-24,b-21),f(a+24,b-21),f(a+22,b+22),f(a-22,b+22)],'#33343f',edge=.7); s.area(oval(*p,18*k,16*k),'#5a4034'); L=[]
            for n in range(54): t=r.uniform(0,6.28); l=r.uniform(12,32)*k; L.append(([p,(p[0]+l*.6*math.cos(t),p[1]+l*.55*math.sin(t)-3),(p[0]+l*math.cos(t+.25),p[1]+l*.9*math.sin(t+.25))],2*k,r.choice(c),.25))
            s.strokes(L)
            if (i+j)%3==0: [s.area(oval(p[0]+r.uniform(-17,17)*k,p[1]+r.uniform(-16,14)*k,3.6*k,3.2*k),('#4a2a38','#f2c04e')[j%2],edge=.6) for _ in range(6)]
            if (i+j)%3==1: a_=f(a+15,b+2); s.area([(a_[0]-3,a_[1]-20*k),(a_[0]+4,a_[1]-20*k),(a_[0]+4,a_[1]+3),(a_[0]-3,a_[1]+3)],'#fdf6e4',edge=.7); s.line([(a_[0],a_[1]-17*k),(a_[0],a_[1]-7*k)],1,'#23407c')
    s.line([f(-134,-82),f(128,-82)],2,'#f0c08a'); [s.area(oval(*f(a,b),1.8,1.8),'#5a4a48') for a in(-129,123) for b in(-70,0,70)]
    g=(x+w*.89,y+h*.62); R=36*k; shade(s,v,oval(*g,R,R*.92),12); s.area(oval(*g,R,R*.92),'#aebccb',edge=1.1); s.area(oval(*g,R*.86,R*.78),lambda X,Y:mix('#8fd0e6','#2f6ea4',np.clip((Y-g[1]+R)/(2*R),0,1)),edge=.7)
    for a,b,c in((-8,-6,12),(10,8,9)): [s.line([tuple(p) for p in oval(g[0]+a,g[1]+b,c*z*k,c*z*.8*k)],1.2,'#e6f6fa',closed=True) for z in(.4,.9)]
def vejle(s,v,x,y,w,h):
    """the staff on which one reads how high the fjord stands: at Vejle the town plans for that"""
    k=w/354; f=F(x+w*.5,y+h*.5,5*v.sun,k); q=rect_(f,-172,-34,172,34); shade(s,v,q,12); s.area([(a,b+4) for a,b in q],'#6d6f80'); s.area(q,'#fdf8ec',along=0,length=30,edge=1); r=random.Random(5)
    for m in range(3):                                              # metres: 0, 1, 2; the blocks of ten centimetres
        X=-160+m*110
        for i in range(10):
            c='#c9382a' if m==2 else '#23315c'; a=X+i*11
            s.area(rect_(f,a,(-30 if i%2 else -10),a+11,(-10 if i%2 else 10)),c)
        s.line([f(X,-33),f(X,33)],1.8,'#23315c',smooth=False); p=f(X+8,28); s.words(str(m),B9,24*k,*p,'#c9382a' if m==2 else NAVY)
        s.words('m',B7,14*k,*f(X+24,28),'#6a6a80')
    s.area([f(-172,-34),f(-172+92,-34),f(-172+84,-12),f(-172+97,6),f(-172+88,34),f(-172,34)],'#5f7a3a',strength=.42,over=True,rough=.3,soft=2)                                                     # weed as far as the water usually comes
    for i in range(26): a,b=r.uniform(-170,-88),r.uniform(-34,34); s.line([f(a,b),f(a+r.uniform(-14,14),b+r.uniform(4,18)),f(a+r.uniform(-18,18),b+r.uniform(18,30))],2.4,r.choice(('#5f7a3a','#3f5a34','#8a8a3a')),end=.4)
    for i in range(8): p=f(r.uniform(-168,-96),r.uniform(-28,28)); s.area(oval(*p,3.4,3),'#e6e0d6',edge=.8); s.area(oval(*p,1.2,1),'#5a5468')
    u=-160+176; s.line([f(u,-44),f(u,44)],3.4,'#2a7ab8',end=3); s.area([f(u,-42),f(u-13,-60),f(u+13,-60)],'#2a7ab8',edge=.8)                                                    # her own mark
    for a in(-166,166): s.area(oval(*f(a,-24),2.6,2.6),'#8f98a8',edge=.8); s.area(oval(*f(a,24),2.6,2.6),'#8f98a8',edge=.8)
    s.line([f(-168,-31),f(168,-31)],1.6,'#ffffff',end=.5); find(s,v,'mussel',*(np.array(f(108,52))-np.array([30,16])),70,44,3)
def rope_(s,v,P,w): s.line([(a-v.sun*7,b+6) for a,b in P],w,SH,over=True,end=w); s.line(P,w,'#7a5240',end=w); s.line(P,w-2.6,'#e8c78c',end=w-2); C=curve(P,7); s.strokes([([(a-w*.3,b+w*.34),(a+w*.3,b-w*.34)],1.3,'#a87848',.7) for a,b in C]); 
def kiel(s,v,x,y,w,h):
    """on the quay of the lock: a lifebuoy and the hawser of a ship, coiled down"""
    k=w/354; cx,cy=x+w*.27,y+h*.52; 
    for i in range(5): R=(88-i*15)*k; P=[(cx+w*.42+R*math.cos(t)*1.05,cy+R*.86*math.sin(t)) for t in np.linspace(.3*i,.3*i+6.3,40)]; rope_(s,v,P,13*k)
    rope_(s,v,curve([(cx+w*.42+88*k,cy+20*k),(cx+w*.42+96*k,cy+66*k),(cx+w*.42+60*k,cy+90*k),(cx+w*.42-20*k,cy+94*k)],8),13*k)
    A=[(cx+76*k*math.cos(t),cy+74*k*math.sin(t)) for t in np.linspace(0,6.283,60)]; B=[(cx+40*k*math.cos(t),cy+38*k*math.sin(t)) for t in np.linspace(0,6.283,50)]; O=A+[A[0]]+B[::-1]+[B[-1]]; s.area([(a-v.sun*11,b+8) for a,b in O],SH,strength=.6,over=True,soft=2)
    s.area(O,lambda X,Y:mix('#fffdf4','#cfd6e2',np.clip(np.hypot(X-cx+14*k*v.sun*-1,Y-cy+12*k)/(80*k)*1.1-.35,0,1))); s.line(A,1.4,'#3a3650',closed=True); s.line(B,1.4,'#3a3650',closed=True)
    for t0 in(.42,1.99,3.56,5.13): t=np.linspace(t0-.25,t0+.25,9); s.area([(cx+76.5*k*math.cos(a),cy+74.5*k*math.sin(a)) for a in t]+[(cx+39.5*k*math.cos(a),cy+37.5*k*math.sin(a)) for a in t[::-1]],'#d8402c',edge=.8)
    G=[(cx+(80+5*abs(math.sin(2*t-.84)))*k*math.cos(t),cy+(78+5*abs(math.sin(2*t-.84)))*k*math.sin(t)) for t in np.linspace(0,6.283,60)]; s.line(G,3.2*k,'#7a5240',closed=True); s.line(G,2*k,'#f0dcb0',closed=True)
    s.line([(cx+66*k*math.cos(t),cy+64*k*math.sin(t)) for t in np.linspace(3.7,4.9,12)],2.4,'#ffffff',end=.5)
def mette(s,v,x,y,w,h):
    """coffee for two and two cinnamon rolls: Mette works there, ask her first"""
    k=w/354; f=F(x+w*.5,y+h*.52,-3,k); q=[f(*p) for p in [(-162,-75),(158,-77),(167,-68),(168,66),(159,76),(-160,75),(-169,66),(-170,-66)]]; shade(s,v,q,13); s.area([(a,b+6) for a,b in q],'#7a4a30'); s.area(q,'#cf9a62',along=2,length=40,edge=1); r=random.Random(2)
    for i in range(16): b=r.uniform(-66,66); a=r.uniform(-150,60); s.line([f(a,b),f(a+50,b+r.uniform(-2,2)),f(a+r.uniform(70,110),b+r.uniform(-3,3))],1,r.choice(('#a8703f','#e6bb86')),end=.3)
    for a,b,c,d in((-104,-14,'#d9482f',1),(106,16,'#2a62b0',-1)):
        p=f(a,b); s.area(oval(p[0]-v.sun*12,p[1]+9,48*k,45*k),SH,strength=.5,over=True,soft=3); s.area(oval(*p,50*k,48*k),'#fdf6ea',edge=.9); s.line([tuple(z) for z in oval(*p,43*k,41*k)],1.3,c,closed=True); hx,hy=f(a-38*d,b+22); s.line(curve([f(a-24*d,b+8),f(a-44*d,b+10),f(a-44*d,b+28),f(a-20*d,b+22)],6),7*k,c); s.area(oval(*p,31*k,30*k),c,edge=1); s.area(oval(*p,26*k,25*k),'#5a3428',edge=.8); s.area([(p[0]+18*k*math.cos(t)*(1 if i%2 else .82),p[1]+16*k*math.sin(t)*(1 if i%2 else .82)) for i,t in enumerate(np.linspace(0,6.1,16))],'#c98f62',soft=2,strength=.8); s.line([(p[0]+28.5*k*math.cos(t),p[1]+27.5*k*math.sin(t)) for t in np.linspace(3.6,5,9)],2,'#ffffff',end=.4)
        for z in(-8,8): s.line(curve([(p[0]+z*k,p[1]-6*k),(p[0]+(z-7)*k,p[1]-28*k),(p[0]+(z+6)*k,p[1]-46*k),(p[0]+(z-3)*k,p[1]-66*k)],6),2.6,'#fdf6ea',end=.4)
    for a,b in((-22,28),(24,-30)):
        p=f(a,b); s.area(oval(p[0]-v.sun*7,p[1]+6,34*k,31*k),SH,strength=.5,over=True,soft=2); s.area(oval(*p,33*k,30*k),'#d9944a',edge=1); S_=[(p[0]+t*4.4*k*math.cos(t),p[1]+t*4*k*math.sin(t)) for t in np.linspace(.6,6.9,46)]; s.line(S_,5.5*k,'#7a3f24',end=2); s.line([(a_-1.4,b_-1.6) for a_,b_ in S_],1.6*k,'#f3c98a',end=.5); [s.area(oval(p[0]+r.uniform(-24,24)*k,p[1]+r.uniform(-20,20)*k,1.9*k,1.6*k),'#ffffff') for _ in range(20)]
def luebeck(s,v,x,y,w,h):
    """thirty pebbles from that beach, five rows of six: the thirty days off she wrote down"""
    r=random.Random(8); k=w/354; C=('#f3ece2','#e6d6c4','#d9dbe2','#fbf6ee','#cfc6c4','#eac9ac')
    for j in range(3):
        for i in range(10):
            a=x+w*(.055+.099*i)+r.uniform(-3,3); b=y+h*(.17+.33*j)+r.uniform(-4,4); R=r.uniform(12.6,15.6)*k; t=r.uniform(-30,30); o=[(a+R*math.cos(z)*(1+.08*math.sin(2*z+i)),b+R*.86*math.sin(z)*(1+.1*math.cos(3*z+j))) for z in np.linspace(0,6.1,13)]; o=curve(o+o[:1],3); c=C[r.randrange(6)]
            s.area(oval(a,b+2,R*1.35,R*1.2),'#a8785a',strength=.5,soft=3); s.area([(p-v.sun*9,z+6) for p,z in o],SH,strength=.62,over=True,soft=1.6); s.area(o,lambda X,Y,a=a,b=b,R=R,c=c:mix(c,tone(c,-.42),np.clip(((X-a)*-v.sun+(Y-b))/(R*2)+.1,0,1)),along=t,edge=.8,edge_colour='#6a5a60'); s.line([(a+v.sun*R*.5,b-R*.5),(a+v.sun*R*.1,b-R*.62)],2,'#ffffff',end=.6)
            if r.random()<.4: s.line([(a-R*.7,b+r.uniform(-4,4)),(a,b+r.uniform(-3,3)),(a+R*.7,b+r.uniform(-4,4))],1.2,tone(c,-.35),end=.4)
def leafshape(s,f,kind,c):
    if kind=='oak': L=[(0,-44),(7,-38),(6,-32),(14,-28),(11,-20),(19,-14),(14,-6),(21,2),(14,9),(17,18),(9,22),(5,32),(0,34)]
    elif kind=='beech': L=[(0,-42),(8,-32),(15,-18),(17,-2),(13,14),(6,26),(0,32)]
    elif kind=='birch': L=[(0,-34),(6,-22),(13,-12),(19,4),(14,16),(6,22),(0,24)]
    elif kind=='maple': L=[(0,-44),(6,-28),(14,-34),(13,-20),(30,-24),(25,-10),(36,-2),(22,6),(24,16),(8,14),(0,22)]
    elif kind=='ash': L=None
    if L: o=L+[(-a,b) for a,b in L[::-1]]; s.area([f(*p) for p in (curve(o,3) if kind in('beech','birch') else curve(o,2))],c,edge=.9,edge_colour=tone(c,-.5)); e=L[-1][1]; s.line([f(0,L[0][1]+3),f(0,e+16)],1.6,tone(c,-.45)); [s.line([f(0,b+6),f(m*(11 if kind!='maple' else 18),b-3)],.9,tone(c,-.4),end=.4) for b in range(-26,22,9) for m in(-1,1)]
def skov(s,v,x,y,w,h):
    """leaves of a forest laid on a sheet as one keeps them: oak, beech, birch, maple, a twig of spruce"""
    k=w/354; q=sheet(s,v,x+6*k,y+4,w-12*k,h-10,-1.4,'#fbf4e0'); 
    for i,(kd,c,t) in enumerate((('oak','#b9692f',8),('beech','#d98a3a',-7),('maple','#c8452c',4),('birch','#e6b83f',-10))):
        p=at(q,.115+.19*i+(.012 if i>1 else 0),.44); f=F(*p,t,1.18*k); g=F(p[0]-v.sun*3,p[1]+3,t,1.18*k); s.area([g(*a) for a in((-13,-30),(13,-30),(17,14),(0,30),(-17,14))],SH,strength=.32,over=True,soft=2.5); leafshape(s,f,kd,c); z=f(0,44); s.area([(z[0]-11,z[1]-4),(z[0]+11,z[1]-5),(z[0]+11,z[1]+3),(z[0]-11,z[1]+4)],'#e9dfc0',strength=.85,edge=.5)
    p=at(q,.885,.47); f=F(*p,14,1.15*k); s.line([f(0,48),f(0,-42)],2.6,'#7a4a34'); r=random.Random(3); s.strokes([([f(0,b),f(m*r.uniform(11,17)*(1-(-b/90)*.6),b-9)],1.7,r.choice(('#3f7a4a','#2f5f3c','#6f9a52')),.4) for b in np.linspace(-42,34,30) for m in(-1,1)]); [s.line([f(0,b),f(m*22,b-14)],1.8,'#5a4034') or s.strokes([([f(m*22*u,b-14*u),f(m*22*u+z,b-14*u-9)],1.5,'#4f8a4a',.4) for u in(.3,.5,.7,.9,1) for z in(-6,6)]) for b in(20,2) for m in(-1,1)]
    for i in range(5): a=at(q,(.115+.19*i+(.012 if i>1 else 0)) if i<4 else .885,.90); s.line([(a[0]-20*k+j*2.6*k,a[1]+1.8*math.sin(j*1.7+i)) for j in range(15+i%2*2)],1.1,'#4a6aa0')
def square_(s,v,x,y,w,h):
    """the water square as a card model: three basins, each takes the rain its own way, the deepest is a pitch when it is dry"""
    k=w/354; f=F(x+w*.5,y+h*.5,-2,k); q=rect_(f,-172,-84,172,84); shade(s,v,q,14); s.area([(a,b+7) for a,b in q],'#b9a890'); s.area(q,'#fdfaf0',along=1,edge=1); 
    def basin(a,b,c,d,n,col): 
        for i in range(n): o=i*7; s.area(rect_(f,a+o,b+o,c-o,d-o),tone('#e9e2d2',-.07*i),edge=.8,edge_colour='#8f8a94'); s.area([f(a+o,b+o),f(c-o,b+o),f(c-o,b+o+4),f(a+o,b+o+4)],'#6a7090',strength=.4,over=True)
        o=n*7; s.area(rect_(f,a+o,b+o,c-o,d-o),col,along=0,edge=.9); s.area(rect_(f,a+o,b+o,c-o,b+o+7),'#1f3a6a',strength=.4,over=True); return a+o,b+o,c-o,d-o
    A=basin(-36,-74,162,66,4,lambda X,Y:mix('#5fb0d6','#2a6ea8',np.clip((Y-y)/h,0,1))); a,b,c,d=A; s.line([f(a+6,b+12),f(c-6,b+12),f(c-6,d-6),f(a+6,d-6),f(a+6,b+12)],1.7,'#fdf6e8',smooth=False); s.line([f((a+c)/2,b+12),f((a+c)/2,d-6)],1.5,'#fdf6e8',smooth=False); s.line([tuple(p) for p in oval(*f((a+c)/2,(b+d)/2+3),13*k,12*k)],1.5,'#fdf6e8',closed=True)
    basin(-160,-74,-52,-12,1,'#6fb6d6'); basin(-160,8,-52,74,2,'#4f9cc6'); 
    s.line([f(-106,-12),f(-106,8)],4,'#5fa8cc'); s.line([f(-52,-40),f(-36,-40)],4,'#5fa8cc'); r=random.Random(4)
    for a,b in((-40,76),(-6,77),(30,76),(66,77),(102,76),(138,77),(-166,-2),(-58,-80)): p=f(a,b); s.area(oval(p[0]-v.sun*7,p[1]+5,8*k,7*k),SH,strength=.5,over=True); [s.area(oval(p[0]+r.uniform(-4,4)*k,p[1]+r.uniform(-4,4)*k,5.4*k,5*k),r.choice(('#8fb458','#6f9a4a','#b9c26a')),edge=.5) for _ in range(5)]
    for a,b,c in((-120,-4,'#c9382a'),(10,-79,'#e6a83a'),(90,72,'#2a62b0')): p=f(a,b); s.area([(p[0],p[1]),(p[0]-v.sun*12,p[1]+6),(p[0]-v.sun*12,p[1]+8),(p[0]+2,p[1]+3)],SH,strength=.6,over=True); s.area(oval(*p,3.2*k,3*k),c,edge=.6)
def bath(s,v,x,y,w,h):
    """the photograph of the harbour bath that she keeps, under a clip, with its negatives"""
    k=w/354; f=F(x+w*.72,y+h*.60,7,k); q=rect_(f,-104,-30,104,30); shade(s,v,q,7); s.area(q,'#5a3a30',edge=.8,strength=.95); [s.area(rect_(f,-100+i*50,-20,-56+i*50,20),('#c97a4a','#e09a5a','#b9683f','#d98a4a')[i],along=2,edge=.5) for i in range(4)]; [s.area([f(-100+i*50,20),f(-90+i*50,-6),f(-62+i*50,6),f(-56+i*50,20)],'#8a4a34') for i in range(4)]; [s.area(rect_(f,-101+i*10,z,-96+i*10,z+5),'#f3dcb4') for i in range(21) for z in(-28,23)]
    o_photo(s,v,None,x,y,w*.72,h); a,b=x+w*.37,y+7; s.line(curve([(a-7,b+22),(a-7,b-5),(a+7,b-6),(a+7,b+28),(a-3,b+28),(a-3,b+2)],5),2.6,'#8fa3b8'); s.line(curve([(a-8,b+20),(a-8,b-5),(a+6,b-7)],5),1,'#ffffff')
def fano(s,v,x,y,w,h):
    """marram grass: in the wind the tips of its blades draw circles in the sand round it, as on Fanø's dunes"""
    r=random.Random(9); k=w/354; cx,cy=x+w*.46,y+h*.52; 
    for i,R in enumerate((44,58,70,82,95,110,126)):
        a0=r.uniform(-.7,.1); a1=a0+r.uniform(3.6,5.6); P=[(cx+R*k*1.28*math.cos(t),cy+R*k*.80*math.sin(t)) for t in np.linspace(a0,a1,34)]; s.line([(a+v.sun*1.6,b-1.8) for a,b in P],2.6*k,'#ffecc6',end=.4); s.line(P,2.4*k,'#8f5f44',end=.4)
    long_(s,v,cx,cy+6,46,96,.45); s.area(curve([(cx-40*k,cy+9),(cx-14*k,cy-9),(cx+22*k,cy-8),(cx+42*k,cy+8),(cx+6*k,cy+17),(cx-40*k,cy+9)],5),'#c99a62',rough=.3); L=[]
    for i in range(150): t=r.uniform(0,6.283); l=r.uniform(40,128)*k; a=cx+r.uniform(-16,16)*k; b=cy+r.uniform(-6,6)*k; e=(cx+l*1.24*math.cos(t),cy+l*.80*math.sin(t)); L.append((e[1],[(a,b),(lerp(a,e[0],.5)+r.uniform(-5,5),lerp(b,e[1],.5)-l*.17),e],r.uniform(1.6,2.8)*k,r.choice(('#7f9a4a','#c9b25a','#a9b060','#e6cf7a','#5f7f42','#f3e2a0'))))
    s.strokes([(p,w_,c,.25) for _,p,w_,c in sorted(L,key=lambda q:q[0])]); 
    for i in range(5): t=.4+i*.5; s.line([(cx+(i-2)*2,cy),(cx+(26-i*13)*k,cy-42*k),(cx+(50-i*24)*k,cy-(70+i%2*9)*k)],2.2,'#b98a4a'); p=(cx+(50-i*24)*k,cy-(80+i%2*9)*k); s.area(curve([(p[0]-3.5,p[1]+13),(p[0]-4,p[1]-6),(p[0],p[1]-15),(p[0]+4,p[1]-6),(p[0]+3,p[1]+13),(p[0]-3.5,p[1]+13)],4),'#e0b464',edge=.7)
    find(s,v,'shell',x+w*.80,y+h*.58,70*k,58,5)
def aalborg(s,v,x,y,w,h):
    """housing, as a model of wood and card: courts with trees, open on one side to the light"""
    k=w/354; f=F(x+w*.5,y+h*.5,2,k); q=rect_(f,-172,-86,172,86); shade(s,v,q,13); s.area([(a,b+6) for a,b in q],'#a8845a'); s.area(q,'#f3e6cc',along=1,edge=1); s.area(rect_(f,-172,-86,172,-62),'#7fb6cf',along=0); s.line([f(-172,-62),f(172,-62)],2,'#fdf6ea'); r=random.Random(2)
    def h_(a,b,c,d,t,c1,c2,c3):                                # a block seen from above: two slopes of its roof, its shade as long as it is high
        s.area([f(a,b),f(c,b),f(c-v.sun*t,b+t*.7),f(c-v.sun*t,d+t*.7),f(a-v.sun*t,d+t*.7),f(a-v.sun*t if v.sun>0 else a,b+t*.7 if v.sun>0 else b)],SH,strength=.55,over=True,soft=1.5)
        if c-a>d-b: m=(b+d)/2; s.area(rect_(f,a,b,c,m),c1,edge=.9); s.area(rect_(f,a,m,c,d),c2,edge=.9); s.line([f(a,m),f(c,m)],1.7,'#fff6e4'); [s.area(rect_(f,u,m+4,u+6,m+10),'#fdf6e8',edge=.5) for u in np.arange(a+9,c-10,17)]
        else: m=(a+c)/2; s.area(rect_(f,a,b,m,d),c1 if v.sun<0 else c2,edge=.9); s.area(rect_(f,m,b,c,d),c2 if v.sun<0 else c1,edge=.9); s.line([f(m,b),f(m,d)],1.7,'#fff6e4'); [s.area(rect_(f,m+4,u,m+10,u+6),'#fdf6e8',edge=.5) for u in np.arange(b+9,d-10,17)]
    for a in(-160,-46,68):
        c1,c2=(('#e07a4a','#b9502f'),('#6f8fae','#46658a'),('#e9b45a','#c98a36'))[(a+160)//114]; s.area(rect_(f,a+20,-26,a+74,52),'#a9c070',edge=.6); h_(a,-52,a+92,-26,20,c1,c2,0); h_(a,-22,a+24,74,16,c1,c2,0); h_(a+68,-22,a+92,40,12,c1,c2,0)
        for u,z in((38,-8),(54,14),(40,36)): p=f(a+u,z); s.area(oval(p[0]-v.sun*7,p[1]+5,8*k,7*k),SH,strength=.45,over=True); [s.area(oval(p[0]+r.uniform(-4,4)*k,p[1]+r.uniform(-4,4)*k,5.6*k,5*k),r.choice(('#8fb458','#6f9a4a','#c9b85a')),edge=.5) for _ in range(5)]
    [s.area(rect_(f,a,-70,a+26,-60),'#e0c394',edge=.6) for a in(-120,-6,110)]
def street(s,v,x,y,w,h):
    """the street she lives in, drawn on a long strip: her door blue, theirs orange, and the few steps between; her key lies on it"""
    k=w/354; q=sheet(s,v,x+2,y+6,w-4,h-20,1.2); p=Pen(s,x+18*k,y+h*.14,w-36*k,h*.70); p.k=(w-36*k)/300; p.y=y+h*.80; r_street(p,None); s.line([(x+16*k,p.y-7*p.k),(x+w-18*k,p.y-7*p.k)],1.2,'#4a5478')
    a,b=x+w*.80,y+h*.12; p.g([(262,8),(262,62),(294,62),(294,8)],'#d9a26a'); p.g([(258,62),(278,84),(298,62)],'#a8432f'); p.tree(8,8,34); r=random.Random(2)
    for i in range(9): u=lerp(46,172,i/8); p.o(u,-2+(3 if i%2 else -2),3.2,1.7,'#c9432f',.3)
    f=F(x+w*.60,y+h*.84,-14,k*1.25); o=[f(-26,-2.6),f(24,-2.6),f(24,9),f(18,9),f(18,4),f(13,4),f(13,8),f(8,8),f(8,2.6),f(-26,2.6)]; g=f(-36,0); shade(s,v,o,5); shade(s,v,oval(*g,13*k,12.5*k),5); s.area(o,'#d9dde4',edge=1); s.area([oval(*g,14*k,13.4*k),oval(*g,6*k,5.6*k)],'#d9dde4',edge=1); s.line([f(-24,-1),f(22,-1)],1.4,'#ffffff')
def waal(s,v,x,y,w,h):
    """the river at Nijmegen on a rolled map: the old bend, and the second channel that was dug for it, an island between"""
    k=w/354; f=F(x+w*.5,y+h*.5,-2.5,k); q=rect_(f,-160,-74,160,74); shade(s,v,q,11); s.area(q,'#f6ecd0',along=1,edge=.8); C=lambda L,n=8:[f(*p) for p in curve(L,n)]; r=random.Random(4)
    for i in range(34): a,b=r.uniform(-150,132),r.uniform(-68,56); s.area(rect_(f,a,b,a+r.uniform(14,30),b+r.uniform(9,16)),r.choice(('#d5df9e','#c3d388','#eadb9c','#cfd89a')),edge=.45,edge_colour='#a9b070')
    s.area(ribbon(C([(-162,30),(-90,48),(-10,34),(60,2),(110,-8),(162,-30)]),34*k,34*k,40*k),'#4f9cc8',along=0,edge=1); s.area(ribbon(C([(-108,42),(-84,2),(-20,-22),(50,-34),(112,-14)]),14*k,14*k,17*k),'#6fb8dc',along=0,edge=1); s.line(C([(-156,26),(-88,43),(-10,29),(58,-3),(110,-13),(158,-34)]),1.4,'#d6eef6'); s.line(C([(-158,-10),(-96,-22),(-22,-48),(56,-60),(158,-52)]),3,'#6f8f3f'); s.line(C([(-158,58),(-90,72),(0,58),(78,26),(158,4)]),3,'#a8573a')
    for a,b in((-60,18),(-30,6),(0,2),(30,-10),(56,-18)): p=f(a,b); s.area(oval(*p,5*k,4.6*k),'#7fa04a',edge=.8)
    for a,z in((-34,62),(34,-56),(60,60)): s.line([f(a,z-10),f(a+3,z+10)],.1,'#fff')
    s.line([f(30,-62),f(44,42)],4.6,'#a8432f',end=4.6); s.line([f(30,-62),f(44,42)],1.4,'#fdf0d8'); s.area([f(-64,34),f(-26,30),f(-20,35),f(-26,40),f(-62,42)],'#23315c',edge=.7); s.area([f(-60,35),f(-44,33),f(-43,38),f(-59,40)],'#d9482f')
    for a in(-164,164): s.area(rect_(f,a-9,-80,a+9,80),lambda X,Y:mix('#fff6de','#c9a878',.5+.5*np.sin(X/3)),along=88,edge=1); s.area(oval(*f(a,80),9*k,4*k),'#d9bd8e',edge=.8)
def alster(s,v,x,y,w,h):
    """the rope is made fast: sent, and nothing to do but wait"""
    k=w/354*1.62; o=scene.FROST; scene.cleat(s,x+w*.47,y+h*.50,k)
def oslo(s,v,x,y,w,h):
    """a pocket dictionary, Norwegian and Danish side by side: how near the two are"""
    k=w/354; f=F(x+w*.5,y+h*.5,-2,k); q=rect_(f,-172,-86,172,86); shade(s,v,q,13); s.area([(a,b+5) for a,b in q],'#5f1f24'); s.area(q,'#a8323a',edge=1)
    for m in(-1,1):
        for e in(4,2): s.area([f(m*2,-80+e),f(m*165,-78+e),f(m*165,78+e),f(m*2,80+e)],'#e0cfa8',edge=.4)
        s.area([f(m*1,-80),f(m*80,-83),f(m*164,-78),f(m*164,78),f(m*80,80),f(m*1,82)],lambda X,Y:mix('#fffaf0','#e0d0ae',np.clip(1.1-np.abs(X-x-w/2)/(34*k),0,.8)),edge=.8)
    s.words('norsk',B9,17*k,*f(-150,-56),'#a8323a'); s.words('dansk',B9,17*k,*f(22,-56),'#a8323a'); s.line([f(-150,-49),f(-22,-51)],1.2,'#c9a878'); s.line([f(22,-51),f(150,-49)],1.2,'#c9a878')
    for i,(a,b) in enumerate((('grønn','grøn'),('vann','vand'),('snø','sne'),('tre','træ'),('gate','gade'))): s.words(a,B7,20*k,*f(-150,-28+i*24),NAVY); s.words(b,B7,20*k,*f(22,-28+i*24),NAVY); s.line([f(-24,-34+i*24),f(12,-34+i*24)],1.1,'#d9a25a',end=.6) 
    s.area([f(-2,-82),f(8,-82),f(9,92),f(3,86),f(-3,92)],'#e9b64a',along=88,edge=.8); f2=(x+w*.90,y+h*.86); pencil_(s,v,f(96,96),f(142,34))
def pencil_(s,v,a,b,c='#2a62b0'):
    a=np.array(a,float); b=np.array(b,float); d=(b-a)/np.hypot(*(b-a)); n=np.array([-d[1],d[0]]); g=lambda L:[tuple(z) for z in L]; s.area(g([a+n*4-[v.sun*6,-4],b-[v.sun*3,-2],a-n*4-[v.sun*6,-4]]),SH,strength=.5,over=True); s.area(g([a+n*3.8,b-d*12+n*3.8,b-d*12-n*3.8,a-n*3.8]),c,edge=.8); s.line(g([a+n*1.2,b-d*13+n*1.2]),1.2,'#9fc4ea'); s.area(g([b-d*12+n*3.8,b,b-d*12-n*3.8]),'#f0d2a8',edge=.6); s.area(g([b-d*4+n*1.2,b,b-d*4-n*1.2]),'#1f4f9a')
def broen(s,v,x,y,w,h):
    """the footbridge drawings she sent with it: the view, the section, the deck from above"""
    k=w/354
    for i in(2,1): sheet(s,v,x+8+i*5,y+2+i*6,w-26,h-22,1.4+i*1.6,'#c6dcea',5)
    q=sheet(s,v,x+6,y+4,w-20,h-20,-.6,'#edf5f8',4); f=lambda a,b:at(q,a/334,b/160); B='#2a4f8a'
    s.area([f(6,70),f(328,70),f(328,82),f(6,82)],'#9ccbe0'); s.line([f(6,70),f(328,70)],1.3,'#2f7ab0'); D=[(20+i*29.4,58-34*math.sin(math.pi*i/10)) for i in range(11)]; s.line([f(*p) for p in curve(D,5)],5.4,'#a8573a'); s.line([f(a,b-13) for a,b in curve(D,5)],1.8,B)
    [s.line([f(a,b),f(a,b-13)],1.2,B) for a,b in D]; [s.line([f(a,30),f(a+(-5 if a<160 else 5),78)],3.4,'#6a4a44') for a in(98,236)]; s.area([f(4,54),f(22,56),f(40,74),f(4,84)],'#b9cc80',edge=.7); s.area([f(330,54),f(312,56),f(294,74),f(330,84)],'#b9cc80',edge=.7)
    for a,c in((150,'#c9382a'),(184,'#2a62b0')): b=22; s.line([f(a,b+3),f(a,b-9)],2.8,c); s.area(oval(*f(a,b-13),2.6,2.8),'#eab58c',edge=.6)
    s.line([f(20,96),f(314,96)],1.1,B); [s.line([f(20+i*49,92),f(20+i*49,100)],1.1,B) for i in range(7)]
    s.area([f(20,118),f(206,112),f(206,128),f(20,134)],'#dcb68c',edge=1,edge_colour=B); [s.line([f(20+i*7.4,118-i*.24),f(20+i*7.4,134-i*.24)],.8,'#8a5a42') for i in range(26)]; s.area([f(238,134),f(248,122),f(300,122),f(310,134)],'#dcb68c',edge=1,edge_colour=B); [s.line([f(a,122),f(a+c,104)],1.7,B) for a,c in((248,-5),(300,5))]; s.line([f(236,104),f(312,104)],.9,'#c9382a'); s.line([f(243,102),f(243,106)],1.2,'#c9382a')
def bergen_(s,v,x,y,w,h):
    """the three things to have ready: a harbour, a drawing, a question for each of the three"""
    k=w/354
    for i,(a,t,c) in enumerate(((0,-4,'#fdf6e4'),(118,2,'#eef5f3'),(236,-2,'#fff0cc'))):
        X,Y,W,H=x+(a+3)*k,y+(10 if i!=1 else 4)*k,112*k,150*k*(h/184 if h<184*k else 1); H=min(H,h-14); q=sheet(s,v,X,Y,W,H,t,c); f=lambda u,z,q=q:at(q,u,z)
        s.words(str(i+1),B9,21*k,*f(.09,.17),'#b5402a')
        if i==0: p=Pen(s,X+9*k,Y+H*.36,W-18*k,H*.5); d_bergen(p); s.line([f(.1,.86),f(.9,.86)],1.3,'#2f7ab0'); s.area([f(.1,.87),f(.9,.87),f(.9,.94),f(.1,.94)],'#a9d3e2')
        if i==1:
            s.line([f(*z) for z in curve([(.12,.74),(.3,.6),(.55,.66),(.88,.44)],8)],2,'#2f7ab0'); s.line([f(*z) for z in curve([(.12,.84),(.34,.70),(.6,.76),(.88,.56)],8)],2,'#2f7ab0'); [s.area(oval(*f(u,z),g*k,g*k),c_,edge=.9,edge_colour='#3f5f4a') for u,z,g,c_ in((.3,.38,10,'#a9c178'),(.52,.32,8,'#86a878'),(.52,.48,6.5,'#c9a45a'),(.72,.28,9,'#a9c178'),(.76,.82,8,'#86a878'),(.24,.93,5,'#c9a45a'))]; pencil_(s,v,f(1.02,1.04),f(.66,.9),'#d9482f')
        if i==2: [s.words('?',B9,50*k,*f(u,z),c_,align='center') for u,z,c_ in((.26,.66,'#8a3340'),(.54,.84,'#2f5a8a'),(.78,.56,'#3f7a5a'))]
def yard(s,v,x,y,w,h):
    """hopscotch, chalked on the slabs: a schoolyard is what they want from her"""
    k=w/354; r=random.Random(6); f=F(x+w*.5,y+h*.5,-3,k); W='#fffaf0'
    def chalk(P,c=W,w_=4.6): s.line([f(*p) for p in P],w_*k,c,smooth=False,end=w_*k); s.line([f(a+r.uniform(-1,1),b+r.uniform(-1,1)) for a,b in P],1.6*k,'#ffffff',smooth=False)
    S=48; X=-168; C=[]
    for i,n in enumerate((1,1,2,1,2,1)):
        for j in range(n): b=-S/2 if n==1 else (-S if j==0 else 0); C.append((X,b))
        X+=S
    for a,b in C: s.area([f(a+3,b+3),f(a+S-3,b+3),f(a+S-3,b+S-3),f(a+3,b+S-3)],('#f3c4b0','#bfe0ea','#f6e0a0')[len(C)%3 if False else int((a+b*2)/7)%3],strength=.42,rough=.5,soft=2); chalk([(a,b),(a+S,b),(a+S,b+S),(a,b+S),(a,b)])
    for n,(a,b) in enumerate(C): s.words(str(n+1),B9,34*k,*f(a+S/2,b+S*.74),W,align='center')
    P=[(X+44*math.sin(t)*.92,-46*math.cos(t)) for t in np.linspace(0,math.pi,14)]; chalk(P,'#ffd98a'); 
    for i,(a,b,c,t) in enumerate(((30,72,'#ff9a7a',10),(64,70,'#8fd0e6',-20),(-150,-62,'#ffd55a',25))): g=F(*f(a,b),t,k); o=rect_(g,-13,-4.4,13,4.4); shade(s,v,o,4); s.area(o,c,edge=.8); s.line([g(-11,-2),g(10,-2)],1.4,'#ffffff')
    pebble_(s,v,*f(C[2][0]+36,C[2][1]+14),7*k,'slate',3); s.strokes([([f(a,b),f(a+r.uniform(-9,9),b+r.uniform(-4,4))],1.6,W,.3) for a,b in((r.uniform(-168,150),r.uniform(-60,60)) for _ in range(46))])
LARGE={'marsk':marsk,'blau-gruen-partner':bremen,'city-of-vejle':vejle,'stadtgruen-kiel':kiel,'nordhavn-studio':mette,'stadt-luebeck-gruenflaechen':luebeck,'skov-studio':skov,'polder-office':square_,'fjord-falk':bath,'hav-hede':fano,'bolig-nord':aalborg,'gruen-hoch-drei':street,'waterlinie':waal,'alster-plan':alster,'groenn-by':oslo,'broen':broen,'kystnaer':bergen_,'studio-weide':yard}
if __name__=='__main__':
    import sys; from PIL import Image
    px=1.5; s=S(1110,1240,px=px,seed=3,inks=INKS,light=(1,-.35)); s.area(box(0,0,1110,1240),'#a98a70'); 
    for n,(i,g) in enumerate(LARGE.items()):
        x,y=8+(n%3)*370,8+(n//3)*206
        if i in('stadt-luebeck-gruenflaechen','hav-hede'): s.area(box(x-4,y-4,364,200),'#d9a878')
        if i=='studio-weide': s.area(box(x-4,y-4,364,200),'#7a8096')
        v=V2(False,False,1 if n%2 else -1,0,1996); g(s,v,x,y,354,184)
    s.save('/tmp/nora/views/look/large.png'); Image.open('/tmp/nora/views/look/large.png').convert('RGB').save('/tmp/nora/views/look/large.jpg',quality=88)
