"""the facts of a job as things on clear ground: things/<name>[.state][-night].png, three pixels a point. python3 things.py [px] [out/]"""
from ground import *
import json
SH='#4a5c9c'
def shade(t,shape,dx=-5,dy=1.2,k=.62):
    q=[np.float32(p) for p in crayon.several(shape)]
    for p in q: t.area(cv2.convexHull(np.float32(np.concatenate([p,p+[dx,dy]]))).reshape(-1,2),SH,strength=k,over=True,rough=.05,soft=.5)
def pay(t):
    X0,X1=15,315; y=30; q=[]
    for i in range(6): x=X0+50*i; q.append(ribbon([(x-3,y+(.8 if i%2 else -.8)),(x+53,y+(.8 if i%2 else -.8))],21))
    for p in q: shade(t,p,-5,2.0)
    for i,p in enumerate(q):
        x=X0+50*i; o=.8 if i%2 else -.8; t.area(p,'#ffcf52' if i%2==0 else '#fbe6a2',edge=.9,edge_colour='#7a4a3c',rough=.05); t.area(ribbon([(x-2,y+o+8.6),(x+52,y+o+8.6)],2.4),'#d99a34' if i%2==0 else '#dcb878',rough=.05)
        for j in range(0,11): 
            u=x+j*5
            if j%10: t.line([(u,y+o-10),(u,y+o-(4.6 if j==5 else 7.0))],.8,'#4a2433')
    for i in range(7): u=X0+50*i; t.line([(u,y-11),(u,y+2)],1.9,'#c2452e')
    for i in range(1,6): u=X0+50*i; t.area(oval(u,y+6.2,2.5,2.5),'#61708c',edge=.6); t.area(oval(u+.6,y+5.7,.9,.9),'#e6ecec')
def reach(t):
    y=30
    for i in range(1): t.area(ribbon([(4,y+4.5),(96,y+4.5)],4.5),SH,over=True,strength=.6,rough=.05)
    t.area(ribbon([(4,y),(96,y)],7.6),'#1f4684',edge=.7,edge_colour='#1c2a5e',rough=.03)
    for i in range(0,12):
        x=i*8.+2; t.area([(x-1,y+3.6),(x+4,y-3.6),(x+9,y-3.6),(x+4,y+3.6)],'#3f7ab8',edge=.5,edge_colour='#1c2a5e',rough=.03); t.line([(x+1.5,y+2),(x+5.5,y-2.2)],1.0,'#a9cdea')
    for x in (6,94): t.area(oval(x,y,5.0,6.2),'#2a5592',edge=.8,edge_colour='#1c2a5e'); t.line([(x-3,y+2),(x+.5,y-3.6)],1.1,'#a9cdea'); t.line([(x+.5,y+4),(x+3.4,y-1)],1.1,'#7fb0d8')
def now(t):
    c=12; p=[(c,48),(c-4.2,38),(c-4.2,5),(c+4.2,5),(c+4.2,38)]; shade(t,p,-6,1.5)
    t.area([(c-4.2,37),(c+4.2,37),(c,48)],'#f4d9ae',edge=.6,rough=.03); t.area([(c-1.5,44.2),(c+1.5,44.2),(c,48.4)],'#2a2342',rough=.02)
    t.area(box(c-4.2,9,8.4,28.5),'#cf3f33',edge=.8,rough=.05); t.area(box(c+1.2,9,1.7,28.5),'#f59a7a',rough=.03); t.area(box(c-4.2,9,2,28.5),'#8f2a35',rough=.03); t.area(box(c-4.2,3.5,8.4,6),'#fdf0d0',edge=.7)
def desk_day(t):                                                       # a day in the office: a plan on tracing paper, a set square
    q=turned([(-20,-15),(20,-15),(20,15),(-20,15)],29,28,-8); shade(t,q,-3,1); t.area(q,'#fbf3de',edge=.8,edge_colour='#8a92bd',rough=.03); T=lambda p:turned(p,29,28,-8)
    t.area(T([(-22,-15.5),(-17,-15.5),(-17,15.5),(-22,15.5)]),'#e6d8bd',edge=.7); g='#3f7a55'
    for a,c,r in ((-9,-7,4.6),(1,-9,3.6),(-10,6,3.8)): t.area(T(oval(a,c,r,r)),'#bcd79c',edge=.9,edge_colour=g,rough=.04); t.area(T(oval(a,c,.9,.9)),g)
    t.line(T([(-3,14),(-2,4),(7,-1),(19,-3)]),2.2,'#6fa3cf'); tr=T([(1,13),(19,13),(19,-6)]); shade(t,tr,-2,.8,.4); t.area(tr,'#f59a4a',edge=1,edge_colour='#8f3a2c',rough=.03); t.area(T([(9.5,10),(16,10),(16,3)]),'#fbf3de',edge=.7,edge_colour='#8f3a2c')
def home_day(t):                                                       # a day at home: her cup on its saucer
    x,y=29,28; shade(t,oval(x,y,20,20),-4,1); t.area(oval(x,y,20,20),'#f7ecd2',edge=.9,edge_colour='#6b7ab0',rough=.03); t.line(oval(x,y,16.6,16.6),1.2,'#2f62a0',closed=True)
    t.area(ribbon([(x+10,y-7),(x+19,y-13)],5.0),'#2f62a0',edge=.8,edge_colour='#1c2a5e'); t.area(oval(x-4,y+1,12.5,12.5),SH,over=True,strength=.5); t.area(oval(x,y,12.4,12.4),'#3f7ab8',edge=.9,edge_colour='#1c2a5e',rough=.03); t.area(oval(x,y,10,10),'#8f4a24',rough=.03); t.area(oval(x-2.4,y+2,6.5,5.5),'#b86a30',rough=.05); t.line([(x+2,y-7),(x+6,y-4),(x+7.6,y)],1.5,'#f0b878')
def site_day(t):                                                       # a day outside: rubber boots from above
    for x,tn in ((17,-7),(38,6)):
        F=lambda p:turned(p,x,28,tn); foot=F(curve([(-6,-4),(-7,-13),(-3.5,-20),(2.5,-20.5),(7,-14),(6.4,-4),(6,10),(0,14),(-6,10)],8,True)); shade(t,foot,-6,1.4)
        t.area(foot,'#2f7a62',edge=.9,edge_colour='#123038',rough=.04); t.area(F([(-5,-14),(-3,-18.4),(1,-18.8),(-1,-12),(-1.5,-5),(-4.6,-5)]),'#6fb48a',rough=.05); t.line(F([(-6,-6),(0,-8),(6,-6)]),1.1,'#173a44')
        t.area(F(oval(0,8,7.8,8.2)),'#3a8a6c',edge=1,edge_colour='#123038',rough=.03); t.area(F(oval(0,8,5.6,6)),'#123038',rough=.03)
WISH=dict(water=(lavender,(14,43,-46,1.35)),home=(flask,(31,32,-32,1.3)),money=(rule,(12,20,10,1.45)),train=(ticket,(32,32,-14,1.35)))
class Hollow:
    """catches the outlines of a drawn thing"""
    def __init__(s): s.p=[]
    def area(s,sh,*a,**k): s.p+=[np.float32(q) for q in crayon.several(sh)]
    def line(s,p,w,*a,**k): s.p.append(np.float32(ribbon(p,max(w,1.2))) if len(p)>1 else np.float32(p))
    def strokes(s,L): [s.line(q[0],q[1]*1.25) for q in L]
def hollow(polys,w,h,px,night,cut=None):
    """the deep print a thing has left: dark floor, darker under the edge that stands before the light, a lit rim on the other side. Reads on sand, stone, meadow and snow"""
    k=px*2; m=np.zeros((h*k,w*k),np.uint8)
    for p in polys:
        if len(p)>2: cv2.fillPoly(m,[np.int32(np.float32(p)*k*8)],1,cv2.LINE_8,3)
    m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((k,k),np.uint8)); nz=noise(h*k,w*k,5*k,3); d=(cv2.distanceTransform(m,cv2.DIST_L2,5)-cv2.distanceTransform(1-m,cv2.DIST_L2,5))/k+.5*nz
    if cut is not None: d=np.minimum(d,cv2.resize(cut,(w*k,h*k))*3)
    gy,gx=np.gradient(cv2.GaussianBlur(np.clip(d,-3,3),(0,0),.5*k)); s_=(gx*1.-gy*.15)*k                       # >0 at the left rim, <0 at the right one, where the light comes from
    ins=smooth(-.2,.5,d); edge=np.clip(1-np.abs(d-1.1)/2.0,0,1); wall=ins*edge*np.clip(-s_*1.3,0,1); far=ins*edge*np.clip(s_,0,1); rim=np.clip(1-np.abs(d+1.0)/1.2,0,1)*np.clip(.35+.75*np.abs(s_),0,1)
    fl,wa,ri=[rgb(c) for c in (('#8a5f68','#2f2f6c','#fff8e2') if not night else ('#0c1138','#04061c','#f0bd80'))]; A=np.zeros(d.shape,np.float32); C=np.zeros(d.shape+(3,),np.float32)
    for a_,c in ((rim*(.95 if not night else .8),ri),(ins*(.50 if not night else .72),fl),(far*.55,ri),(wall*.92,wa)):
        a_=np.clip(a_*(1+.30*noise(h*k,w*k,max(1,.7*k),9)),0,1); n=a_+A*(1-a_); C=(c*a_[...,None]+C*(A*(1-a_))[...,None])/np.maximum(n,1e-4)[...,None]; A=n
    return cv2.resize(np.dstack([C*A[...,None],A]),(w*px,h*px),interpolation=cv2.INTER_AREA)
def clear(q): return np.dstack([q[...,:3]/np.maximum(q[...,3:],1e-3),q[...,3]]).astype(np.float32)
def sprig(b,s,x,y,turn,k):
    """one stem of sea lavender, alone"""
    T=lambda p:turned(p,x,y,turn,k); 
    s.line(T([(0,0),(13,1),(27,-2),(37,1)]),1.8*k,'#47663a',end=.8*k)
    for u,sd in ((20,-1),(27,1),(32,-1)): s.line(T([(u,0),(u+6,sd*5)]),1.0*k,'#47663a')
    for i,(u,v) in enumerate(((26,-5.6),(23,-4),(33,5.6),(30,4),(38,-5.6),(35,-4),(39,1),(42,.6),(36,3))): s.area(oval(*T([(u,v)])[0],2.3*k,1.4*k,turn=turn+30*(-1)**i),('#74308f','#a852b8','#8f3fa6','#d08ada')[i%4],rough=0)
def wish(name,state,px,night):
    f,a=WISH[name]; H=Hollow(); f(None,H,*a); one=H.p if name!='water' else [np.float32(q) for q in H.p]
    if state=='no': return clear(hollow(one,64,64,px,night))
    def draw(t):
        P=Hollow(); g(None,P,*ga)
        for p in P.p:
            if len(p)>2: shade(t,p,-2.6,.6,.34 if name!='water' else .2)
        g(None,t,*ga)
    g,ga=(sprig,(12,50,-42,1.12)) if name=='water' and state=='part' else (f,a)
    im=crayon.Sheet(64,64,px=px,seed=3,inks=INKG,light=(1,-.1)).piece(draw,64,64); im=dusky(im) if night else im
    if state=='yes' or name=='water': return im
    Y,X=np.mgrid[0:64*px,0:64*px].astype(np.float32)/px; cut={'home':X*.9-Y*.6-9,'money':34-X+3,'train':36-X}[name]+1.6*noise(64*px,64*px,9*px,4); k=smooth(-.7,.7,cut)[...,None]
    q=hollow(one,64,64,px,night,-cut); a1=im[...,3:]*k; A=a1+q[...,3:]*(1-a1); return np.dstack([(im[...,:3]*a1+q[...,:3]*(1-a1))/np.maximum(A,1e-3),A]).astype(np.float32)
def sheet_(part,px,night):
    """her drawing paper on the ground: 370 wide, the sheet itself from x 9 to 363; its uneven edge repeats every 240 points"""
    H=dict(top=120,mid=240,foot=80)[part]; y0=dict(top=-120,mid=0,foot=0)[part]; k=px; Y,X=np.mgrid[0:H*k,0:370*k].astype(np.float32)/k; Y=Y+y0; r=random.Random(4)
    wav=lambda t,sd:sum(math.pi*0+ (.55/(n**.55))*np.sin(2*np.pi*n*t/240+random.Random(sd*31+n).uniform(0,6.28)) for n in (1,2,3,5,8,13,21,34))
    d=np.minimum(X-9-wav(Y,1),363+wav(Y,2)-X)
    if part=='top': d=np.minimum(d,Y+110-wav(X*240/370,3)-(X-185)*.006)
    if part=='foot': d=np.minimum(d,66+wav(X*240/370,5)+(X-185)*.008-Y)
    a=smooth(-.35,.35,d); q=np.random.default_rng(6).normal(size=(120*k,185*k)).astype(np.float32)
    def per(s1,s2): z=np.concatenate([q[-40*k:],q,q[:40*k]]); z=cv2.GaussianBlur(z,(0,0),sigmaX=s1*k/2,sigmaY=s2*k/2)[40*k:-40*k]; z/=z.std(); z=cv2.resize(np.concatenate([z[-2:],z,z[:2]]),(370*k,240*k+8),interpolation=cv2.INTER_LINEAR)[4:-4]; return z[(np.arange(H*k)+y0*k)%(240*k)]
    t=.018*per(30,30)+.007*per(1.6,.7); C=rgb('#fbf3de')*(1+t[...,None])*1.; e=np.clip(1-d/2.0,0,1)[...,None]; C=C*(1-.10*e)+rgb('#c9a67e')*.10*e
    def lay_(shift,soft,kk,col):
        d2=np.minimum(X+shift-9-wav(Y,1),363+wav(Y,2)-X-shift*.0+1.2)
        if part=='top': d2=np.minimum(d2,Y+108.6-wav(X*240/370,3)-(X-185)*.006)
        if part=='foot': d2=np.minimum(d2,66+3.4+wav(X*240/370,5)+(X-185)*.008-Y)
        return smooth(-soft,soft,d2)*kk
    sh=lay_(4.2,1.8,.62,0); grain=np.clip(1+.35*per(.8,.8),0,1.6); sh=np.clip(sh*grain,0,.85); im=np.dstack([np.clip(C,0,1),a]).astype(np.float32); col=rgb('#4a5c9c')
    if night: g=np.power(im[...,:3],2.2)*np.float32([.86,.66,.40]); im[...,:3]=np.power(g,1/2.2); col=rgb('#0a0f30')
    A=a+sh*(1-a); im=np.dstack([(im[...,:3]*a[...,None]+col*(sh*(1-a))[...,None])/np.maximum(A,1e-3)[...,None],A]).astype(np.float32)
    if part=='top':                                                            # a flat beach stone holds the corner
        def st(t): p=curve([(337,14),(349,10),(359,17),(361,30),(352,39),(339,38),(331,28)],8,True); shade(t,p,-8,2.0,.7); t.area(p,'#8d8f9e',edge=.9,edge_colour='#3a3c62',round=9,rough=.08); t.line([(334,26),(343,24),(352,27),(360,24)],1.6,'#e8dcc8'); t.area(curve([(341,15),(349,13),(355,18),(347,19)],6,True),'#c4c2c4',rough=.1,soft=.6)
        z=crayon.Sheet(370,120,px=px,seed=3,inks=INKG,light=(1,-.1)).piece(st,370,120); z=dusky(z) if night else z; A2=z[...,3:]+im[...,3:]*(1-z[...,3:]); im=np.dstack([(z[...,:3]*z[...,3:]+im[...,:3]*im[...,3:]*(1-z[...,3:]))/np.maximum(A2,1e-3),A2]).astype(np.float32)
    return im
SIZE={'pay':(pay,330,64),'reach':(reach,100,64),'now':(now,24,64),'desk-day':(desk_day,56,56),'home-day':(home_day,56,56),'site-day':(site_day,56,56)}
def write(out,px=3):
    os.makedirs(out,exist_ok=True); sv=lambda im,n: Image.fromarray(np.uint8(np.clip(im,0,1)*255+.5)).save(f'{out}/{n}.webp',quality=88,method=6,exact=False)
    for n,(f,w,h) in SIZE.items(): im=crayon.Sheet(w,h,px=px,seed=3,inks=INKG,light=(1,-.1)).piece(f,w,h); sv(im,n); sv(dusky(im),n+'-night')
    for n in WISH:
        for st in ('yes','part','no'):
            for ni in (False,True): sv(wish(n,st,px,ni),f'{n}-{st}'+('-night' if ni else ''))
    for n in ('top','mid','foot'):
        for ni in (False,True): sv(sheet_(n,px,ni),'paper-'+n+('-night' if ni else ''))
    json.dump({'paper':{'wide':370,'top':120,'mid':240,'foot':80,'sheet_from':9,'sheet_to':363,'words_from':33,'words_to':339,'first_line':58,'how':'top once, mid repeated, foot once; the stone lies at x 331..361, y 10..39 of the top'},'pay':{'size':[330,64],'x40000':15,'x100000':315,'points_per_10000':50,'middle_y':30},'reach':{'size':[100,64],'caps':12,'repeat':[16,80],'middle_y':30,'how':'border-image: keep 12 points at each end, repeat the 80 between them (its twist repeats every 8). Lay the middles of the two knots, 6 points from each end, on from and to.'},
      'now':{'size':[24,64],'tip':[12,48],'how':'x of the tip on 52000: 15+300*(52000-40000)/60000 = 75; the pencil lies across the rule'},'days':{'size':[56,56],'names':['desk-day','home-day','site-day']},'wishes':{'size':[64,64],'water':'sea lavender','home':'her flask','money':'folding rule','train':'ticket','states':['yes','part','no']}},open(out+'/things.json','w'),indent=1)
if __name__=='__main__': a=sys.argv[1:]; write(([x for x in a if '/' in x] or ['/tmp/nora/views/things'])[0],int(([x for x in a if x.isdigit()] or [3])[0]))
