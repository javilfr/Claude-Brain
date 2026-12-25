"""The places themselves, one function each: far to near, down to where her ground begins (v.g). Drawn after photographs of exactly that spot."""
from kit import *
from world import panorama
def P(s,pts,x,y,k,c,**q): s.area([(x+u*k,y-w*k) for u,w in pts],c,**q)
def LN(s,pts,x,y,k,w,c,**q): s.line([(x+u*k,y-b*k) for u,b in pts],w,c,smooth=False,**q)
def ripples(s,v,y0,y1,cols,seed=1,n=1.,x0=-10,x1=None,far=.12,keep=None):
    r=random.Random(seed); L=[]; x1=x1 or v.w+10
    for i in range(int((x1-x0)*(y1-y0)/230*n)):
        t=r.random()**.8; y=y0+(y1-y0)*t; k=far+(1-far)*t; w=r.uniform(6,26)*k; x=r.uniform(x0,x1)
        if keep and keep(x,y): continue
        L.append(([(x-w,y),(x-w*.2,y-1.2*k),(x+w,y+.7*k)],.5+1.3*k,r.choice(cols),.3))
    s.strokes(L)
def ranges(s,at,x0,x1,y,cols,lift=1.,eye=3,snow=None):
    """the true mountains of that spot, layer by layer"""
    p=panorama(*at,eye=eye); LL=p.layers(len(cols))
    for (l,m),c in zip(LL,cols):
        q=[tuple(a) for a in np.array(p.place(l,x0,x1,y,lift=lift))[::4]]; s.area(q+[(x1,y+4),(x0,y+4)],c,along=20,rough=.12)
        if snow and m>2000:
            r=random.Random(int(m)); d=0; low=[]
            for n,a in enumerate(q):
                if n%2==0: d=r.uniform(.12,.62)*max(0,y-a[1])*np.clip((y-a[1]-5)/14,0,1)
                low.append((a[0]-d*.25,a[1]+d))
            s.area([(a,b-.6) for a,b in q]+low[::-1],snow,along=62,rough=.3,strength=.92)
            s.strokes([([(a[0],a[1]+(y-a[1])*.25),(a[0]-3,a[1]+(y-a[1])*r.uniform(.5,.8))],r.uniform(.6,1.3),snow,.2) for a in q[::3] if a[1]<y-14])
def within(q,G):
    a,b=G,np.roll(G,-1,0); c=(a[:,1]>q[1])!=(b[:,1]>q[1]); u=a[:,0]+(q[1]-a[:,1])/np.where(b[:,1]==a[:,1],1,b[:,1]-a[:,1])*(b[:,0]-a[:,0]); return bool((c&(q[0]<u)).sum()%2)
def flat_trees(s,x0,x1,y,h,seed,c='#6a4a50',step=9):
    r=random.Random(seed); x=x0
    while x<x1: a=h*r.uniform(.45,1); s.area(curve([(x-a*.8,y+1),(x-a*.7,y-a*.5),(x-a*.1,y-a),(x+a*.6,y-a*.6),(x+a*.8,y+1)],5),mix(c,'#b07a5a',r.random()*.4),rough=.45,along=88,strength=.9); x+=step*r.uniform(.6,1.8)
def limb(s,x,y,a,l,w,c,r,lit='#e9b98a',d=0):
    """a bare branch: bends, forks, thins"""
    p=[(x,y)]; b=a
    for i in range(4): b+=r.uniform(-.22,.22); p.append((p[-1][0]+l/4*math.cos(b),p[-1][1]+l/4*math.sin(b)))
    s.line(p,w,c,end=.6); 
    if w>1.8: s.line([(u,q-w*.28) for u,q in p],w*.28,lit,end=.4)
    if w<.55 or d>6: return
    for i in range(1,5):
        if r.random()<.85: limb(s,*p[i],b+r.choice((-1,1))*r.uniform(.35,.95),l*r.uniform(.45,.72),w*r.uniform(.42,.62),c,r,lit,d+1)
# ------------------------------------------------------------ Ribe: Kammerslusen
def lock(s,x,y,k):
    """from the river side: both bridges up, iron gates, the keeper's white cabin on its granite pillar; 100 units = 18 m or so"""
    I='#27304c'; r=random.Random(2)
    P(s,[(-170,0),(-170,36),(-150,42),(-60,43),(-60,0)],x,y,k,'#8a8a44',along=20); P(s,[(110,0),(110,44),(170,42),(250,34),(250,0)],x,y,k,'#a08f48',along=160)
    P(s,[(-64,0),(-64,48),(-36,50),(-36,0)],x,y,k,'#9a7f74',along=0); 
    for b in range(6,48,8): LN(s,[(-64,b),(-36,b+.6)],x,y,k,.7,'#5d4a55')
    P(s,[(-48,0),(-48,54),(-31,54),(-31,0)],x,y,k,I)
    for a in(-44,-39,-34): LN(s,[(a,2),(a,52)],x,y,k,.8,'#6f86a8')
    P(s,[(30,0),(30,53),(62,53),(62,0)],x,y,k,I)
    for a in range(34,62,5): LN(s,[(a,2),(a,51)],x,y,k,.8,'#6f86a8')
    for b in(14,30,44): LN(s,[(30,b),(62,b)],x,y,k,.8,'#6f86a8')
    P(s,[(60,0),(60,46),(96,46),(96,0)],x,y,k,'#a08478',along=0); P(s,[(84,0),(84,46),(96,46),(96,0)],x,y,k,'#e0a077',along=0)
    for b in range(6,46,7): LN(s,[(60,b),(96,b)],x,y,k,.7,'#5d4a55')
    P(s,[(70,8),(70,26),(82,26),(82,8)],x,y,k,'#f1e9dc')
    for a,b in((-34,50),(66,50)): pass
    LN(s,[(-36,51),(66,51)],x,y,k,1.6,I); LN(s,[(-36,60),(66,60)],x,y,k,1.4,I)
    for i in range(12): a=-36+i*8.5; LN(s,[(a,51),(a+8.5,60)] if i%2 else [(a,60),(a+8.5,51)],x,y,k,.8,I)
    P(s,[(60,46),(60,50),(98,50),(98,46)],x,y,k,'#4a4658'); P(s,[(60,50),(58,72),(98,72),(96,50)],x,y,k,'#fbf2e2',edge=.5); P(s,[(86,50),(86,72),(98,72),(96,50)],x,y,k,'#ffc98a')
    P(s,[(60,58),(59.5,69),(85,69),(85,58)],x,y,k,'#ffd061'); 
    for a in(67,75): LN(s,[(a,58),(a,69)],x,y,k,1,'#fbf2e2')
    P(s,[(55,72),(55,76),(101,76),(101,72)],x,y,k,'#3a4460'); LN(s,[(56,76.6),(100,76.6)],x,y,k,1.1,FROST); LN(s,[(90,76),(90,96)],x,y,k,.8,I)
    for (a,b),(c,d),w in(((-78,16),(-20,122),17),((132,24),(78,116),17)):      # the two leaves, lattice against the sky
        u=np.array((c-a,d-b),float); L=np.hypot(*u); u/=L; n=np.array((u[1],-u[0]))*(1 if c>a else -1); q=lambda t,m:(a+u[0]*t*L+n[0]*m,b+u[1]*t*L+n[1]*m)
        s.area([(x+p_[0]*k,y-p_[1]*k) for p_ in(q(0,w*.55),q(1,w*.55),q(1,w),q(0,w))],I)
        s.area([(x+p_[0]*k,y-p_[1]*k) for p_ in(q(.02,w*.86),q(1,w*.86),q(1,w),q(.02,w))],'#e08a5a' if c>a else '#5a7396')
        LN(s,[q(0,0),q(1,0)],x,y,k,2.4*k,I); LN(s,[q(0,w*.5),q(1,w*.5)],x,y,k,1.4*k,I)
        for i in range(9): LN(s,[q(i/9,0),q((i+1)/9,w*.55)],x,y,k,1.2*k,I); LN(s,[q((i+1)/9,0),q((i+1)/9,w*.55)],x,y,k,1*k,I)
        LN(s,[q(.02,0),q(1,0)],x,y,k,.8,FROST)
    for a,b in((-170,-78),(130,250)):       # railings of the quay
        for h in(17,27): LN(s,[(a,h+(2 if a<0 else 6)),(b,h)],x,y,k,1.2,I)
        n=int((b-a)/14)
        for i in range(n+1): u=lerp(a,b,i/n); LN(s,[(u,4),(u,28)],x,y,k,1.1,I)
def marsk(s,v,j):
    hz=v(446,346); X,Y,k=v((214,486,.92),(930,392,1.05))
    heaven(s,v,hz,'#1f4f8e','#5fa6cc','#f9d48a','#f57a35',v((330,430),(1180,340)),('#f0693f','#f58a52','#fbb24a','#e7b49a'),5)
    s.area(oval(*v((262,440),(1010,341)),15,15),'#ffdf7a',soft=2.4); 
    s.area(box(0,hz-1,v.w,60),'#e79a5a',along=0); s.area(box(0,hz-2.2,v.w,4),'#8a5a50',rough=.3)
    if v.desk:
        s.area([(-5,Y+2),(-5,Y-34),(300,Y-41),(620,Y-43),(X-150*k,Y-40),(X-150*k,Y+2)],'#7f8446',along=4); s.area([(X+160*k,Y+2),(X+160*k,Y-38),(1445,Y-30),(1445,Y+2)],'#a08f48',along=4)
        fringe(s,[(x,Y-37-4*math.sin(x/200),.35) for x in range(0,760,7)],16,('#b9a050','#5f6f3a',FROST),3); fringe(s,[(x,Y-28+20*0,.4) for x in range(1100,1440,7)],16,('#d9b060','#5f6f3a',FROST),4)
        r=random.Random(4)
        for x in(400,428,452,520,560,590,655,700): sheep(s,x+r.uniform(-6,6),Y-24+r.uniform(-8,10),r.uniform(7,9.5),r.random()<.5)
    lock(s,X,Y,k)
    for a,b in(v(((14,-22),(40,-16),(352,-20),(376,-14)),())): sheep(s,a,Y+b-6,5.5,a<100)
    s.area(box(-5,Y-4,v.w+10,7),'#8d7466',along=0,edge=.4); s.line([(-5,Y-3.6),(v.w+5,Y-3.4)],1.2,FROST); s.area(box(X-31*k,Y-9,61*k,14),'#eea05e')
    s.mirror(Y+2,v.g+24,tint='#4f9ccc',still=.7)
    s.area(box(-5,Y+6,v.w+10,v.g-Y),'#3f8cc0',soft=6,strength=.35,over=True); s.area(oval(X,Y+16,v(70,110),9),'#f0a060',soft=5,strength=.5)
    s.area(box(-5,Y+v(66,34),v.w+10,v.g-Y),'#1f4c80',soft=16,strength=.8,over=True); ripples(s,v,Y+8,v.g+10,('#ffcf8a','#f0935a','#9fd0e2','#2b5f96','#24507f'),3,.75,keep=lambda x,y:x<v(215,250) and y>v(566,410) and y<v(622,466))
    boat(s,*v((58,506,34),(610,416,44)))
    stand(s,v,j)
    ED=lambda x:7*math.sin(x/47)+4*math.sin(x/17)
    turf(s,v,v.g+2,ED,('#5d7a3a','#8a7a3a'),('#8fae4c','#5c7f38','#c9a850','#4a6436','#d8c06a','#7a9a44','#a9743a'),3,.33)
    fringe(s,[(x,v.g+8+ED(x),1) for x in range(0,v.w,6)],30,('#c98a42','#e9c47c','#8a4f2c','#7f9a44',FROST),6)
    if v.desk: feather(s,1060,520)
def sheep(s,x,y,a,left):
    d=-1 if left else 1; s.line([(x-a*.5,y),(x-a*.5,y+a*.75)],1.2,DARK); s.line([(x+a*.5,y),(x+a*.5,y+a*.75)],1.2,DARK); s.area(curve([(x-a,y),(x-a*.8,y-a*.65),(x,y-a*.85),(x+a*.85,y-a*.6),(x+a,y+.1*a),(x,y+a*.4),(x-a,y)],5),'#f6ead2',rough=.2); s.area(curve([(x-a*.8,y+.2*a),(x,y+a*.4),(x+a*.9,y+.1*a),(x+a*.3,y),(x-a*.8,y+.2*a)],5),'#a89aa8'); s.area(oval(x+d*a*1.15,y+(.35 if left else -.35)*a,a*.38,a*.28),'#3a3242')
def boat(s,x,y,w):
    s.area(curve([(x-w*.5,y-w*.2),(x-w*.42,y),(x+w*.36,y),(x+w*.56,y-w*.26),(x+w*.1,y-w*.19),(x-w*.5,y-w*.2)],5),'#c9432f',edge=.6); s.area([(x-w*.22,y-w*.19),(x-w*.2,y-w*.46),(x+w*.12,y-w*.46),(x+w*.17,y-w*.2)],'#fbf2e2',edge=.6); s.area(box(x-w*.14,y-w*.4,w*.2,w*.12),'#ffd061'); s.line([(x-w*.04,y-w*.46),(x-w*.04,y-w*.95)],1,DARK); back(s,x,y+1,w*.8,w*.3,'#5a2f46',4)
def feather(s,x,y): 
    s.area(curve([(x,y),(x+12,y-15),(x+30,y-26),(x+27,y-12),(x+12,y-1),(x,y)],6),'#f8f2ea',edge=.5); s.area(curve([(x+15,y-15),(x+30,y-26),(x+27,y-12),(x+18,y-5),(x+15,y-15)],5),'#2f3550'); s.line([(x-5,y+5),(x+14,y-9),(x+29,y-25)],1,'#c98a5a')
def own_marsk(s,v,j,x,y,w,h):
    """a lapwing's feather and the head of her auger with a core of blue clay"""
    feather(s,x+12,y+34); a,b=x+30,y+h-10; s.area([(a-3,b-4),(a+58,b-44),(a+62,b-38),(a+2,b+4)],'#27305e',strength=.5,over=True)
    s.area([(a,b-6),(a+58,b-48),(a+63,b-41),(a+4,b+1)],'#8fa3b8',edge=.8); s.area([(a+5,b-7),(a+52,b-41),(a+55,b-38),(a+8,b-3)],'#5a4a48'); s.area([(a+5,b-7),(a+24,b-21),(a+27,b-17),(a+8,b-3)],'#4a7a8a'); s.line([(a+58,b-45),(a+74,b-57)],4,'#8fa3b8'); s.line([(a+66,b-68),(a+83,b-47)],5.5,'#b9743a')
# ------------------------------------------------------------ Bremen: Blockland
def hall(s,x,y,k):
    """a Low Saxon hall house on the dyke: brick gable with its big green door, timber frame, the wide low roof"""
    P(s,[(20,0),(20,16),(96,16),(96,0)],x,y,k,'#b5533a',along=0); P(s,[(16,14),(6,46),(84,46),(102,14)],x,y,k,'#8f4a3c',along=70); P(s,[(16,14),(14,20),(101,18),(102,14)],x,y,k,'#5a3444'); 
    P(s,[(-20,0),(-20,16),(-8,33),(0,46),(8,33),(20,16),(20,0)],x,y,k,'#d97a4c',along=0); 
    for a in(-14,14): LN(s,[(a,0),(a,22)],x,y,k,1.1,'#5a3a3c')
    for b in(16,26,34): LN(s,[(-20+(b-16)*.72,b),(20-(b-16)*.72,b)],x,y,k,1.1,'#5a3a3c')
    P(s,[(-7,0),(-7,13),(0,16.5),(7,13),(7,0)],x,y,k,'#2f7a5a',edge=.5); LN(s,[(0,0),(0,16)],x,y,k,.8,'#fdf3da')
    for a in(-14.5,10): P(s,[(a,5),(a,11),(a+4.5,11),(a+4.5,5)],x,y,k,'#fdf3da')
    for a in(-3,-9,3): P(s,[(a+.5,20),(a+.5,24),(a+3.5,24),(a+3.5,20)],x,y,k,'#fdf3da')
    LN(s,[(-23,13),(0,48),(23,13)],x,y,k,2,'#fdf3da'); LN(s,[(-3,46),(3,52)],x,y,k,1.3,'#fdf3da'); LN(s,[(3,46),(-3,52)],x,y,k,1.3,'#fdf3da')
    for a in(30,46,62,78): P(s,[(a,5),(a,12),(a+7,12),(a+7,5)],x,y,k,'#fdf3da'); P(s,[(a+1,6),(a+1,11),(a+6,11),(a+6,6)],x,y,k,'#3a4a68')
    P(s,[(60,44),(60,54),(67,54),(67,44)],x,y,k,'#a5412c'); LN(s,[(8,46),(84,46)],x,y,k,1.4,FROST)
def pollard(s,x,y,h,seed,sun=1):
    """a pollarded willow: a thick cracked bole, its fist, and a crown of straight orange rods"""
    r=random.Random(seed); w=h*.13; t=y-h*.44; lean=r.uniform(-.1,.1)*h
    L=[]
    for i in range(int(26+h*.25)):
        a=-math.pi/2+r.uniform(-1.05,1.05); l=h*r.uniform(.36,.6)*(1-.25*abs(a+math.pi/2)); u=x+lean+r.uniform(-w*.8,w*.8); L.append(([(u,t-h*.03),(u+l*.45*math.cos(a),t+l*.55*math.sin(a)),(u+l*.85*math.cos(a),t+l*math.sin(a))],h*.011+.35,r.choice(('#d9793a','#b5532f','#f0a552','#8a3f34')),.3))
    s.strokes(L)
    s.area(curve([(x-w*.85,y+1),(x-w*.55,y-h*.12),(x+lean-w*.6,t+h*.08),(x+lean-w*1.05,t+h*.0),(x+lean-w*.5,t-h*.06),(x+lean+w*.6,t-h*.055),(x+lean+w*1.05,t+h*.01),(x+lean+w*.65,t+h*.1),(x+w*.55,y-h*.12),(x+w*.9,y+1)],6),'#6d4a48',along=86,edge=.6 if h>60 else 0)
    s.area(curve([(x+sun*w*.1,y),(x+sun*w*.15,y-h*.2),(x+lean+sun*w*.25,t),(x+lean+sun*w*.85,t+h*.01),(x+lean+sun*w*.55,t+h*.1),(x+sun*w*.5,y-h*.12),(x+sun*w*.8,y)],5),'#e0a070',along=86,rough=.3)
    if h>60:
        for i in range(8): u=x+r.uniform(-w*.5,w*.4); a=y-h*r.uniform(.04,.3); s.line([(u,a),(u+r.uniform(-2,2),a-h*.05),(u+1,a-h*.1)],1,'#33263a',end=.3)
    s.line([(x+lean-w*.7,t-h*.05),(x+lean+w*.6,t-h*.055)],1.4,FROST)
def goose(s,x,y,a,d=1,feed=False):
    s.area(curve([(x-d*a,y-a*.55),(x-d*a*.3,y-a*.85),(x+d*a*.55,y-a*.6),(x+d*a*.5,y-a*.25),(x-d*a*.3,y-a*.18),(x-d*a,y-a*.55)],5),'#8a7068'); s.area(curve([(x-d*a*.5,y-a*.3),(x+d*a*.4,y-a*.35),(x+d*a*.2,y-a*.15),(x-d*a*.5,y-a*.3)],4),'#f3e6d0')
    s.line([(x-d*a*.2,y-a*.2),(x-d*a*.2,y)],1,'#d9793a')
    if feed: s.line([(x+d*a*.5,y-a*.6),(x+d*a*.9,y-a*.35),(x+d*a*1.05,y-a*.05)],a*.2,'#4a3a44')
    else: s.line([(x+d*a*.45,y-a*.6),(x+d*a*.62,y-a*1.1),(x+d*a*.72,y-a*1.25)],a*.2,'#4a3a44'); s.area(oval(x+d*a*.82,y-a*1.27,a*.2,a*.13),'#3a2f3c')
def blockland(s,v,j):
    hz=v(384,322); sn=v((300,372),(1090,310))
    heaven(s,v,hz,'#1d5798','#6ab0d8','#f3e2b4','#ffc27a',sn,('#ffe9c0','#f7c79a','#e9b0a0'),12)
    flat_trees(s,-5,v.w+10,hz+2,v(13,15),3,'#7a6a86',v(11,12)); 
    s.area([(-5,hz+13),(-5,hz-1),(v.w*.4,hz-3),(v.w+5,hz-2),(v.w+5,hz+14)],'#8a9a4a',along=2)     # the dyke of the Wümme
    hx,hy,hk=v((268,384,.66),(1020,322,1.0)); s.area([(hx-60*hk,hz+2),(hx-30*hk,hy-2),(hx+110*hk,hy-2),(hx+150*hk,hz+2)],'#9aa650'); hall(s,hx,hy-1,hk); r=random.Random(3)
    for x,h in v(((226,44),(250,34),(346,50),(372,40)),((930,60),(965,46),(1140,66),(1180,50),(250,40),(300,34),(1330,36))): s.tree('bare',x,hz,h)
    if v.desk: hall(s,230,hz-1,.55)
    # meadows, the straight ditch, both banks of reed
    s.area(box(-5,hz+8,v.w+10,v.g-hz+20),lambda x,y:mix('#a9b456','#6f8a3c',np.clip((y-hz)/v(230,150)+.2*np.sin(x/40+y/11),0,1)),along=2,length=24)
    fringe(s,[(r.uniform(0,v.w),hz+12+(v.g-hz)*q,.25+.9*q) for q in sorted(r.random()**1.3 for _ in range(v(210,700)))],15,('#c9c05a','#5f7f36','#8fa844',FROST,FROST),3,6)
    vx=v(150,430); DL=lambda t:lerp(vx-2,v(-60,-520),t**1.1); DR=lambda t:lerp(vx+3,v(420,800),t**1.12); Yt=lambda t:hz+9+(v.g+20-hz-9)*t**1.5 if False else hz+9+(v.g+24-hz-9)*t
    T_=np.linspace(0,1,24); W=[(DL(t),Yt(t)) for t in T_]+[(DR(t),Yt(t)) for t in T_[::-1]]
    s.area([(a+(-3 if i<24 else 3),b-2) for i,(a,b) in enumerate(W)],'#5f4030',rough=.3)
    s.area(W,lambda x,y:mix(mix('#ffdca0','#7fbbdc',np.clip((y-hz)/v(90,60),0,1)),'#1f5288',np.clip((y-hz-v(90,50))/v(120,80),0,1)),along=0,length=30,rough=.03)
    # willows by the ditch, given back by it
    for x,t,h in v(((112,.16,44),(84,.30,70),(26,.55,128)),((500,.12,46),(556,.24,72),(640,.42,112),(800,.80,196))):
        y=Yt(t); s.area([(x-3,y+1),(x+4,y+1),(x-h*.9,y+h*.16),(x-h*1.05,y+h*.12)],'#3a5a34',strength=.5,over=True,soft=1); pollard(s,x,y,h,int(x)+3); 
        if v.desk: back(s,x+h*.32*v(1,-1.1),y+h*.12,h*.12,h*.4,'#4a3a50',int(x))
    ripples(s,v,hz+24,v.g+10,('#d6ebf0','#9fcde2','#2a5f96','#f6d59a'),5,.4,x0=v(60,20),x1=v(300,700),keep=lambda x,y:(y<hz+60 and abs(x-vx)>30) or (x<v(215,250) and y>v(566,410)))
    REED=('#c9793a','#e9a552','#a3552f','#f3cf86','#d98c3f','#7a432c',FROST)
    fringe(s,[(DR(t)+6*t+u*r.random()*t,Yt(t)+2,.12+1.0*t) for t in np.linspace(.03,.86,v(80,150)) for u in(4,26,60)],v(50,44),REED,8,6,1.6)
    fringe(s,[(DL(t)-4*t-r.uniform(0,10)*t,Yt(t)+2,.12+.8*t) for t in np.linspace(.03,.8,v(40,90))],v(30,30),REED,9,5)
    for i in range(v(9,22)): x,q=r.uniform(*v((236,384),(860,1430))),r.random(); goose(s,x,hz+22+q*v(34,60),v(6,8)+q*5,r.choice((1,-1)),r.random()<.6)
    skein(s,*v((60,300),(760,226)))
    stand(s,v,j)
    boards(s,v,v.g,('#b98058','#a8714f','#c69468','#9c6b50','#ad7d5c'),4,nails=v((14,),(18,700)))
def own_bremen(s,v,j,x,y,w,h):
    """a rain garden on the back of an envelope? no: a sedge in its pot, the plant that stands wet and dry"""
    a,b=x+w*.5,y+h-6; cast(s,v,oval(a-v.sun*16,b-2,24,8),0,0,.5); r=random.Random(3); L=[]
    for i in range(70): t=r.uniform(-1.15,1.15); l=r.uniform(34,62); L.append(([(a+t*9,b-26),(a+t*24,b-26-l*.75),(a+t*l*.8,b-26-l*(1-.55*abs(t)))],1.7,r.choice(('#4f8a44','#8fb04a','#c9a850','#2f6a40',FROST)),.25))
    s.strokes(L); s.area([(a-17,b-28),(a+17,b-28),(a+13,b),(a-13,b)],'#cf6a3c',along=0,edge=.8); s.area([(a+5,b-27),(a+17,b-27),(a+13,b),(a+5,b)],'#f0a06a'); s.area(box(a-19,b-32,38,8),'#dd7a46',edge=.8)
# ------------------------------------------------------------ Luebeck: Brodtener Steilufer
def brodten(s,v,j):
    hz=v(372,318); r=random.Random(5); v.narrow=v(236,600); sn=v((96,344),(420,288))
    heaven(s,v,hz,'#1c559c','#63acd6','#fbdc9a','#ff9a4a',sn,('#ff9f5a','#f9c27a','#f08a60','#fbe0b0'),21); s.area(oval(sn[0],sn[1],v(13,15)),'#fff0a0',soft=2)
    gx=sn[0]; sea=lambda x,y:mix(mix('#4f9cc8','#1f5a94',np.clip((y-hz)/v(150,120),0,1)),'#ffc070',np.clip(1-np.abs(x-gx)/(12+(y-hz)*.42),0,1)*(.15 if s.night else .75))
    s.area(box(-5,hz-1,v.w+10,v.g-hz+30),sea,along=0,length=30,rough=.04)
    s.area([(0,hz),(0,hz-3),(v.w*.16,hz-5),(v.w*.3,hz-2),(v.w*.34,hz)],'#6a7a9c')                                  # Travemünde and Mecklenburg over the bay
    ripples(s,v,hz+3,v.g+10,('#ffe2a0','#8fcbe0','#2a6aa4','#17457c','#cfe9ee'),7,1.1,keep=lambda x,y:x<v(215,250) and v(562,406)<y<v(622,466))
    r2=random.Random(8); s.strokes([([(gx+r2.gauss(0,3+(y-hz)*.17)-w,y),(gx+r2.gauss(0,2)+w,y+.6)] if False else [(q-w,y),(q+w,y+.5)],1.5,'#fff3c0',.4) for y in np.linspace(hz+2,v.g-60,v(60,60)) for w in(3+(y-hz)*.05,) for q in(gx+r2.gauss(0,3+(y-hz)*.17),)])
    # the shore: from far left of the cliff to her feet
    far=v(196,700); Y0=hz+5; SH=lambda y:v(np.interp(y,[Y0,hz+30,hz+80,hz+140,hz+215,v.g+40],[far,214,226,250,236,-20]),np.interp(y,[Y0,hz+25,hz+60,hz+110,v.g,v.g+40],[far,740,770,760,600,-20]))
    ys=np.linspace(Y0,v.g+36,40); e=[(float(SH(y))+3*math.sin(y/9),float(y)) for y in ys]
    s.area([(a-v(7,12)*((b-hz)/200+.2),b+1) for a,b in e]+[(v.w+5,v.g+40),(v.w+5,Y0)],'#f3efe0',rough=.35); s.area(e+[(v.w+5,v.g+40),(v.w+5,Y0)],lambda x,y:mix('#dca06c','#c98f66',np.clip((y-hz)/200+.3*np.sin(y/11+x/60),0,1)),along=6,length=22)
    s.area([(a+1,b) for a,b in e]+[(a+4+(b-hz)*.09,b) for a,b in e[::-1]],'#8a6a68',rough=.3,strength=.7)
    # the cliff: marl and clay, furrowed, its lip of turf, beeches above
    top=v([(far+4,hz-4),(222,hz-22),(252,hz-52),(286,hz-86),(326,hz-116),(395,hz-150)],[(far+4,hz-4),(780,hz-26),(880,hz-62),(1010,hz-98),(1180,hz-128),(1445,hz-150)])
    foot=v([(395,hz+118),(330,hz+66),(280,hz+38),(240,hz+17),(far+4,hz+5)],[(1445,hz+118),(1240,hz+80),(1040,hz+48),(850,hz+22),(far+4,hz+5)])
    tp=[tuple(q) for q in curve(top,10)]; ft=[tuple(q) for q in curve(foot,10)][::-1]
    for i in range(v(16,34)):                       # beeches, small far, large near
        t=(i/v(15,33))**1.0; x,y=tp[int(t*(len(tp)-1))]; h=v(14,20)+t*v(112,120)*r.uniform(.75,1.05); q=random.Random(i); limb(s,x+r.uniform(-4,8),y+3,-math.pi/2+q.uniform(-.16,.05),h*.62,h*.05+.4,'#4a3444',q)
    s.area(tp+ft[::-1],'#b9713f',along=70,rough=.2)
    n=min(len(tp),len(ft)); 
    for i in range(v(34,80)):
        t=r.random(); a=tp[int(t*(n-1))]; b=ft[int(t*(n-1))]; w=(b[1]-a[1])*r.uniform(.05,.13)+1; u,d=sorted((r.uniform(0,.4),r.uniform(.55,1.02))); m=lambda q,o:(lerp(a[0],b[0],q)+o,lerp(a[1],b[1],q))
        s.area(curve([m(u,-w*.2),m((u+d)/2,-w),m(d,-w*1.4),m(d,w*1.4),m((u+d)/2,w*.6),m(u,w*.2)],4),r.choice(('#efb274','#d98f55','#8a4a3a','#7a4448','#f6cd92','#a9623c')),along=78,rough=.3)
    s.area([(x,y-2) for x,y in tp]+[(x+1,y+4+(i/len(tp))*9*(1+.6*math.sin(i*1.7))) for i,(x,y) in list(enumerate(tp))[::-1]],'#5f7a38',rough=.35); fringe(s,[(x,y+1,.15+.5*i/len(tp)) for i,(x,y) in enumerate(tp)],16,('#a8b04a','#d9b060','#5f7f36',FROST),5,8)
    fringe(s,[(x+4,y+6,.2+.55*i/len(tp)) for i,(x,y) in enumerate(tp)],-15,('#4a3038','#6a4038'),6,4)
    # boulders the cliff let go, in the wash
    for x,y,a in v(((262,hz+50,6),(300,hz+72,9),(226,hz+66,5),(352,hz+112,15),(262,hz+118,9),(318,hz+150,13),(238,hz+176,10)),((820,hz+44,8),(960,hz+70,14),(900,hz+92,10),(1110,hz+104,20),(760,hz+86,9),(1240,hz+124,17),(720,hz+130,12),(1000,hz+136,15))):
        s.area([(x-a*.7,y+a*.3),(x+a*.7,y+a*.45),(x+a*3,y+a*.95),(x+a*2.4,y+a*.55)],'#4a3a60',strength=.6,over=True,soft=1); s.stone(r.choice(('granite','gneiss','slate')),x,y,a,a*.7,r.uniform(-20,20),seed=int(x),shadow=False); s.line([(x-a*.7,y-a*.35),(x,y-a*.62)],1.3,'#fff0c4',end=.4)
    # a beech that came down last winter, lying towards the sea
    x,y=v((392,hz+158),(1330,hz+96)); limb(s,x,y,math.pi+.10,v(124,300),v(8,13),'#5a3f48',random.Random(12))
    stand(s,v,j,dry=False)
    sandy(s,v,v.g-v(16,10),lambda x:v(14,10)-v(22,14)*x/v.w+4*math.sin(x/37),('#d9a878','#c68f66','#f0cd9c','#a8745a'),7,1.0)
def own_luebeck(s,v,j,x,y,w,h):
    """forms, forms, forms: three of them on her clip"""
    for i,(t,c) in enumerate(((7,'#f6dcd2'),(-4,'#dfeae6'),(1.5,'#fff8e8'))):
        a,b,c_,d=x+16+i*2,y+3+i*2,w*.62,h*.94; q=turned(a,b,c_,d,t); cast(s,v,q,3,3); s.area(q,c,edge=.6,edge_colour='#8a8088')
    a,b=x+20,y+7; m=w*.62
    s.area(box(a+m*.12,b+9,m*.34,4),'#4a5068')
    for i in range(8): s.line([(a+m*(.12 if i%2 else .2),b+20+i*7.6),(a+m*(.88 if i%3 else .6),b+20.4+i*7.6)],.9,'#8a93a8')
    for i in range(0,8,2): s.line([(a+m*.1,b+17.4+i*7.6),(a+m*.17,b+17.4+i*7.6),(a+m*.17,b+22.4+i*7.6),(a+m*.1,b+22.4+i*7.6),(a+m*.1,b+17.4+i*7.6)],.9,'#c9432f',smooth=False)
    s.line([(a+m*.1,b+19),(a+m*.13,b+22),(a+m*.2,b+14)],1.6,'#23568f',smooth=False); s.area([(a+m*.34,b-7),(a+m*.68,b-7),(a+m*.72,b+4),(a+m*.3,b+4)],'#4f6488',edge=.7); s.line([(a+m*.36,b-5),(a+m*.66,b-5)],1.2,'#dfe8f0')
# ------------------------------------------------------------ Bergen: from Floeyen
def roofs(s,pts,seed,k0,k1,y0,y1,night=.55):
    """a wooden town seen from above, far to near: gable, snow on the roof, a window lit here and there"""
    r=random.Random(seed)
    for x,y in sorted(pts,key=lambda p:p[1]):
        k=lerp(k0,k1,np.clip((y-y0)/(y1-y0),0,1)); w=k*r.uniform(.8,1.35); h=k*r.uniform(.7,1.2); c=r.choice(('#f1e3cc','#c84a34','#e9b14e','#8f3a34','#f6efe0','#d9824c','#7f9ab8','#eadcc0','#a8443a'))
        d=.55*w*r.choice((1,-1)); s.area([(x,y),(x,y-h),(x+w*.5,y-h-w*.42),(x+w,y-h),(x+w,y)],c); a,b=((x+w*.5,y-h-w*.42),(x+w,y-h)) if d>0 else ((x+w*.5,y-h-w*.42),(x,y-h))
        s.area([b,(b[0]+d,b[1]),(b[0]+d,y),(b[0],y)],tone(c,-.35)); s.area([a,b,(b[0]+d,b[1]-.3),(a[0]+d,a[1]-.3)],r.choice(('#dfeaf4','#b9d0e6','#eef4f6')))
        if k>4:
            for i in range(2):
                for m in(.25,.65): 
                    s.area(box(x+w*(.18+.42*i),y-h*m-k*.12,w*.2,k*.22),'#ffcf5a' if r.random()<night else '#33456a')
        elif r.random()<night: s.area(box(x+w*.35,y-h*.6,max(1.1,w*.3),max(1.1,h*.35)),'#ffcf5a')
def funicular(s,x,y,k):
    """the red car of the Floeibanen on its rail, stepped as the hill is steep"""
    for d in(0,13): s.line([(x-70*k,y+34*k+d*k),(x+92*k,y-46*k+d*k)],2.2*k,'#3a3048'); 
    for i in range(11): a=-64+i*15; s.line([((x+(a-3)*k),y+(34-(a+70)*.494-1)*k),(x+(a+4)*k,y+(34-(a+70)*.494+16)*k)],1.6*k,'#8a6a60',smooth=False)
    q=lambda a,b:(x+a*k,y-(b+a*.494)*k)
    s.area([q(-38,4),q(-40,30),q(-34,38),q(36,38),q(40,31),q(40,4)],'#c42a2a',along=-26,edge=1); s.area([q(-38,4),q(-38,11),q(40,11),q(40,4)],'#7a2438',along=-26); s.area([q(-34,38),q(36,38),q(33,42),q(-31,42)],'#eaf2f6')
    for i in range(4): a=-32+i*17.5; s.area([q(a,16),q(a,33),q(a+14,33),q(a+14,16)],'#ffd061',edge=.8); s.area(oval(*q(a+5+i%2*4,20),3*k,3.6*k),'#4a3040'); s.area(oval(*q(a+5+i%2*4,25.5),2*k,2.3*k),'#d9a07c')
    s.line([q(-36,12.5),q(38,12.5)],1.4*k,'#ffb08a')
def bergen(s,v,j):
    hz=v(352,316); r=random.Random(4); y1=v.g
    heaven(s,v,hz,'#17386f','#3f79b4','#f6c49a','#ff8f5a',v((40,344),(260,306)),('#f07a5a','#f9b27a','#c98aa0','#ffd9a0'),31)
    ranges(s,(60.3945,5.3440,186,v(236,262)),-4,v.w+4,hz+6,('#6f86ba','#4f6aa4','#3f5a94'),lift=v(2.7,2.0),eye=5,snow='#dbe6f2')
    # the sea between the islands, Puddefjord, Vaagen
    s.area(box(-5,hz,v.w+10,y1-hz+30),lambda x,y:mix('#f3a888','#2a5f9a',np.clip((y-hz-6)/v(62,46),0,1)),along=0,length=28)
    U=v(1,3.35); X=lambda a:v(a,a*3.35+60); D=v(1,.74); Y=lambda b:hz+b*D
    land=lambda pts,c,**q:(s.area([(p[0],p[1]+v(3,3.4)) for p in curve([(X(a),Y(b)) for a,b in pts],7)],'#1f2f5c'),s.area([tuple(p) for p in curve([(X(a),Y(b)) for a,b in pts],7)],c,**q))
    land([(-90,12),(-20,8),(60,9),(150,14),(170,20),(120,26),(20,34),(-90,42)],'#b3c3e0',along=8)               # Laksevaag
    land([(-90,64),(0,54),(80,46),(160,40),(236,38),(262,44),(230,54),(170,70),(120,92),(60,118),(-90,140)],'#bfd0ea',along=8)   # Nordnes and Sydnes
    land([(-90,150),(40,128),(92,128),(130,140),(170,126),(236,98),(300,80),(420,66),(480,70),(480,300),(-90,300)],'#c3d5ec',along=8) # Bryggen side, the near town
    pts=[]
    def fill(poly_,n,step):
        G=np.array([(X(a),Y(b)) for a,b in curve(poly_,5)]); xs=[a for a,b in poly_]; ys=[b for a,b in poly_]; out=[]
        for _ in range(n*30):
            q=(X(r.uniform(min(xs),max(xs))),Y(r.uniform(min(ys),max(ys))))
            if len(out)<n and within(q,G) and all(abs(q[0]-o[0])>step(q[1]) or abs(q[1]-o[1])>step(q[1])*.55 for o in out): out.append(q)
        return out
    st=lambda y:1.5+(y-hz)/v(22,15)
    roofs(s,fill([(-60,17),(60,14),(150,17),(110,24),(-60,36)],v(46,170),lambda y:v(5,6)),1,v(3,4),v(4,5),hz,hz+40)
    roofs(s,fill([(-60,66),(80,51),(170,44),(236,42),(200,58),(110,90),(-60,130)],v(190,620),st),2,v(4,5),v(9,12),Y(40),Y(125))
    roofs(s,[(X(250+i*13.5) if not v.desk else X(236)+i*17,Y(91-i*2.7)+(0 if not v.desk else 8)) for i in range(v(11,24))],9,v(9,14),v(9,14),0,1,.8)
    roofs(s,fill([(-60,160),(70,142),(150,146),(240,112),(330,92),(440,82),(440,190),(330,210),(150,200),(-60,215)],v(210,700),st),3,v(6,8),v(15,19),Y(70),Y(200))
    for a,b in((176,108),(200,98),(150,118),(214,82)): x,y=X(a),Y(b); s.area(curve([(x-8*v(1,1.6),y-2.5),(x-6*v(1,1.6),y+1.5),(x+7*v(1,1.6),y+1.5),(x+9*v(1,1.6),y-3)],4),'#f6efe0'); s.area(box(x-3,y-6,6,4),'#ffcf5a'); s.line([(x+1,y-6),(x+1,y-14)],.8,DARK)
    r3=random.Random(6)
    for i in range(v(34,90)): a=r3.uniform(120,250); b=lerp(118,56,(a-120)/130)+r3.uniform(-8,10); s.line([(X(a)-3,Y(b)),(X(a)+4,Y(b)+.4)],1.3,r3.choice(('#ffcf6a','#ffb050','#d6e8f2')),end=.4)
    # the hill at her feet: a slope of snow, spruces, the red car coming up
    sl=lambda x:v(596-.10*x-14*math.sin(x/120),452-.035*x-10*math.sin(x/260))
    s.area([(x,sl(x)) for x in np.linspace(-5,v.w+5,40)]+[(v.w+5,y1+40),(-5,y1+40)],'#6f92c4',along=-8,length=26)
    if v.desk: funicular(s,1000,424,.95)
    else: funicular(s,214,560,.8)
    for x,h in v(((-6,190),(28,120),(386,210),(356,96)),((-10,210),(40,150),(470,96),(1250,150),(1330,250),(1420,300),(1180,90))): s.tree('spruce',x,sl(x)+16,h,seed=int(x)+20); snowed(s,x,sl(x)+16,h,int(x))
    s.area([(-5,v(562,406)),(v(200,290),v(560,404)),(v(224,316),y1+30),(-5,y1+30)],'#4f78b0',soft=9,strength=1,along=-6)
    stand(s,v,j,dry=True)
    snowy(s,v,v.g-6,lambda x:5*math.sin(x/70)+3*math.sin(x/23),('#cfe0f0','#a9c6e4','#7fa6d2','#f6ede4'),3)
def snowed(s,x,y,h,seed):
    r=random.Random(seed); L=[]
    for i in range(int(h*.45)): t=r.random()**.8; w=h*.22*t; a=x+r.uniform(-w,w); b=y-h*(1-t*.93); L.append(([(a-4*t-1.5,b+1.5),(a,b-1),(a+4*t+1.5,b+2)],.8+2.2*t,r.choice(('#e6eff6','#b9d2ea','#f6f4ee')),.3))
    s.strokes(L)
# ------------------------------------------------------------ Aarhus: the harbour bath, from the roof across the quay
def aarhus(s,v,j):
    hz=v(300,276); r=random.Random(6)
    heaven(s,v,hz,'#1c559a','#5aa8d6','#f3dfb4','#ffb870',v((372,288),(1300,250)),('#ffd9a0','#f6b98a','#fff0d0'),41)
    # the wooded slope of Marselisborg, the town, the marina
    s.area([(-5,hz+8)]+[(x,hz-v(17,15)-v(9,8)*math.sin(x/v(120,330)+.4)-3*math.sin(x/19)) for x in np.linspace(-5,v.w+5,60)]+[(v.w+5,hz+8)],'#7a6474',along=80,rough=.3); flat_trees(s,-5,v.w+8,hz+6,v(15,19),4,'#8a5f58',v(10,13))
    x=-8
    while x<v.w+5:
        w=r.uniform(16,34); h=r.uniform(8,19); c=r.choice(('#d9774a','#f1dcbc','#b5503a','#e9b77c','#c9d6da','#f6ead0')); y=hz+16; s.area(box(x,y-h,w,h),c,along=88); s.area([(x-1,y-h),(x+3,y-h-5),(x+w-3,y-h-5),(x+w+1,y-h)],r.choice(('#8f3f34','#5a5068','#c25a3a')))
        for a in range(int(w/6)):
            for b in range(int(h/6)): s.area(box(x+2.5+a*6,y-h+2.5+b*6,2.6,3),'#3a4a6a' if r.random()<.75 else GOLD)
        x+=w+r.uniform(0,5)
    a,b=v((96,hz+14),(330,hz+14)); P(s,[(-6,0),(-6,34),(-3.5,36),(0,62),(3.5,36),(6,34),(6,0)],a,b,v(.8,1),'#b5533a'); P(s,[(-6,34),(0,64),(6,34)],a,b,v(.8,1),'#4f9a86')
    s.area(box(-5,hz+15,v.w+10,5),'#e6d6bc'); s.strokes([([(q,hz+19),(q,hz+19-r.uniform(10,22))],.8,r.choice(('#fdf6e8','#4a4a68')),.8) for q in [r.uniform(0,v.w) for _ in range(v(26,80))]])
    s.area(box(-5,hz+20,v.w+10,v.g-hz+20),lambda x,y:mix('#79b9c9','#1f5a88',np.clip((y-hz-20)/v(230,170),0,1)),along=0,length=30,rough=.04)
    ripples(s,v,hz+24,v.g+10,('#d6eff0','#4f9ab8','#2a6f9a','#ffdca8','#17507e'),9,1.0,keep=lambda x,y:x<v(215,250) and v(562,406)<y<v(622,466))
    s.area(box(-5,hz+38,v.w*.8,5),'#d6c2ac'); s.line([(-5,hz+38),(v.w*.795,hz+38)],1.2,FROST)
    # photograph coordinates -> picture: the triangle, tip to the left, the quay on the right
    kx,ky,ox,oy=v((.735,.93,-10,-612),(1.52,.78,398,-478)); Q=lambda a,b,z=0:(a*kx+ox,b*ky+oy-z*v(1,1.25)); R=lambda pts,c,z=0,**k:s.area([Q(a,b,z) for a,b in pts],c,**k)
    R([(596,905),(v(640,1100),905),(v(640,1100),1420),(420,1420),(432,1296),(520,1040)],'#c9b6a4',along=70); R([(520,1040),(432,1296),(424,1420),(414,1420),(424,1296),(512,1036)],'#7a5f66',along=70)                # quay
    for i,(a,b,c) in enumerate(((566,1010,'#2f8f96'),(556,1060,'#d9c39a'),(548,1108,'#2f8f96'),(538,1150,'#c9432f'),(528,1196,'#f1e6d0'),(516,1236,'#2f8f96'),(500,1280,'#e9a732'))):
        x,y=Q(a,b); w,h=v((22,15),(44,24)); w*=1+i*.05; s.area(box(x,y-h,w,h),c,along=88,edge=.6); s.area([(x,y-h),(x+w*.25,y-h*1.35),(x+w*1.25,y-h*1.35),(x+w,y-h)],FROST); s.area(box(x+w*.2,y-h*.7,w*.25,h*.7),'#33405e'); s.area(box(x+w*.55,y-h*.7,w*.3,h*.35),GOLD)
    outer=[(28,1062),(62,1036),(100,1020),(300,1012),(512,1034),(436,1288)]
    R([(a-4,b+14) for a,b in((28,1062),(436,1288),(440,1300),(26,1078))]+[],'#143f6c',strength=.8,over=True); 
    R([(28,1060),(62,1034),(96,1034),(70,1062),(446,1270),(434,1290)],'#a8623c',z=2,edge=.7)                                    # the brown fender walk
    R([(38,1060),(64,1042),(88,1042),(62,1064)],'#2a6a98',z=2)
    inn=[(84,1040),(112,1018),(300,1012),(512,1032),(440,1268),(410,1258)]; R(inn,'#f6e6cc',z=8,along=0,edge=.6)
    G=np.array(inn); L=[]
    for i in range(140):                            # its boards, and the long shade of the wall on them
        a=80+i*3.2; pts=[(a+3*q-(q*22)*.4,1008+q*20) for q in range(14)]; on=[p_ for p_ in pts if within(p_,G)]
        if len(on)>2: L.append(([Q(*on[0],8),Q(*on[-1],8)],.7,('#e0c39a','#d3b088','#fff8ea')[i%3],.8))
    s.strokes(L); R([(90,1036),(116,1019),(300,1013),(508,1033),(500,1050),(300,1030),(130,1036),(104,1050)],'#8f86a8',z=8,strength=.6,over=True,soft=1.5)
    for a,b in((262,1132),(300,1172),(356,1206),(396,1184),(420,1068),(352,1066)): x,y=Q(a,b,8); z=v(1,1.8); s.area([(x-9*z,y+3*z),(x+8*z,y+3*z),(x+3*z,y+6*z),(x-14*z,y+6*z)],'#8f86a8',strength=.6,over=True); s.area(box(x-9*z,y-1.5*z,17*z,4.5*z),'#c98a52',edge=.5); s.line([(x-9*z,y-1.5*z),(x+8*z,y-1.5*z)],1.2,FROST)
    # pools, dark and still; frost on the boards; steam over the small one
    R([(162,1058),(176,1046),(205,1040),(238,1045),(250,1056),(232,1068),(200,1072),(174,1068)],'#1f4a74',z=8,edge=1); R([(174,1064),(200,1069),(232,1065),(246,1057),(238,1064),(200,1072)],'#8fc6da',z=8)
    R([(288,1051),(346,1053),(334,1080),(270,1077)],'#7fb99a',z=8,edge=1); R([(276,1082),(330,1084),(316,1106),(258,1103)],'#8fc6b0',z=8,edge=1)
    R([(388,1080),(474,1084),(428,1160),(338,1152)],'#23608f',z=8,edge=1.2); 
    for i in range(1,5): t=i/5; s.line([Q(lerp(388,338,0)+(474-388)*t,1080+4*t,8),Q(338+(428-338)*t,1152+8*t,8)],1.1,'#8fc6da')
    R([(338,1152),(428,1160),(426,1164),(336,1156)],FROST,z=8)
    # the ramp that is roof and stand at once, along the back and down the long side: rail on rail
    bk=[(84,1040),(98,1022),(130,1012),(300,1006),(512,1028)]; s.area([Q(a,b,8) for a,b in bk]+[Q(a,b,20) for a,b in bk[::-1]],'#b98a68',along=88); s.area([Q(a,b,19) for a,b in bk]+[Q(a+(2 if a<100 else 0),b+7,19) for a,b in bk[::-1]],'#fff6e4',edge=.5)
    s.line([Q(a,b,25) for a,b in bk],1.1,'#fdf6ea',smooth=False); s.strokes([([Q(lerp(130,512,i/40),np.interp(lerp(130,512,i/40),[130,300,512],[1012,1006,1028]),19),Q(lerp(130,512,i/40),np.interp(lerp(130,512,i/40),[130,300,512],[1012,1006,1028]),25)],.7,'#fdf6ea',.9) for i in range(41)])
    fr=lambda t,z,o=0:Q(84+326*t+o,1040+222*t,z)
    s.area([fr(0,2),fr(1,2),fr(1,8),fr(0,20)],'#5f7f98',along=30); s.area([fr(0,18),fr(1,7),fr(1,11),fr(0,24)],'#fff8ea',along=30,edge=.6); s.area([fr(0,22),fr(1,10),fr(1,11,16),fr(0,23,16)],'#ead2b4')
    for i in range(25): t=i/24; s.line([fr(t,1),fr(t,lerp(18,8,t))],1.3,'#fdf6ea'); s.line([fr(t,lerp(23,11,t)),fr(t,lerp(31,18,t))],.8,'#fdf6ea')
    s.line([fr(0,31),fr(1,18)],1.2,'#fdf6ea',smooth=False)
    for i in range(9): t=.04+i*.115; x,y=Q(28+408*t+12,1062+226*t+0,0); s.area(box(x-1.6,y-v(24,34),v(3.6,5.5),v(26,36)),'#8a4030',along=88); back(s,x,y+3,3.5,14,'#33304f',i)
    # the red and white lifeguard tower
    x,y=Q(470,1092,8); w,h=v((13,12),(26,17))
    for i in range(4): s.area([(x-w*.5,y-h*i),(x+w*.5,y-h*i),(x+w*.5,y-h*(i+1)),(x-w*.5,y-h*(i+1))],('#c9382a','#fdf6ea')[i%2],along=0,edge=.5); s.area([(x+w*.5,y-h*i),(x+w*.8,y-h*i-3),(x+w*.8,y-h*(i+1)-3),(x+w*.5,y-h*(i+1))],('#ee7a4a','#ffe2b8')[i%2])
    for i in range(v(9,16)): x,y=Q(170+i*v(9,5),1056-(i%3)*3,14); streak(s,x,y-6-(i%4)*5,v(16,30),v(4,7),'#eef6f6',i,.55)
    x,y=Q(110,1034,8); 
    # four who go in all winter; one is already jumping
    for i,(a,b,c) in enumerate(((196,1086,'#c9382a'),(214,1087,'#e6a83a'),(300,1124,'#23568f'),(364,1078,'#c9382a'),(382,1180,'#2f7a5a'),(330,1190,'#e6a83a'),(150,1080,'#23568f'))):
        x,y=Q(a,b,8); k=v(8,13); s.shadow(oval(x-k*.5,y,k*.6,k*.15),1,.4); s.person(figure(('stand','walk','stand','walk_away','walk','stand','walk_away')[i],x=x,y=y,h=k*1.7,clothes={'coat':c,'trousers':'#2c3a58','beanie':'#f0e2c4'},things=False,light=(1,-.3)))
    x,y=Q(243,1040,26); k=v(1,1.5); s.line([(x,y),(x+4*k,y-6*k)],2.6*k,'#e8b08a'); s.line([(x+4*k,y-6*k),(x+10*k,y-10*k)],1.5*k,'#e8b08a'); s.line([(x,y),(x-5*k,y+3*k)],1.8*k,'#c9382a'); s.area(oval(x+5.6*k,y-8.6*k,1.9*k),'#7a4030')
    if v.desk:
        for q in((196,352,22),(430,352,18)): sail(s,*q)
        for a,b,h in((1236,356,74),(1330,372,96),(1408,350,70),(1290,424,110)): s.tree('bare',a,b,h); s.area(oval(a,b+2,h*.16,h*.05),'#7a5f66')
        for a,b,c,p_ in((1200,392,'#23568f','walk'),(1222,394,'#c9382a','stand'),(1370,440,'#e6a83a','walk_away')): s.shadow(oval(a-9,b+1,13,3),1,.5); s.person(figure(p_,x=a,y=b,h=36,clothes={'coat':c,'trousers':'#2c3a58','beanie':'#f0e2c4'},things=False,light=(1,-.3)))
        s.strokes([([(1130+i*34-j_*9,300+j_*24),(1130+i*34-j_*9+30,300+j_*24)],.8,'#a08a84',.8) for i in range(10) for j_ in range(8)])
    else: sail(s,34,356,16)
    stand(s,v,j); s.area(box(-5,v.g-6,v.w+10,9),'#5a4058'); decking(s,v,v.g,('#e0b98e','#d3a67c','#e9c79e','#c9996f','#dcb088'),5)
def sail(s,x,y,w): s.area(curve([(x-w*.5,y-3),(x-w*.4,y+1),(x+w*.4,y+1),(x+w*.55,y-4)],4),'#fdf6ea',edge=.5); s.line([(x,y-3),(x,y-w*1.4)],1,DARK); s.line([(x,y-w*.35),(x+w*.45,y-w*.3)],1.6,'#c9432f')
def own_aarhus(s,v,j,x,y,w,h):
    """the photograph of the bath that she keeps: high summer, the white triangle in the blue"""
    q=turned(x+4,y+2,w-10,h-6,5); cast(s,v,q,5,5); s.area(q,'#fffaf0',edge=.7); t=math.radians(5); cx,cy=x+4+(w-10)/2,y+2+(h-6)/2-5; a,b=(w-24)/2,(h-28)/2; m=lambda u,z:(cx+(u*a)*math.cos(t)-(z*b)*math.sin(t),cy+(u*a)*math.sin(t)+(z*b)*math.cos(t))
    s.area([m(-1,-1),m(1,-1),m(1,1),m(-1,1)],'#2f9ab8',along=2); s.area([m(.55,-1),m(1,-1),m(1,1),m(.25,1)],'#e0cdb0'); s.area([m(-.92,-.25),m(-.65,-.55),m(.62,-.45),m(.3,.85)],'#fffaf0',edge=.6); s.area([m(.1,-.1),m(.45,-.1),m(.22,.42),m(-.08,.2)],'#1f6a9a'); s.area(oval(*m(-.42,-.3),a*.15,b*.1),'#1f6a9a'); r=random.Random(2)
    for i in range(26): u=r.uniform(-.55,.5); s.area(oval(*m(u,r.uniform(-.38,-.12)+max(0,u)*.4),1.1),r.choice((RED,GOLD,'#3f8a6a','#e8a07a')))
# ------------------------------------------------------------ Trondheim: Ladestien, a quarter past three
def ladestien(s,v,j):
    hz=v(402,330); r=random.Random(8)
    heaven(s,v,hz,'#0f2550','#1f5088','#5fa0a8','#f0a070',v((60,398),(330,326)),('#2f5f90','#3f7a9c','#c98a80','#1c4478'),51,.8)
    for i in range(v(46,130)): x,y=r.uniform(0,v.w),hz*r.random()**1.5*.72; s.area(oval(x,y,r.choice((.7,.9,1.3))),'#fff0cf',glow=True)
    ranges(s,(63.4530,10.4250,236,322),-4,v.w+4,hz,('#2f5d8c','#24497a','#1c3a64'),lift=v(4.2,1.15),snow='#86acc9')
    lamp_=lambda x,y,q:(s.area(oval(x,y,q*2.6),'#ffb84a',soft=q*1.6,strength=.4,over=True),s.area(oval(x,y,q),'#ffe08a',glow=True))
    s.area(box(-5,hz,v.w+10,v.g-hz+30),lambda x,y:mix(mix('#4f90a4','#1f5080',np.clip((y-hz)/v(70,60),0,1)),'#112c58',np.clip((y-hz-60)/v(120,90),0,1)),along=0,length=30,rough=.04)
    ripples(s,v,hz+4,v.g+10,('#6fb0bc','#2a6594','#0f2550','#3f86a4','#e9a582'),4,.8,keep=lambda x,y:x<v(215,250) and v(562,406)<y<v(622,466))
    L=[]
    for i in range(v(22,64)):
        x=r.uniform(0,v.w); y=hz-r.random()**2*v(9,8)-1; s.area(oval(x,y,r.uniform(.8,1.4)),'#ffd47a',glow=True)
        for n in range(r.randint(3,8)): z=hz+4+n*4.6; L.append(([(x-1.2-n*.35+r.uniform(-1,1),z),(x+1.6+n*.3,z+.4)],1.2,'#f0b45c',.5))
    s.strokes(L)
    # Munkholmen: the ring wall, the round tower under its cone, old trees
    mx,my,k=v((222,444,1.55),(900,366,1.8)); W=lambda p,c,**q:P(s,p,mx,my,k,c,**q)
    W([(-72,0),(-78,5),(80,5),(74,0)],'#22304f'); W([(-66,3),(-66,15),(66,15),(66,3)],'#5a6684',along=0); W([(-66,15),(-60,20),(60,20),(66,15)],'#c6d8e6'); 
    for a in(-52,-38,-24,-10,14,28,42,56): LN(s,[(a,4),(a+.5,14)],mx,my,k,.7,'#33425f')
    for a,h in((-46,13),(-30,17),(22,20),(34,17),(48,14)): s.tree('bare',mx+a*k,my-18*k,h*k)
    W([(-22,18),(-22,27),(-18,30),(8,30),(12,27),(12,18)],'#7a7f94',along=0); W([(-26,28),(-5,42),(16,28)],'#cfdeea'); W([(-5,42),(16,28),(4,28)],'#8aa4c0'); W([(-14,20),(-14,25),(-11,25),(-11,20)],'#ffcf5a',glow=True); W([(2,20),(2,25),(5,25),(5,20)],'#ffcf5a',glow=True); W([(26,18),(26,24),(46,24),(46,18)],'#a8443a'); W([(24,23),(29,29),(43,29),(48,23)],'#dbe6ee'); W([(33,19),(33,22),(36,22),(36,19)],'#ffcf5a',glow=True)
    W([(-3,3),(-3,9),(0,11),(3,9),(3,3)],'#1a2440'); lamp_(mx+70*k,my-12*k,1.8*v(1,1.4))
    for n in range(7):
        a=mx-(68-n*7)*k
        while a<mx+(68-n*7)*k: w=r.uniform(14,46)*k*(1-n*.09); s.area(box(a,my+3+n*3.6*k,w,1.5*k),'#122a55',strength=.8-n*.09,rough=.3); a+=w+r.uniform(3,14)*k*(1+n*.4)
    for n in range(9): s.line([(mx+70*k-3-n*.6,my+4+n*5),(mx+70*k+4+n*.4,my+4.6+n*5)],1.6,'#ffc25a')
    stand(s,v,j)
    ed=lambda x:6*math.sin(x/31)+4*math.sin(x/13)
    # shingle, wrack, thin snow: her head torch lies on it
    cx,cy,ra,rb=v((190,1160,330,760),(760,690,900,290))
    glow_=lambda x,y:np.clip(1.5-np.hypot((x-cx)/ra,(y-cy)/rb),0,1)
    A=[(x,v.g+ed(x)) for x in np.linspace(-5,v.w+5,50)]; s.area(A+[(v.w+5,v.h+5),(-5,v.h+5)],lambda x,y:mix('#1f3358','#c99a68',glow_(x,y)*.95),along=4,length=20)
    r=random.Random(3); S=[]
    for i in range(int(v.w*(v.h-v.g)/v(330,430))): y=v.g+4+(v.h-v.g)*r.random(); S.append((y,r.uniform(-5,v.w+5)))
    for y,x in sorted(S):
        if y<v.g+ed(x)+3: continue
        q=float(depth(v,y,v.g)); a=r.choice((4,5,6,7,9,11,16))*q+1; g=float(glow_(x,y)); b=a*r.uniform(.5,.75); base=r.choice(('#8f8f9c','#a89080','#7f8aa0','#c0a890','#6f6470','#b5a59a')); 
        s.area([(x+a*math.cos(t)*(1+.14*math.sin(3*t+x)),y+b*math.sin(t)*(1+.12*math.cos(2*t+y))) for t in np.linspace(0,6.1,11)],mix('#22365e',base,.25+.75*g),along=r.uniform(-30,30),edge=.6 if a>4 else 0)
        s.line([(x-a*.6,y-b*.45),(x,y-b*.78),(x+a*.55,y-b*.5)],a*.16+.3,mix('#4f74a0','#fbe6c0',g),end=.3)
    for i in range(int(v.w*(v.h-v.g)/8200)):
        x,y=r.uniform(0,v.w),r.uniform(v.g+16,v.h); w=r.uniform(12,40)*float(depth(v,y,v.g)); s.area(curve([(x-w,y),(x-w*.3,y-w*.3),(x+w*.6,y-w*.25),(x+w,y+w*.05),(x+w*.2,y+w*.22),(x-w,y)],5),mix('#5f86b8','#f3f0ea',float(glow_(x,y))),rough=.35)
    fringe(s,[(x,v.g+9+ed(x),.7) for x in range(0,v.w,9)],-20,('#8a5a2c','#5f3f2c','#b57a34','#3f2f34'),7,5,2.2)
def own_trondheim(s,v,j,x,y,w,h):
    """her head torch, lit: at half past two it is evening here"""
    a,b=x+w*.45,y+h*.6; s.area(oval(a,b,w*.6,h*.55),'#ffd98a',soft=14,strength=.55,over=True); cast(s,v,oval(a,b+6,32,16),4,4,.5); s.line(curve([(a-14,b+4),(a-42,b-6),(a-28,b-34),(a+10,b-40),(a+42,b-26),(a+38,b),(a+14,b+4)],8),6.5,'#c9432f'); s.line(curve([(a-14,b+3),(a-40,b-6),(a-28,b-32),(a+10,b-38)],8),1.2,'#ffb08a')
    s.area(quad(a-18,b-10,36,24),'#33405e',edge=1); s.area(oval(a,b+2,10.5),'#fff3b8',edge=1.4,glow=True); s.area(oval(a,b+2,5),'#ffffff',glow=True)
ALL={'marsk':(marsk,own_marsk,1,0),'blau-gruen-partner':(blockland,own_bremen,1,0),'stadt-luebeck-gruenflaechen':(brodten,own_luebeck,-1,1),'kystnaer':(bergen,None,-1,1),'fjord-falk':(aarhus,own_aarhus,1,1),'bygd':(ladestien,own_trondheim,-1,0)}
NEAR=['blau-gruen-partner','marsk']
def one(id,desk,px,out):
    f,own,sun,dark=ALL[id]; v=V(desk,sun); j=FACTS[id]; s=Sheet(v.w,v.h,px=px,seed=7,inks=INKS,light=(sun,-.35)); f(s,v,j); head(s,v,j)
    ids=list(FACTS); o=[FACTS[i]['company'] for i in ORDER]; i=ORDER.index(id); lay_out(s,v,j,own,foot=(NAVY if dark else '#fff6e0',),near=(o[i-1],o[(i+1)%len(o)])); s.save(out)
RK=dict(talking=0,worth=1,sent=2,perhaps=3,no=4,over=5); ORDER=sorted(FACTS,key=lambda i:(RK[FACTS[i]['st']],FACTS[i].get('worth') or 0,FACTS[i]['deadline']))
if __name__=='__main__':
    import os; id,form,px=sys.argv[1],sys.argv[2],float(sys.argv[3]); os.makedirs(f'/tmp/nora/views/job/{id}',exist_ok=True); one(id,form=='desk',px,f'/tmp/nora/views/job/{id}/{form}{"" if px==2 else "-1"}.png')
