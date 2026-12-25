"""The terrace as he stands there, upright: ground(v), then every living thing at its place."""
from plants import *
AT={'bougainvillea':(56,312,0),'strelitzia':(37,282,0),'geranium':(-6,176,91),'lavender':(-6,231,91),'caper':(0,206,40),'passion':(166,302,0),'monstera':(232,372,16),'lemon':(160,230,0),'aloe':(230,188,16),'can':(164,126,0)}
STATE={'aloe':'thirsty','bougainvillea':'thirsty','lemon':'thirsty','monstera':'thirsty'}
ORDER='bougainvillea passion caper lavender strelitzia geranium lemon aloe can'.split()       # far to near; the monstera stands behind the wall
def eye(): t=rad(28); return Eye((250,0,165),(250-math.sin(t)*300,math.cos(t)*300,165),61.1,sun=(-157,23),mid=(195,340))
def tiles(v,x0,x1,y0,y1,z,seed,cols,k=30):
    R=np.random.default_rng(seed); e=v.e; dep=lambda x,y:(np.array([x,y,0])-e.at)@e.fwd
    for y in np.arange(y1-k,y0-k,-k):
        for x in np.arange(x0,x1,k):
            a,b=max(y,y0),min(x+k,x1)
            if min(dep(x,a),dep(b,a),dep(x,y+k),dep(b,y+k))<70: continue
            q=e.p([(x+.7,a+.7,z),(b-.7,a+.7,z),(b-.7,y+k-.7,z),(x+.7,y+k-.7,z)])
            if q[:,0].max()<-10 or q[:,0].min()>v.s.w+10 or q[:,1].min()>v.s.h+12: continue
            c=mix(cols[int(R.integers(len(cols)))],cols[0],.45); v.s.area(q,hexa(c) if not isinstance(c,str) else c,along=R.uniform(-12,12)+4,size=max(3,np.ptp(q[:,1])*.28),gaps=.0,tones=2)
from world import hexa
def ground(v,mon=None):
    s,e=v.s,v.e; p=lambda q:e.p(near(e,q) if len(q)<=4 else q); R=np.random.default_rng(3); X=900; Z=e.mid[1]; g=lambda q:[(x*max(1,s.w/260),Z+(y-340)*max(1,s.h/900)) for x,y in q]; fl=lambda P,c,z=0,**k:v.flat(P,c,z,**k)
    s.sky(0,Z+32,('#1c5796','#2465a5','#2c70ae','#3a80bc','#9fcbe2','#fbe6c2'),size=22,gaps=.012)
    s.hills([g([(-10,338),(30,330),(70,336),(120,326),(200,334),(270,331)]),g([(-10,352),(40,346),(90,353),(200,344),(270,350)])],Z+130,near='#7f9a62',far='#8fb0dc')
    s.area(box(-10,Z+22,s.w+20,s.h-Z),'#a9b36c',size=10)
    C=('#b9b861','#8fae5a','#cdb46a','#7d9f58','#c9c27a','#a3b765'); k=max(1,s.w/390)      # fields, hedges and scattered trees, no place one could name
    for i in range(11):
        y=Z+24+i*i*3.4*k; h=(9+i*7)*k; x=-20-R.uniform(0,60)*k
        while x<s.w+20 and y<s.h: w=R.uniform(70,150)*k*(1+i*.22); s.area([(x,y),(x+w,y-R.uniform(0,3)),(x+w+h*.6,y+h),(x+h*.6,y+h)],C[int(R.integers(6))],size=5+i*2,along=float(R.uniform(-4,4)),gaps=.03); x+=w*.96
    for i in range(int(26*k)):
        t=R.random()**1.8; y=Z+26+t*230*k; h=(7+30*t)*k; x=R.uniform(-10,s.w+10); s.area(oval(x+h*.35,y+1,h*.55,h*.13),'#5d7450',under=False,gaps=.05,op=.6); q=lump(x,y-h*.62,h*R.uniform(.9,1.3),h*.72,seed=i,rough=.2); T=(('#3f6a3c','#6f9148','#a3bb66'),('#4a6d50','#7f9c70','#b4c598'),('#4b6f3a','#86a04a','#bcc56c'))[i%3]
        if h>16: s.line([(x-h*.03,y),(x+h*.05,y-h*.3),(x-h*.05,y-h*.5)],h*.09,'#5c4636')
        s.area(q,T[0],size=max(2,h*.2)); m=int(14+h*3); A=R.uniform(0,6.28,m); D=np.sqrt(R.random(m)); u,w=np.cos(A)*D,np.sin(A)*D; o=np.argsort(-w-u*.3)[::-1]; L_=-(u*.6+w)+R.normal(0,.35,m); s.dabs(np.c_[x+u*h*.62,y-h*.62+w*h*.4][o],max(2.5,h*.15),max(1.2,h*.07),np.array([rgb(T[int(np.clip(1+l*1.3,0,2))]) for l in L_[o]]),R.uniform(-70,30,m))
    # west wall, the room behind the door first
    x0,x1,zd=DOOR; W=WALL_Y; s.area(p([(x0-6,W,14),(x1+50,W,14),(x1+50,W,zd+6),(x0-6,W,zd+6)]),'#274a68',size=12,gaps=0)
    s.area(p([(x0,W,16),(x1+20,W,16),(x1+20,W+110,16),(x0-40,W+110,16)]),'#9c5536',size=6,gaps=0); s.area(p([(x0-40,W+110,16),(x1+60,W+110,16),(x1+60,W+110,250),(x0-40,W+110,250)]),'#35607c',size=10,gaps=0)
    s.area(p([(x0-26,W+109,120),(x0+12,W+109,120),(x0+12,W+109,215),(x0-26,W+109,215)]),'#ffe3a0',gaps=0); s.line(p([(x0-7,W+109,120),(x0-7,W+109,215)]),2,'#35607c',smooth=False)
    s.area(p([(x0+4,W,16.2),(x1,W,16.2),(x1+10,W+44,16.2),(x0+20,W+44,16.2)]),'#e8955a',size=4,gaps=.03)      # the sun that comes in
    if mon: mon()
    for q in ([(x0-16,zd),(x1+16,zd),(x1+16,TOP),(x0-16,TOP)],[(0,0),(x0,0),(x0,TOP),(0,TOP)],[(x1,0),(X,0),(X,TOP),(x1,TOP)],[(x0-30,zd+3),(x1+40,zd+3),(x1+40,TOP),(x0-30,TOP)]): s.area(p([(x,W,z) for x,z in q]),'#fcf2df',size=15,tones=2,gaps=0,along=3)
    n=110; q=np.c_[R.uniform(4,180,n),R.uniform(24,320,n)]; s.dabs(p(np.c_[q[:,0],np.full(n,W),q[:,1]]),R.uniform(10,30,n),R.uniform(3,7,n),np.array([rgb(('#fff9ea','#f6e8d2','#f1e6e6','#fdeccb')[i%4]) for i in range(n)]),R.uniform(-12,8,n))
    s.area(p([(0,W,0),(x0-2,W,0),(x0-2,W,20),(0,W,20)]),'#d9a05a',size=5,gaps=.0)
    s.line(p([(-6,W,TOP+3),(X,W,TOP+3)]),6*e.size((130,W,TOP)),'#c65f35',smooth=False); s.line(p([(-6,W,TOP+5.5),(X,W,TOP+5.5)]),2.2*e.size((130,W,TOP)),'#eea06a',smooth=False)
    for a,b in (((x0,14),(x0,zd)),((x0-3,zd),(x1+3,zd)),((x1,14),(x1,zd))): s.line(p([(a[0],W-1,a[1]),(b[0],W-1,b[1])]),6*1.1,'#1f6a62',smooth=False); s.line(p([(a[0]-1.5,W-1,a[1]),(b[0]-1.5,W-1,b[1]+1)]),2,'#5fae9c',smooth=False)
    # the pipe, its brackets; the tap
    s.line(p([(174,W-3,16),(174,W-3,TOP-6)]),2,'#93a2dd',smooth=False); s.line(p([(167,W-5,4),(167,W-5,TOP)]),7.5,'#b9713f',smooth=False); s.line(p([(165.4,W-5,4),(165.4,W-5,TOP)]),2.4,'#efb77c',smooth=False)
    for z in (60,150,250): s.line(p([(161,W-5,z),(173,W-5,z)]),3,'#7a4530',smooth=False)
    # floor
    fl(B(0,-160,X,W),'#a5462f',size=16)
    tiles(v,0,x0+26,-160,W,0,5,('#dc7842','#e88d52','#cf6638','#e59a5e','#c95f3c','#f0a468'))
    # parapet and railing
    H=58; s.area(p([(0,-160,0),(0,W,0),(0,W,H),(0,-160,H)]),'#c3c9ec',size=10,gaps=0,tones=2); n=36; q=np.c_[np.zeros(n),R.uniform(-60,310,n),R.uniform(8,54,n)]; s.dabs(p(q),R.uniform(10,22,n),4,np.array([rgb(('#cfd3f0','#b8c0e8','#d8d6ea')[i%3]) for i in range(n)]),R.uniform(20,34,n))
    fl(Polygon([(0,-160),(20,-160),(44,W),(0,W)]),'#7d3350',.1,op=.6); s.area(p([(0,-160,H),(0,W,H),(-16,W,H),(-16,-160,H)]),'#fff4dd',gaps=0)
    for y in range(-155,int(W),13): s.line(p([(-6,y,H),(-6,y,90)]),1.8,'#1f5a55',smooth=False); fl(Polygon([(24+(y-60)*.02,y),(26,y+2),(58,y+82),(55,y+82)]),'#7d3350',.1,op=.4,size=2)
    for y in (H+6,90): s.line(p([(-6,-160,y),(-6,W,y)]),3.2 if y==90 else 2,'#1f5a55',smooth=False)
    s.line(p([(-7,-160,91.4),(-7,W,91.4)]),1.1,'#79b8a8',smooth=False)
    # the step
    x0,x1,y0,h=STEP; x1=X; Q=[(x0,y0),(x1,y0),(x1,W),(x0,W)]; fl(Polygon([(x0+4,W-2),(x0-0,y0),(x0+6,y0+40),(x0+12,W)]),'#7d3350',.1); s.area(p([(x0,y0,0),(x0,W,0),(x0,W,h),(x0,y0,h)]),'#fff0d2',gaps=0,size=6); s.area(p([(x0,y0,0),(x1,y0,0),(x1,y0,h),(x0,y0,h)]),'#fae3c0',gaps=0,size=8)
    s.area(p([(x0,y0,h),(x1,y0,h),(x1,W,h),(x0,W,h)]),'#b0523a',gaps=0,size=10); tiles(v,x0,x1,y0,W,h,8,('#e58f58','#eda066','#dd8450','#f2ae74'),26); s.line(p([(x0,W,h),(x0,y0,h),(x1,y0,h)]),3,'#ffd9a6',smooth=False)
    tiles(v,x0+26,X,-160,y0-1,0,9,('#dc7842','#e88d52','#cf6638','#e59a5e'))
    for i in range(26): x,y=R.uniform(196,300),R.uniform(196,312); fl(Polygon(ov(x,y,R.uniform(5,13),R.uniform(4,9),i,.3)).intersection(B(x0+2,y0,x1,W)),'#7d3350',h+.1,op=.42)      # half shade under the bougainvillea
def man(v,px,py,k=.74,w=.64):
    "his long shadow with hat and can; px, py: where the crown of the hat falls; he himself stands beyond the lower edge"
    U=lambda q:Polygon(curve(q,5,True)); r_=lambda q,a,b=None:Polygon(ribbon(curve(q),a,b))
    b=[U([(-13,20),(-14,95),(-18,134),(-9,146),(0,148),(9,146),(18,134),(14,95),(13,20)]),Polygon([(-6.5,140),(6.5,140),(6.5,160),(-6.5,160)]),U([(-9,154),(-11,163),(-9,172),(9,172),(11,163),(9,154),(0,150)]),U([(-27,167),(-12,172),(12,172),(27,167),(22,163),(0,164),(-22,163)]),Polygon([(-13,168),(-11.5,184),(-4,187),(4,185.5),(11.5,184),(13,168)]),
       r_([(-13,137),(-27,128),(-44,134)],9.5,6.5),r_([(14,140),(28,122),(14,102)],8.5,6),Polygon([(-59,88),(-31,88),(-33,113),(-57,113)]),r_([(-56,112),(-53,129),(-45,134),(-37,129),(-34,112)],3.4),r_([(-57,94),(-68,102),(-79,119)],5.4,3.8),Polygon([(-86,115),(-77,124),(-73,119),(-82,110)])]
    P=unary_union([q.buffer(.3) for q in b]); d,n=v.d,v.n; X,Y,_=v.e.on(px,py); x,y=X-d[0]*183*k,Y-d[1]*183*k; f=lambda u,z:(x+n[0]*u*w+d[0]*z*k,y+n[1]*u*w+d[1]*z*k)
    Q=Polygon([f(*q) for q in P.exterior.coords]); H=[Polygon([f(*q) for q in h.coords]) for h in P.interiors]; Q=Q.difference(unary_union(H)) if H else Q
    v.flat(Q.intersection(B(0,-160,STEP[0]-1,320)),'#74304f',.2,op=.78,size=2.2,along=-42,gaps=0,ratio=3)
def sparrow(v,at,w): x,y=v.e.p([at])[0]; m=v.e.size(at); v.flat(Polygon(ov(at[0]+5,at[1]+6,7,3,1,.1)),'#7d3350',at[2]+.1,op=.6); v.s.bird('sparrow',x,y,w*m,flip=True)
def shears(v,at):
    x,y,z=at; f=lambda q:v.e.p(np.c_[x+np.asarray(q)[:,0],y+np.asarray(q)[:,1],np.full(len(q),z+.6)]); s=v.s; m=v.e.size(at); T=lambda q:.72*np.asarray(q)@np.array([[.93,.37],[-.37,.93]])
    s.area(f(T([(-22,-7),(20,-4),(20,3),(-22,7)])+(3,3)),'#7d3350',op=.5,gaps=.1)
    for sg in (1,-1): s.line(f(T(curve([(0,0),(-8,sg*4),(-22,sg*5.5)]))),3.2*m*.62,'#c5281f'); s.line(f(T(curve([(0,0),(-8,sg*4),(-20,sg*5.5)])+(0,.6))),.9*m*.6,'#ff8f70')
    s.area(f(T([(-1,-2),(8,-4.5),(17,0),(8,1.2),(0,2)])),'#a9c6cf',gaps=0); s.area(f(T([(0,1),(8,1.5),(15,4),(6,4.4)])),'#4f7484',gaps=0); s.area(f(T(ov(0,0,1.8,1.8))),'#f4e2a8',gaps=0)
def tap(v,at,k=1.7):
    f0=v.at(at); f=lambda q:f0(np.asarray(q,float)*k); s=v.s; m=v.m*k; v.flat(Polygon(ov(at[0]+17,at[1]+2,20,15,3,.25)),'#6d2a2c',.1,op=.7)
    s.line(f([(6,-5),(15,-10)]),3*m,'#8d97d6'); s.line(f(curve([(-3,5),(4,5),(8,2),(8,-5)])),4*m,'#a8742c'); s.line(f(curve([(-3,6),(4,6),(7,3)])),1.4*m,'#f3d285'); s.line(f([(3,6),(3,11)]),2*m,'#a8742c'); s.line(f([(-2,11.5),(8,11.5)]),2.6*m,'#c5281f'); s.area(f(ov(-3,5,2,4)),'#8a5a26',gaps=0); s.area(f(ov(8,-9,1,1.7)),'#bfe4ff',gaps=0)
def draw(v,k,state=None,seed=0): globals()[k](v,state or STATE.get(k,'fine'),AT[k],seed)
def words(s):
    s.words('Plants',font('Inknut Antiqua',600),50,24,90,'#fff6e2'); s.words('Four want water. The aloe first,\nit has waited two days.',font('Alegreya Sans',500),17.5,26,121,'#fff6e2',lead=1.25)
def whole(px,out):
    s=Sheet(390,844,px=px,seed=2); v=View(s,eye()); ground(v,lambda:draw(v,'monstera')); tap(v,(1,166,24)); man(v,134,722)
    v1,v2=View(s,v.e,'shade'),View(s,v.e,'body')
    for w in (v1,v2):
        for k in ORDER: draw(w,k)
    shears(v,v.e.on(338,778,16)); sparrow(v,v.e.on(236,768,16),13); words(s); s.save(out)
if __name__=='__main__': whole(float(sys.argv[1]),sys.argv[2])
