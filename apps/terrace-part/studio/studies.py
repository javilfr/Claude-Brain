"""Three small ones of one terrace. x: metres north (cm), left is south; y: to the west wall at 400; z: up."""
import sys, numpy as np, math
L='TRIALS/part/studio-part-1798152347-chat/user/archive/.brain/look/hands'; sys.path.insert(0,L)
from paint import *; from world import Eye, curve, ribbon, font, rgb, mix; from people import figure
from shapely.geometry import Polygon, box as B; from shapely.ops import unary_union
R=np.random.default_rng(4); W=400.; T=322.
CLAY,PALE,DAMP='#c0572f','#dc9c6c','#8e3f2b'
WALL,WSH,TILE,TSH='#fbf1de','#a9b6e2','#d9743f','#8f4a63'
INK='#23305f'; BLUE='#1f49c9'
def blade(x,z,a,l,w,hang=0,tip=0,n=9):
    p=[(x,z)]; a=math.radians(a); s=1 if math.cos(a)>=0 else -1
    for i in range(n): a-=s*hang/n; p.append((p[-1][0]+math.cos(a)*l/n,p[-1][1]+math.sin(a)*l/n))
    return ribbon(p,w*.6,tip,w)
def oval2(x,z,rx,rz,s=0,r=.10): q=lump(0,0,2*rx,2*rz,seed=s,rough=r); return q-(q.min(0)+q.max(0))/2+(x,z)
def pot(r,h,dry): return [([(-r*.7,0),(r*.7,0),(r,h*.82),(-r,h*.82)],PALE if dry else CLAY),([(-r*1.1,h*.8),(r*1.1,h*.8),(r*1.1,h),(-r*1.1,h)],'#eab48a' if dry else '#d2693c')]
def scatter(shape,n):
    q=np.array(shape); P=Polygon(q).buffer(0); from shapely import contains_xy
    a=q.min(0)+R.random((n*2,2))*np.ptp(q,0); return a[contains_xy(P,a[:,0],a[:,1])]
# a plant: polys [(points, colour)], dabs [(xy, length, width, colours, angle)], in cm, foot at 0,0
def plant(k,dry):
    P,D=[],[]; g=lambda *c:[c[i] for i in R.integers(0,len(c),900)]
    if k=='aloe':
        P+=pot(17,24,dry)
        for i,a in enumerate((172,8,158,24,146,36,132,50,118,64,104,78,91)): P.append((blade(0,24,a,30+i*.6,6.4,1.5 if dry else -.25),('#a58a63','#b99a6a','#8f8f62')[i%3] if dry else ('#4f8f7a','#7fb598','#3b7468')[i%3]))
        for x in (-22,20,27): P+=[(blade(x,0,a,11,3),'#8fbf9a') for a in (120,90,60)]
    if k=='lemon':
        P+=pot(30,46,dry); P.append((ribbon(curve([(0,46),(3,80),(-2,112)]),7,4),'#7a5a44')); c=oval2(0,122,44,42,3,.2); P.append((c,'#7b8a3a' if dry else '#2f6b3c'))
        q=scatter(c,260); D.append((q,14,6,g(*(('#a3a24a','#8c9440','#c2b45c','#6e7c38') if dry else ('#4f8f44','#2b6a3e','#86b04c','#1f5236'))),R.normal(-84 if dry else 20,16 if dry else 40,len(q)))); P.append((oval2(24,92,6.5,8,1,.03),'#ffd21f'))
    if k=='strelitzia':
        P+=pot(24,34,dry)
        for i,a in enumerate((122,58,110,70,98,82,90)):
            st=blade(0,34,a,60+i*5,3,.3); P.append((st,'#5f8a4a')); m=st[len(st)//2-1]; P.append((blade(m[0],m[1],a+(6 if a>90 else -6),46,15,1.6 if dry else .3),('#2f7d66','#4c9c78','#1f6156')[i%3]))
    if k=='geranium':
        P+=pot(10,15,dry); c=oval2(0,22,14,8,4,.2); P.append((c,'#4d8a3f')); P+=[(oval2(x,z,5.5,4.5,i,.2),c) for i,(x,z,c) in enumerate(((-9,32,'#e0261c'),(2,35,'#f23a26'),(11,30,'#c91d1d')))]
    if k=='lavender':
        P+=pot(12,17,dry); q=np.c_[R.uniform(-13,13,90),R.uniform(20,36,90)]; P.append((oval2(0,27,16,11,5),'#8fa08c')); D.append((q,11,2,g('#b7c4ab','#7f9480','#cfd6bd','#6b8276'),90-q[:,0]*2.6))
    if k=='monstera':
        P+=pot(24,38,dry); P.append((ribbon(curve([(0,38),(4,110),(-3,180)]),6,4),'#3d5b3a'))
        for i,(x,z,r) in enumerate(((-30,86,24),(26,104,25),(-28,132,27),(24,152,26),(-14,182,26))):
            o=oval2(x,z-(8 if dry else 0),r,r*.86,i,.06); P.append((o,('#2e7a4c','#4a9a57','#256647')[i%3])); P+=[([(x+math.cos(t)*r*1.1,z-8*dry+math.sin(t)*r),(x+math.cos(t)*r*.35,z-8*dry+math.sin(t)*r*.3),(x+math.cos(t+.2)*r*1.1,z-8*dry+math.sin(t+.2)*r)],'#233b52') for t in (-2.6,-1.9,-1.2,-.5,.2)]
    if k=='bottle': P+=[(curve([(-9,0),(9,0),(11,6),(11,20),(5,27),(3.4,30),(3.4,38),(-3.4,38),(-3.4,30),(-5,27),(-11,20),(-11,6)],5,True),BLUE),([(-8,5),(-4,4),(-4,21),(-8,18)],'#8fc4ff'),(box(-3,37,6,5),'#e8c48c')]
    if k=='can': P+=[([(-15,0),(13,0),(12,27),(-13,27)],'#9fc3c9'),(ribbon(curve([(11,6),(24,16),(33,32)]),7,4),'#7ea8b4'),([(28,30),(37,35),(39,29),(33,25)],'#5f8a9c'),(ribbon(curve([(-13,22),(-25,24),(-22,9),(-14,6)]),3,3),'#5f8a9c'),(ribbon(curve([(-11,27),(0,42),(11,27)]),3,3),'#5f8a9c'),([(-12,2),(-7,2),(-7,25),(-12,25)],'#d8ecea')]
    return P,D
PL={'monstera':(318,470,18,1),'strelitzia':(44,362,0,0),'lemon':(158,262,0,1),'aloe':(300,352,18,1),'geranium':(4,262,84,0),'lavender':(4,205,84,0)}
BO={'monstera':(288,436,18),'lemon':(206,240,0),'aloe':(262,372,18),'bougainvillea':(206,384,0)}
class View:
    def __init__(v,s,e): v.s,v.e=s,e; r=e.right[:2]; v.r=r/np.linalg.norm(r); d=e.ray[:2]/np.linalg.norm(e.ray[:2]); v.n=np.array([d[1],-d[0]]) 
    def flat(v,P,c,z=0,**k):
        k.setdefault('size',7)
        for g in getattr(P,'geoms',[P]):
            if g.area>4: v.s.area(v.e.p([(x,y,z) for x,y in g.exterior.coords]),c,**k)
    def wall(v,P,c,**k):
        k.setdefault('size',7)
        for g in getattr(P,'geoms',[P]):
            if g.area>4: v.s.area(v.e.p([(x,W,z) for x,z in g.exterior.coords]),c,**k)
    def throw(v,polys,at,floor=TSH,wall=WSH,zf=0):
        x,y,z=at; k=v.e.ray; F_,W_=[],[]
        for q in polys:
            q=np.array(q,float); X=x+q[:,0]*v.n[0]; Y=y+q[:,0]*v.n[1]; Z=z+q[:,1]; t=(Z-zf)/-k[2]; f=Polygon(np.c_[X+k[0]*t,Y+k[1]*t]).buffer(0); F_.append(f)
            t=(W-Y)/k[1]; W_.append(Polygon(np.c_[X+k[0]*t,Z+k[2]*t]).buffer(0))
        v.flat(unary_union(F_).intersection(B(-50,-400,600,W)),floor,zf,along=20,gaps=.02); v.wall(unary_union(W_).intersection(B(0,zf,274,T)),wall,gaps=.02) if wall else 0
    def stand(v,k,at,dry,sc=1):
        s,e=v.s,v.e; P,D=plant(k,dry); x,y,z=at; f=lambda q:e.p(np.c_[x+np.array(q)[:,0]*sc*v.r[0],y+np.array(q)[:,0]*sc*v.r[1],z+np.array(q)[:,1]*sc]); m=e.size(at)*sc
        for q,c in P: s.area(f(q),c,gaps=.02)
        for q,l,w,c,a in D: s.dabs(f(q),l*m,max(1.2,w*m),np.array([rgb(i) for i in c[:len(q)]]),-np.asarray(a))
    def glow(v,at):   # the sun through a blue bottle: a long blue light on the floor
        x,y,z=at; d=v.e.ray[:2]/np.linalg.norm(v.e.ray[:2]); n=np.array([-d[1],d[0]])
        for a,w0,w1,c,op in ((64,8,12,'#3558d8',.62),(56,4,7,'#7fb0ff',.8),(30,1.5,3,'#f0f6ff',.9),(60,1.2,2.4,'#f0f6ff',.8)):
            q=[(x+d[0]*u+n[0]*w,y+d[1]*u+n[1]*w) for u,w in ((8,-w0),(a*.6,-w1),(a,-w1*.4),(a*.94,w1*.5),(a*.5,w1),(8,w0))]; v.flat(Polygon(q).intersection(B(-20,-300,500,W+70)),c,z,gaps=.02,op=op,size=3)
    def terrace(v,y0,caper=True):
        s,e=v.s,v.e; p=e.p
        s.area(p([(0,y0,0),(420,y0,0),(420,W,0),(0,W,0)]),TILE,along=8,tones=3)
        for i,x in enumerate(range(0,420,30)): s.line(p([(x,y0,0),(x,W,0)]),1.1,'#b4573a',smooth=False)
        for y in range(int(W)-30,int(y0),-30): s.line(p([(0,y,0),(420,y,0)]),1.1,'#b4573a',smooth=False)
        for i in range(16): x,y=30*R.integers(0,13),W-30*R.integers(1,14); s.area(p([(x+2,y+2),(x+28,y+2),(x+28,y+28),(x+2,y+28)]),('#e88a4e','#c9623a','#e39a5c')[i%3]) if y>y0 else 0
        s.area(p([(270,W,18),(384,W,18),(384,W,232),(270,W,232)]),'#2b4a63',size=14); s.area(p([(278,W,18),(376,W,18),(366,W+90,18),(290,W+90,18)]),'#a8623f',size=6)
        s.area(p([(286,W+60,120),(306,W+60,120),(306,W+60,212),(286,W+60,212)]),'#f6c878'); v.stand('monstera',(334,W+34,18),1,.92); v.glow((291,W+8,18)); v.stand('bottle',(291,W+8,18),0)
        for q in ([(0,0),(278,0),(278,T),(0,T)],[(278,226),(372,226),(372,T),(278,T)],[(372,0),(470,0),(470,T),(372,T)]): s.area(p([(x,W,z) for x,z in q]),WALL,size=16,tones=2,along=4,gaps=.0)
        s.line(p([(0,W,T+3),(470,W,T+3)]),6*e.size((200,W,T)),'#d9774a',smooth=False); s.area(p([(0,W,0),(274,W,0),(274,W,16),(0,W,16)]),'#d7a684')
        for q in ([(278,18),(278,228)],[(276,227),(374,227)],[(372,18),(372,228)]): s.line(p([(x,W,z) for x,z in q]),5*e.size((200,W,T)),'#2f7a68',smooth=False)
    def rail(v,y0):
        s,e=v.s,v.e; p=e.p; s.area(p([(0,y0,0),(0,W,0),(0,W,46),(0,y0,46)]),'#b8bfe6',size=14); s.area(p([(0,y0,46),(0,W,46),(-14,W,46),(-14,y0,46)]),WALL)
        for y in range(int(y0),int(W),14): s.line(p([(0,y,46),(0,y,84)]),1.6,'#26544f',smooth=False)
        s.line(p([(0,y0,84),(0,W,84)]),3.2,'#26544f',smooth=False)
    def caper(v,at):
        f=lambda q:v.e.p(np.c_[np.full(len(q),2.),at[0]+np.array(q)[:,0],at[1]+np.array(q)[:,1]]); m=v.e.size((0,*at))
        for a,l in ((-150,34),(-120,40),(-95,38),(-70,42),(-40,36),(-170,24)):
            st=curve([(0,0),(math.cos(math.radians(a))*l*.6,math.sin(math.radians(a))*l*.3),(math.cos(math.radians(a))*l,math.sin(math.radians(a))*l)]); v.s.line(f(st),1.4,'#7a5a3a'); v.s.dabs(f(st[2:]),7*m,5*m,'#6f9a5a',R.uniform(0,180,len(st)-2))
    def creepers(v,dry=True):   # the bougainvillea over the whole wall, the drainpipe with the passion flower
        s,e=v.s,v.e; f=lambda q:e.p(np.c_[np.array(q)[:,0],np.full(len(q),W-14.),np.array(q)[:,1]]); m=e.size((180,W,200))
        crown=unary_union([Polygon(oval2(x,z,a,b,i,.2)).buffer(0) for i,(x,z,a,b) in enumerate(((40,238,72,52),(135,262,90,46),(235,268,84,38),(320,262,56,34),(28,188,38,44),(170,206,40,36)))])
        v.wall(Polygon([(x+26,z-22) for x,z in crown.exterior.coords]).intersection(B(0,0,420,T)),WSH,gaps=.02)
        for q,w in (([(172,0),(166,70),(176,140),(150,220)],9),([(170,80),(196,150),(206,230)],6),([(172,100),(130,170),(90,240)],5)): s.line(f(curve(q)),w*m,'#7c5548',end=w*m*.5)
        c=np.array(crown.exterior.coords); s.area(f(c),'#a5176f',size=15,gaps=.03); q=scatter(c,1500); k=np.clip((q[:,1]-215)/110-(q[:,0]-180)/420+R.normal(0,.28,len(q)),0,.999); col=np.array([rgb(h) for h in ('#7a1467','#b01a7c','#d8248c','#f0489f','#ff8abb')])[(k*5).astype(int)]
        s.dabs(f(q),9*m,6*m,col,R.uniform(0,180,len(q))); g=scatter(c,130); s.dabs(f(g),8*m,4*m,'#5f8a3c',-80)
        d=np.c_[R.uniform(30,250,70),R.uniform(150,200,70)]; d=d[(abs(d[:,0]-120)>10)]; s.line(f([(266,0),(266,300)]),7*m,'#c98f5c',smooth=False)
        t=np.linspace(20,276,64); s.line(f(np.c_[266+6*np.sin(t/16),t]),2,'#3f6a35'); s.dabs(f(np.c_[266+11*np.sin(t*1.7),t]),13*m,8*m,np.array([rgb(('#3f7f45','#6aa650','#2c6340')[i%3]) for i in range(64)]),R.uniform(0,180,64))
        for r,h in ((8,'#f4f2ff'),(5.4,'#4f63d8'),(2.4,'#f0e9a0')): s.area(f(oval2(258,168,r,r,2,.05)),h)
def words(s,x,y,c,size=50,al='left',c2=None):
    s.words('Plants',font('Inknut Antiqua',600),size,x,y,c,al); s.words('Four want water. The aloe first,\nit has waited two days.',font('Alegreya Sans',500),17.5,x+(2 if al=='left' else 0),y+30,c2 or c,al,lead=1.25)
def common(v,y0,man=None):
    for k in ('strelitzia','lemon'): x,y,z,d=PL[k]; v.throw([q for q,_ in plant(k,d)[0]],(x,y,z))
    for k in ('strelitzia','lemon'):
        x,y,z,d=PL[k]
        if not d: v.flat(Polygon(oval2(x+6,y-14,40,30,2,.2)),'#7d3c3a')
def one():
    s=Sheet(390,844,px=1,seed=2); e=Eye((262,-12,190),(140,400,190),59,sun=(-126,17),mid=(195,384)); v=View(s,e)
    s.sky(0,400,('#2f7fc6','#74b4dc','#fbe3bd'),size=24); v.terrace(-60); v.creepers(); v.rail(120)
    P=figure('stand',0,0,176,clothes={'shirt':'#ffffff','jeans':'#ffffff','hat':'#ffffff'}); v.throw([np.array(p['outline'])*(1,-1) for p in P]+[np.array(plant('bottle',0)[0][0][0])+(30,58)],(84,62,0),wall=None)
    common(v,0); s.area(e.p([(276,400,0),(376,400,0),(376,345,0),(276,345,0)]),TSH)
    for o,l in e.box((325,375,0),104,52,18): s.area(o,'#f0d2a6' if l>.8 else '#c98a78')
    s.area(e.p([(372,W,18),(376,W,226),(420,W-60,226),(416,W-60,18)]),'#2f7a68'); 0
    v.caper((330,40)); [v.stand(k,PL[k][:3],PL[k][3]) for k in ('strelitzia',)]
    v.glow(BO['bougainvillea']); v.stand('bottle',BO['bougainvillea'],0); v.glow(BO['lemon']); v.stand('lemon',PL['lemon'][:3],1); v.stand('bottle',BO['lemon'],0)
    [v.stand(k,(4,y,84),0) for k,y in (('geranium',300),('lavender',246))]
    v.throw([q for q,_ in plant('aloe',1)[0]],(330,368,18),wall=None,zf=18); v.stand('aloe',(330,368,18),1); v.glow((298,330,0)); v.stand('bottle',(298,330,0),0); v.throw([q for q,_ in plant('can',1)[0]],(262,286,0)); v.stand('can',(262,286,0),0)
    words(s,24,92,'#fff6e2'); s.save('/tmp/plants/art/s1.png')
def two():   # from the roof straight down: every plant is recognised by the shadow it throws
    s=Sheet(390,844,px=1,seed=3); e=Eye((190,60,3000),(190,60.5,0),7.4,sun=(-135,30)); v=View(s,e); p=e.p; f=lambda x,y,z=0:p([(x,y,z)])[0]
    s.area(box(0,0,390,844),TILE,size=22,tones=3)
    for x in range(-30,430,30): s.line(p([(x,-400),(x,420)]),1.1,'#b4573a',smooth=False)
    for y in range(-400,440,30): s.line(p([(-20,y),(420,y)]),1.1,'#b4573a',smooth=False)
    A={'lemon':(118,120),'strelitzia':(60,290),'aloe':(300,318),'geranium':(10,60),'lavender':(10,-60)}
    s.area(p([(-60,-400),(0,-400),(0,480),(-60,480)]),'#7f93d0',size=20); s.area(p([(-4,-400),(14,-400),(14,480),(-4,480)]),WALL)
    for k,(x,y) in A.items():
        d=PL[k][3]; v.throw([q for q,_ in plant(k,d)[0]],(x,y,46 if x<20 else 0),wall=None)
        if not d: v.flat(Polygon(oval2(x+(26 if x<20 else 0),y,38,34,3,.2)).intersection(B(14,-400,500,500)),'#7d3c3a')
    P=figure('stand',0,0,176,clothes={'shirt':'#ffffff','jeans':'#ffffff','hat':'#ffffff'}); v.throw([np.array(q['outline'])*(1,-1) for q in P],(236,-40,0),wall=None)
    rad=lambda x,y,n,l,w,cs,h=0:[s.area(p(np.array([(x,y)])+ribbon([(0,0),(math.cos(a)*l*.5,math.sin(a)*l*.5),(math.cos(a+h)*l,math.sin(a+h)*l)],w*.6,0,w)),cs[i%3],gaps=.02) for i,a in enumerate(np.linspace(0,6.28*2.6,n))]
    for k,(x,y) in A.items(): r={'lemon':30,'strelitzia':25,'aloe':19}.get(k,13); d=PL[k][3]; s.area(p(oval2(x,y,r*1.1,r*1.1,1,.02)),PALE if d else CLAY); s.area(p(oval2(x,y,r*.9,r*.9,1,.02)),'#e0bd94' if d else '#4b2c2c')
    rad(*A['aloe'],15,33,8,('#a58a63','#8fae86','#6f9a80'),.2); rad(*A['strelitzia'],13,58,17,('#2f7d66','#4c9c78','#1f6156'),.15)
    c=oval2(*A['lemon'],42,40,3,.2); q=scatter(c,230); s.dabs(p(q),14,6,np.array([rgb(('#8c9440','#5f8a3f','#b9b052','#3f6c38')[i%4]) for i in range(len(q))]),R.uniform(0,180,len(q))); s.area(p(oval2(148,104,6,8,1,.03)),'#ffd21f')
    for k,cs in (('geranium',('#4d8a3f','#e0261c','#f23a26')),('lavender',('#8fa08c','#b7c4ab','#7f9480'))): q=np.array(A[k])+R.normal(0,8,(60,2)); s.dabs(p(q),8,5,np.array([rgb(cs[i%3]) for i in range(60)]),R.uniform(0,180,60))
    cr=oval2(130,420,150,46,4,.2); v.flat(Polygon(cr+np.array([18,-26])),TSH,gaps=.02); s.area(p(cr),'#a5176f'); q=scatter(cr,1100); s.dabs(p(q),10,7,np.array([rgb(('#7a1467','#b01a7c','#d8248c','#f0489f','#ff8abb')[i]) for i in R.integers(0,5,len(q))]),R.uniform(0,180,len(q)))
    for x,y in ((338,286),(172,96),(150,384),(262,384)): v.glow((x,y,0)); s.area(p(oval2(x,y,11,11,1,.02)),BLUE,round=1); s.area(p(oval2(x,y,4,4,1,.02)),'#e8c48c')
    # he, from above: hat, shoulders, arm, can
    s.area(p(oval2(236,-40,34,17,2,.05)),'#3f6f8c'); s.line(p([(262,-34),(272,0),(262,28)]),13,'#e8b48c'); s.area(p(oval2(236,-38,21,20,1,.03)),'#e6c376',round=.6); s.area(p(oval2(236,-38,11,10,1,.03)),'#f6dfa0'); s.area(p(oval2(262,40,14,14,1,.02)),'#9fc3c9'); s.area(p(oval2(262,40,11,11,1,.02)),'#33586e'); s.line(p([(262,54),(262,84)]),5,'#7ea8b4'); s.line(p([(250,40),(274,40)]),3,'#5f8a9c')
    s.area(p([(14,-392),(420,-392),(420,-230),(14,-230)]),WALL,size=22,tones=2) ; words(s,34,762,INK); s.save('/tmp/plants/art/s2.png')
def three(): # on his knees at the step, the can in his hand, everything else towers over the aloe
    s=Sheet(390,844,px=1,seed=5); e=Eye((300,150,78),(168,400,78),62,sun=(-118,17),mid=(195,560)); v=View(s,e)
    s.sky(0,560,('#2f7fc6','#74b4dc','#fbe3bd'),size=24); v.terrace(200); v.creepers(); v.rail(215); common(v,0); v.caper((330,40))
    v.stand('strelitzia',PL['strelitzia'][:3],0); [v.stand(k,(4,y,84),0) for k,y in (('geranium',352),('lavender',300))]; v.glow(BO['bougainvillea']); v.stand('bottle',BO['bougainvillea'],0); v.stand('lemon',(132,292,0),1); v.stand('bottle',(178,300,0),0)
    s.area([(-20,690),(410,664),(410,870),(-20,870)],'#f0d2a6',size=24,tones=2); m=2.9
    put=lambda k,x,y,m,d,fl=1:[s.area(np.array(q)*(m*fl,-m)+(x,y),c,gaps=.02) for q,c in plant(k,d)[0]]
    s.area([(150,742),(196,716),(420,690),(420,752),(210,768)],TSH,gaps=.02); put('aloe',165,752,3.9,1)
    s.area([(306,770),(420,740),(420,790),(330,790)],'#3a63e0'); put('bottle',298,786,3.1,0)
    c_,s_=math.cos(.62),math.sin(.62); tl=lambda q:np.array(q)@np.array([[-c_,s_],[-s_,-c_]])*3.7+(338,560)
    for q,c in plant('can',0)[0]: s.area(tl(q),c,gaps=.02)
    h=tl([(0,40)])[0]; s.area(ribbon([(430,h[1]-62),h+(8,-4)],62,38),'#efe6cf',size=14); s.area(oval(h[0],h[1],27,19),'#d99a70'); [s.line([(h[0]-20+i*11,h[1]-12),(h[0]-22+i*11,h[1]+14)],10,('#e8b48c','#dfa57c')[i%2]) for i in range(4)]
    k0=tl([(36,32)])[0]; [s.line(curve([k0+(i*4-10,i*2),k0+(i*4-26,46),(172+i*4,664)]),2.2,'#e4f4ff') for i in range(6)]
    words(s,24,92,'#fff6e2'); s.save('/tmp/plants/art/s3.png')
if __name__=='__main__':
    for n in sys.argv[1:] or 'one two three'.split(): globals()[n]()
    from PIL import Image
    im=[Image.open(f'/tmp/plants/art/s{i}.png').convert('RGB') for i in (1,2,3)]; o=Image.new('RGB',(1210,844),'white'); [o.paste(q,(i*410,0)) for i,q in enumerate(im)]; o.save('/tmp/plants/art/studies.jpg',quality=90)
