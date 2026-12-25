"""What she carries, and the ground it lies on: the same things on all 34 pages. One eye looks down at them, one low sun (V.sun: 1 right, -1 left)."""
import sys,json,math,random
sys.path.insert(0,'/tmp/nora/views/make')
from scene import *
from PIL import ImageFont
from world import font as fontfile
FACTS={j['id']:j for j in json.load(open('/tmp/nora/views/make/facts.json'))}
HANDW=('Delicious Handrawn',400)
class V:
    """one view: phone 390 x 1900 or desk 1440 x 900"""
    def __init__(v,desk,sun=1,words='#fff6e0'):
        v.desk=desk; v.w,v.h=(1440,900) if desk else (390,1900); v.sun=sun; v.g=490 if desk else 636
        v.sky=words
    def __call__(v,p,d): return d if v.desk else p
def wide(t,f,size): return ImageFont.truetype(fontfile(f[0],f[1]),200).getlength(t)*size/200
def wrap(t,f,size,w):
    out=[];l=''
    for a in t.split():
        if l and wide(l+' '+a,f,size)>w: out.append(l); l=a
        else: l=(l+' '+a).strip()
    return out+[l]
def lines(s,t,f,size,x,y,w,c,lead=1.32,**k):
    for a in wrap(t,f,size,w): s.words(a,f,size,x,y,c,**k); y+=size*lead
    return y
B9=(FONT,900); B7=(FONT,700)
def cast(s,v,q,d=7,e=5,k=.62): s.area([(a-v.sun*d,b+e) for a,b in q],'#27305e',strength=k,soft=1.4,over=True)
def lie(v,x,y,w,h,t=0,D=None):
    """the four corners of a sheet on the ground, far left first: what lies further off draws in towards the middle; at her feet one looks straight down"""
    D=D or (v(760,1900)+max(0,y-v(650,520))*v(1.9,3)); cx=v.w/2; f=lambda a:a+(cx-a)*h/D*1.0
    n=math.tan(math.radians(t)); q=[(f(x),y),(f(x+w),y),(x+w,y+h),(x,y+h)]; return [(a,b+(a-x-w/2)*n) for a,b in q]
def at(q,u,w):
    a=np.array(q,float); return tuple((a[0]*(1-u)+a[1]*u)*(1-w)+(a[3]*(1-u)+a[2]*u)*w)
def thick(s,q,c,d=3.5): s.area([q[3],q[2],(q[2][0],q[2][1]+d),(q[3][0],q[3][1]+d)],c,edge=.5)
def tidy(t): return t.replace(' ','  ')
def turned(x,y,w,h,t=0,j=0):
    c,n=math.cos(math.radians(t)),math.sin(math.radians(t)); X,Y=x+w/2,y+h/2
    return [(X+a*c-b*n,Y+a*n+b*c) for a,b in((-w/2+j,-h/2),(w/2-j,-h/2),(w/2,h/2),(-w/2,h/2))]
# ------------------------------------------------------------ sky
def streak(s,x,y,w,h,c,seed,k=.8):
    r=random.Random(seed); n=11
    up=[(x+w*(i/n-.5),y-h*math.sin(math.pi*i/n)**.7*r.uniform(.4,1)) for i in range(n+1)]; dn=[(x+w*(i/n-.5),y+h*.45*math.sin(math.pi*i/n)*r.uniform(.2,1)) for i in range(n,-1,-1)]
    s.area(np.array(curve(up,5)).tolist()+np.array(curve(dn,5)).tolist(),c,along=-3,rough=.3,soft=2.4,strength=k)
def heaven(s,v,hz,top,mid,low,hot,at,clouds,seed=1,reach=1.):
    """top under the words stays deep; hot glows round at"""
    ax,ay=at; Q=v.w*.85 if not v.desk else 620
    def f(x,y):
        t=np.clip(y/hz,0,1); c=mix(mix(top,mid,np.clip(t*1.35,0,1)),low,np.clip((t-.66)*2.7,0,1))
        a=np.clip(1-np.hypot((x-ax)/(Q*reach),(y-ay)/(hz*.42*reach)),0,1); return mix(c,hot,np.clip(a*1.15-.1,0,.92))
    s.area(box(0,0,v.w,hz+3),f,along=-9,mark=1.5,length=34,rough=.05)
    r=random.Random(seed)
    for i in range(v(7,16)):
        y=hz*r.uniform(.70,.96); w=r.uniform(90,240)*v(1,1.5); streak(s,r.uniform(0,v.w),y,w,r.uniform(3,8),r.choice(clouds),seed*50+i,.75)
    for i in range(v(3,7)): streak(s,r.uniform(0,v.w),hz*r.uniform(.03,.5),r.uniform(160,300)*v(1,1.6),r.uniform(6,11),mix(top,mid,.75+.2*r.random()),seed*70+i,.55)
# ------------------------------------------------------------ grounds: from y0 (far, fine) to the foot (at her feet)
def depth(v,y,y0): return np.clip((y-y0)/v(230,330),0,1)*.85+.15
def turf(s,v,y0,edge,base,cols,seed=1,frost=.3,n=1.0):
    A=[(x,y0+edge(x)) for x in np.linspace(-5,v.w+5,60)]; B,C=base
    s.area(A+[(v.w+5,v.h+5),(-5,v.h+5)],lambda x,y:mix(B,C,np.clip(.5+.45*np.sin(x/61+np.sin(y/47)*1.7)*np.sin(y/39+x/170),0,1)),along=80,length=22,mark=1.3)
    r=random.Random(seed); L=[]; N=int(v.w*(v.h-y0)/62*n)
    ys=sorted(r.uniform(y0-2,v.h+22) for _ in range(N))
    for y in ys:
        x=r.uniform(-6,v.w+6); y=max(y,y0+edge(x)); k=float(depth(v,y,y0)); l=k*r.uniform(11,25); a=r.gauss(-.12,.5); b=.5+.5*math.sin(x/61+math.sin(y/47)*1.7)*math.sin(y/39+x/170)
        c=FROST if r.random()<frost*(b if b>.45 else .15) else r.choice(cols)
        L.append(([(x,y),(x+a*l*.35,y-l*.6),(x+a*l,y-l*(.95-.3*abs(a)))],.5+1.25*k*r.uniform(.6,1.2),c,.25))
    s.strokes(L)
def boards(s,v,y0,cols,seed=1,step=(44,58),frost=1.,nails=(34,)):
    """planks across, as on a small bridge over a ditch"""
    r=random.Random(seed); y=y0; s.area(box(-5,y0-1,v.w+10,v.h-y0+9),'#33264a'); i=0
    while y<v.h+4:
        k=float(depth(v,y,y0)); h=max(9,r.uniform(*step)*k); c=r.choice(cols); q=[(-5,y+r.uniform(-.8,.8)),(v.w+5,y+r.uniform(-.8,.8)),(v.w+5,y+h-2.4),(-5,y+h-2.2)]
        s.area(q,c,along=0,length=36,edge=.4); s.line([(-5,y+1.1),(v.w*.5,y+1.5),(v.w+5,y+1.1)],1.4*k+.3,tone(c,.42)); L=[]
        for j in range(int(v.w/20)):
            u=r.uniform(-10,v.w); w=r.uniform(20,80); a=y+h*r.uniform(.15,.86); L.append(([(u,a),(u+w*.5,a+r.uniform(-1.4,1.4)),(u+w,a+r.uniform(-1,1))],r.uniform(.5,1.1)*k+.2,r.choice((tone(c,-.4),tone(c,-.28),tone(c,.3))),.2))
        s.strokes(L)
        if r.random()<.6*v.w/390:
            u=r.uniform(10,v.w-10); a=y+h*r.uniform(.35,.65)
            for q_ in(1,1.9): s.line([(u+5*q_*k*math.cos(t),a+2*q_*k*math.sin(t)) for t in np.linspace(0,6.28,14)],.8,tone(c,-.45),closed=True)
        for n_ in range(int(v.w/60*frost)):
            u=r.uniform(-5,v.w); w=r.uniform(14,70); d=r.uniform(2,6)*k; s.area([(u,y),(u+w,y),(u+w*.8,y+d*.6),(u+w*.45,y+d),(u+w*.15,y+d*.7)],FROST,rough=.45,strength=.85)
        for u in nails:
            for u in(u,v.w-u): s.area(oval(u+r.uniform(-2,2),y+h*.5,2.1*k+.4,1.7*k+.3),DARK); s.line([(u+1,y+h*.5+3),(u+1,y+h*.9)],.8,'#6f3a34',end=.2)
        y+=h; i+=1
def decking(s,v,y0,cols,seed=1,step=30):
    """long boards running away from her: the deck of the bath"""
    r=random.Random(seed); X=v.w/2; s.area(box(-5,y0-1,v.w+10,v.h-y0+9),'#5a4a5c'); far=v(.62,.8); near=1.
    W=v.w/2/far+60; u=-W; yk=y0+v(260,300)
    while u<W:
        c=r.choice(cols); e=u+step-2.0; P=lambda a:[(X+a*far,y0),(X+a*(far+near)/2*1.03,(y0+yk)/2),(X+a,yk),(X+a,v.h+5)]
        A,B_=P(u),P(e)
        if B_[0][0]>-20 and A[0][0]<v.w+20 or B_[-1][0]>0 and A[-1][0]<v.w:
            s.area(A+B_[::-1],c,along=90-math.degrees(math.atan2(u*(1-far),yk-y0))*.0,length=36); s.line(A,1.1,'#fff3dc',smooth=False); L=[]
            for j in range(int((v.h-y0)/46)):
                y=r.uniform(y0,v.h); f=far+(1-far)*min(1,(y-y0)/(yk-y0)); a=r.uniform(u+4,e-4); l=r.uniform(20,80); g=far+(1-far)*min(1,(y+l-y0)/(yk-y0)); L.append(([(X+a*f,y),(X+a*g,y+l)],r.uniform(.5,1),r.choice((tone(c,-.3),tone(c,-.2),tone(c,.35))),.2))
            s.strokes(L); y=y0+r.uniform(30,260)
            while y<v.h:
                f=far+(1-far)*min(1,(y-y0)/(yk-y0)); s.line([(X+u*f,y),(X+e*f,y)],1.3,'#4a3a52')
                for d in(-6,6):
                    for a in(.25,.75): s.area(oval(X+lerp(u,e,a)*f,y+d,1.3,1.1),'#6a5a66')
                y+=r.uniform(330,520)
        u+=step
    for i in range(int(v.w*(v.h-y0)/9000)):
        x,y=r.uniform(0,v.w),r.uniform(y0,v.h); w=r.uniform(8,30); s.area(oval(x,y,w,w*.35),'#dff0f2',rough=.5,soft=2,strength=.5)
def sandy(s,v,y0,edge,cols,seed=1,stones=1.,snow=0):
    A=[(x,y0+edge(x)) for x in np.linspace(-5,v.w+5,50)]
    s.area(A+[(v.w+5,v.h+5),(-5,v.h+5)],lambda x,y:mix(cols[0],cols[1],np.clip(.5+.5*np.sin(y/23+np.sin(x/57)*1.9),0,1)),along=3,length=24,mark=1.2)
    r=random.Random(seed); L=[]
    for i in range(int(v.w*(v.h-y0)/520)):
        x,y=r.uniform(-10,v.w),r.uniform(y0,v.h); 
        if y<y0+edge(x)+3: continue
        k=float(depth(v,y,y0)); w=r.uniform(12,40)*k; L.append(([(x,y),(x+w*.5,y-2.2*k),(x+w,y+r.uniform(-1,1))],1.3*k+.3,r.choice((cols[2],cols[2],cols[3])),.2))
    s.strokes(L); P=[]
    for i in range(int(v.w*(v.h-y0)/6200*stones)):
        y=y0+(v.h-y0)*r.random()**1.3; x=r.uniform(0,v.w)
        if y>y0+edge(x)+6: P.append((y,x))
    for y,x in sorted(P):
        k=float(depth(v,y,y0)); a=r.choice((3,4,5,6,7,9,13))*k*1.1+1; s.area(oval(x-v.sun*a*.6,y+a*.4,a*1.2,a*.55),'#4a4468',strength=.55,over=True,soft=1); s.stone(r.choice(('granite','gneiss','slate','ochre','granite','marble')),x,y,a,a*r.uniform(.6,.8),r.uniform(-30,30),seed=r.randrange(999),shadow=False)
    if snow:
        for i in range(int(v.w*(v.h-y0)/7000*snow)):
            x,y=r.uniform(0,v.w),r.uniform(y0+8,v.h); w=r.uniform(12,50)*float(depth(v,y,y0)); s.area(curve([(x-w,y),(x-w*.3,y-w*.3),(x+w*.6,y-w*.22),(x+w,y+w*.05),(x+w*.2,y+w*.25),(x-w,y)],5),'#cfe0ee',rough=.3)
def snowy(s,v,y0,edge,cols,seed=1):
    A=[(x,y0+edge(x)) for x in np.linspace(-5,v.w+5,50)]
    s.area(A+[(v.w+5,v.h+5),(-5,v.h+5)],lambda x,y:mix(cols[0],cols[1],np.clip(.5+.5*np.sin(y/71+np.sin(x/83)*2.1+x/190),0,1)),along=8,length=26,mark=1.4)
    r=random.Random(seed)
    for i in range(int((v.h-y0)/26*v.w/390)):
        x,y=r.uniform(-20,v.w),r.uniform(y0+14,v.h); w=r.uniform(40,130)*float(depth(v,y,y0)); s.area(curve([(x-w,y),(x-w*.3,y-w*.07),(x+w*.4,y-w*.05),(x+w,y+2),(x+w*.3,y+w*.07),(x-w*.4,y+w*.05),(x-w,y)],5),r.choice((cols[2],cols[2],cols[3])),soft=3,rough=.2,strength=.6)
    for i in range(int(v.w/60)):      # what lies on it: spruce needles, birch seed, a twig
        x,y=r.uniform(0,v.w),r.uniform(y0+30,v.h); l=r.uniform(10,26); a=r.uniform(0,6); s.line([(x,y),(x+l*math.cos(a),y+l*.6*math.sin(a))],1.1,'#4f4048',end=.3)
def fringe(s,pts,h,cols,seed=1,n=9,wide=1.):
    r=random.Random(seed); L=[]
    for x,y,k in pts:
        for i in range(n):
            a=r.uniform(-.5,.4); l=h*k*r.uniform(.5,1.05); u=x+r.uniform(-6,6)*k*wide; L.append(([(u,y+r.uniform(-1,2)),(u+a*l*.25,y-l*.6),(u+a*l*.8,y-l)],1.5*k+.25,r.choice(cols),.25))
    s.strokes(L)
# ------------------------------------------------------------ her things
def T(v): return 40000,100000
def pay(s,v,j,x,y,w,h):
    """her plan sheet, on it the folding rule: forty to a hundred thousand, the same on all 34; red survey tape for this job, her blue pencil at 52,000"""
    q=lie(v,x,y,w,h,-.6); cast(s,v,q,7,7); s.area(q,'#fbf3df',along=1,length=30,edge=.7,edge_colour='#8f7f78')
    A,B,C,D=at(q,.965,-.03),at(q,1.02,-.02),at(q,1.02,1.03),at(q,.965,1.04); s.area([A,B,C,D],'#efe0c0',along=88,edge=.7); s.area([at(q,.955,0),at(q,.968,0),at(q,.968,1),at(q,.95,1)],'#8a7a80',strength=.55,over=True,soft=1); s.line([at(q,.985,0),at(q,.985,1.01)],2,'#fffdf4'); s.area(oval(*at(q,.993,1.035),v(8,9),3.4),'#d9c49c',edge=.7); s.line(curve([at(q,.98,1.035),at(q,.993,1.02),at(q,1.005,1.035),at(q,.993,1.045)],5),.8,'#7a6a60')
    r=random.Random(len(j['id'])); X=lambda n:x+17+(n-40000)/60000*(w-34)
    # the plan itself, thin, in the right upper corner: what she would draw for them
    a,b=x+w-118,y+h*.67
    for i in range(5): s.line(curve([(a-4+i*5,b+3+i*6),(a+24,b+8+i*5.4),(a+48,b+1+i*7),(a+80,b+6+i*5)],6),.7,'#7fa7bd')
    for i in range(9): u,z,g=a+8+r.random()*66,b+4+r.random()*26,r.uniform(3,6.5); s.area(oval(u,z,g),r.choice(('#a9c178','#c9a45a','#86a878')),edge=.55,edge_colour='#3f5f4a',strength=.85); s.line([(u-g*.7,z),(u+g*.7,z)],.4,'#3f5f4a'); s.line([(u,z-g*.7),(u,z+g*.7)],.4,'#3f5f4a')
    ry=y+h*.47; rh=21; Q=box(x+9,ry,w-18,rh); cast(s,v,Q,3.5,4,.6); s.area(Q,'#f3b63c',along=0,length=26,edge=.8,edge_colour='#6b4326')
    s.line([(x+10,ry+1.2),(x+w-10,ry+1.2)],1.3,'#ffe29a')
    for n in range(40,101):
        u=X(n*1000); l=9 if n%10==0 else 6.5 if n%5==0 else 4; s.line([(u,ry+rh-1),(u,ry+rh-l)],1 if n%5==0 else .65,DARK,smooth=False)
    for n in range(45,100,10): s.area(oval(X(n*1000),ry+7,2.7),'#c98a3a',edge=.7,edge_colour='#6b4326'); s.area(oval(X(n*1000)+.7,ry+6.4,1),'#fff0c0')
    for n in range(40,101,10): s.words(str(n),B9,10.5,X(n*1000)+(4 if n==40 else -4 if n==100 else 0),ry+rh-9.5,DARK,align='left' if n==40 else 'right' if n==100 else 'center')
    f,t=X(j['from']),X(j['to']); Z=[(f,ry-5),(f+(t-f)*.4,ry-6.4),(t,ry-4.6),(t+5,ry+1),(t,ry+6),(f+(t-f)*.5,ry+4.2),(f,ry+6),(f-4,ry+.6)]
    s.area([(a-v.sun*2,b+2.5) for a,b in Z],'#5a3a20',strength=.5,over=True); s.area(Z,'#e0452c',along=0,edge=.6); s.line([(f+2,ry-3),(f+(t-f)*.4,ry-4.4),(t-2,ry-2.8)],1.1,'#ff9a78')
    u=X(j['now']); p0=(u,ry+rh+1); p1=(u+13,ry+rh+h*.3); d=np.subtract(p1,p0); d=d/np.hypot(*d); n=np.array((-d[1],d[0])); Pt=lambda a,b:tuple(np.add(p0,d*a+n*b)); L=np.hypot(p1[0]-p0[0],p1[1]-p0[1])
    s.area([Pt(0,0),Pt(7,3),Pt(7,-3)],'#f0cfa0',edge=.4); s.area([Pt(0,0),Pt(2.6,1.2),Pt(2.6,-1.2)],'#1f4f9a'); s.area([Pt(7,3.1),Pt(L,3.1),Pt(L,-3.1),Pt(7,-3.1)],'#2a62b0',edge=.5); s.line([Pt(8,-1),Pt(L-1,-1)],1.1,'#8fbbe6')
    k=lambda a:f'{a:,}'
    return [(f'{k(j["from"])} to {k(j["to"])}',B9,v(25,25),x+v(38,34),ry-14,NAVY),('euros a year',B7,14,x+v(38,34)+wide(f'{k(j["from"])} to {k(j["to"])}',B9,25)+7,ry-14,'#5a4a5a'),(f'yours now, {k(j["now"])}',B7,14.5,u+20,ry+rh+h*.21,'#1f4f8a')]
def week(s,v,j,x,y,w,h):
    """her pencil roll, five pockets: a pencil is a day at a desk there, her door key a day at home"""
    H=j['homeDays']; q=lie(v,x,y,w-14,h,.5); q[1]=(x+w-15,q[1][1]); q[0]=(x+4,q[0][1]); cast(s,v,q,7,7); s.area(q,'#355c86',along=2,length=14,edge=.8)
    s.area([(x+2,y+3),(x+w-17,y+4),(x+w-17,y+h*.3),(x+2,y+h*.28)],'#2b4c74',along=0); r=random.Random(5); p=(w-34)/5; my=y+h*.47
    s.line(curve([(x+w-15,y+h*.5),(x+w+2,y+h*.4),(x+w-7,y+h*.7),(x+w+6,y+h*.95)],7),2.2,'#d9a35a')
    for i in range(5):
        u=x+12+p*(i+.5)
        if i<5-H:
            c=('#d9482f','#e9a732','#3f8a6a','#7fb7d2','#c9703a')[i]; t=y+6+r.uniform(-3,8); a=r.uniform(-3,3)
            s.area([(u-5.2+a-3,t+15),(u+5.2+a-3,t+15),(u+3,my+6),(u-7,my+6)],'#1c2f52',strength=.6,over=True)
            s.area([(u-5.2+a,t+15),(u+5.2+a,t+15),(u+5,my+6),(u-5,my+6)],c,along=88,edge=.6); s.line([(u-1.6+a,t+16),(u-1.6,my)],1.4,tone(c,.5)); s.area([(u-5.2+a,t+15),(u-1.8+a,t+4),(u+1.8+a,t+4),(u+5.2+a,t+15)],'#f1d0a0',edge=.5); s.area([(u-1.8+a,t+4.4),(u+a,t-2),(u+1.8+a,t+4.4)],c)
        else:
            t=y+15; s.area([(u-3-10,t+14)]+oval(u-3,t+4,11,10),'#1c2f52',strength=.5,over=True); s.area([oval(u,t,11.5,10.5),oval(u,t-1,5,4.4)],'#eec056',edge=.8); s.area([oval(u,t-1,6.6,6),oval(u,t-1,4.8,4.2)],'#a86f28')
            s.area([(u-3,t+9),(u+3,t+9),(u+3,my+6),(u-3,my+6)],'#eec056',edge=.7); s.line([(u-.6,t+11),(u-.6,my)],1.1,'#fff0b8'); s.line([(u-9,t-6),(u-3,t-9)],1.3,'#fff0b8')
    s.area([(x+1,my),(x+w-16,my+1),(x+w-17,y+h-3),(x+3,y+h-3)],'#3f6d9a',along=88,length=10,edge=.6); s.line([(x+3,my+2.5),(x+w-18,my+3.2)],1.1,'#a9cde0')
    for i in range(1,5):
        u=x+12+p*i; 
        for k in range(5): a=my+4+k*5.0; s.line([(u,a),(u,a+3)],1.0,'#e8d7a8',smooth=False)
    s.area(curve([(x+w-20,y-3),(x+w-6,y-4),(x+w-3,y+h*.5),(x+w-5,y+h+4),(x+w-20,y+h+3),(x+w-22,y+h*.5),(x+w-20,y-3)],4),'#2f5480',along=88,edge=.8); s.line([(x+w-14,y),(x+w-13,y+h)],2.4,'#7fa6cc'); s.area(oval(x+w-12,y+h+2,8,3.4),'#23406a',edge=.7); s.line(curve([(x+w-16,y+h+2),(x+w-11,y+h),(x+w-8,y+h+3)],4),.9,'#a9cde0')
    n=5-H; a=(f'{n} days at a desk there' if n<5 else 'All 5 days at a desk there'); 
    return [(a,B7,15.5,x+12,y+h-11,'#fff6e0')]+([(f'{H} at home',B9,15.5,x+w-28,y+h-11,'#ffd98a','right')] if H else [])
def hours(t): a=int(t); m=round((t-a)*60); return f'{a} h'+(f' {m} min' if m else '')
def way(s,v,j,x,y,w,h):
    """the ticket: Bremen left, their town right, a sleeper for each hour, a ring where she changes; Bremen itself: her tram card"""
    q=lie(v,x,y,w,h,1.6); cast(s,v,q,5,5); home=j['city']=='Bremen'; col='#d7e8da' if not home else '#f6d6cb'
    s.area(q,col,along=1,edge=.7,edge_colour='#6f7f78'); s.area([at(q,0,.02),at(q,1,.02),at(q,1,.15),at(q,0,.15)],'#2f7a6a' if not home else '#c9432f',along=1)
    for i in range(7): s.area(oval(*at(q,.012,.2+i*.12),2.1),'#6f6a68',strength=.7)
    ly=y+h*.5; a,b=x+16,x+w-16
    if home:
        for i in range(3):   # the tram, low floor, red and white, one bow on the wire
            u=a+6+i*(b-a-12)/3; e=(b-a-12)/3-2; s.area([(u+(5 if i==0 else 0),ly-16),(u+e-(5 if i==2 else 0),ly-16),(u+e,ly-5),(u+e,ly+3),(u,ly+3),(u,ly-5)],'#fdf6e8',edge=.7); s.area(box(u+1,ly-3,e-2,5),'#d23c2c')
            for g in range(4): s.area(box(u+6+g*(e-10)/4,ly-13,(e-10)/4-2,7.5),'#32496e')
            for g in(.25,.75): s.area(oval(u+e*g,ly+4,2.6),DARK)
        s.line([(a-6,ly-24),(b+6,ly-24)],.8,DARK); s.line([(a+60,ly-16),(a+68,ly-20),(a+61,ly-24)],1,DARK,smooth=False); s.line([(a-6,ly+7),(b+6,ly+7.5)],1.6,'#6a4a4a')
        return [('Your own tram, as now',B9,15.5,x+15,y+h-11,NAVY)]
    H=j['where']['train_hours']; n=max(2,round(H)); s.line([(a,ly-3),(b,ly-2)],1.5,'#4a4a5e'); s.line([(a,ly+3),(b,ly+4)],1.5,'#4a4a5e')
    for i in range(n+1): u=lerp(a,b,i/n); s.line([(u,ly-6),(u,ly+7)],2.2 if n<16 else 1.5,'#8a5a42',smooth=False)
    c=j['where'].get('changes') or 0
    for i in range(c): u=lerp(a,b,(i+1)/(c+1)); s.area([oval(u,ly+.5,5.2),oval(u,ly+.5,2.2)],'#d9482f',edge=.5)
    u=lerp(a,b,.1); s.area([(u,ly-15),(u+30,ly-15),(u+38,ly-7),(u+38,ly-2),(u,ly-2)],'#fdf6e8',edge=.7); s.area(box(u+3,ly-12.5,24,4.6),'#32496e'); s.area(box(u+1,ly-5.6,35,2),'#2f86a8')
    return [(hours(H)+' by train',B9,16,x+15,y+h-10,NAVY)]
def jar(s,v,j,x,y,w,h):
    """the jar she takes water in: full where the job is about water, empty and on its side where it is not"""
    W=j.get('water')
    if W:
        cast(s,v,oval(x+w*.5-v.sun*w*.28,y+h*.88,w*.55,h*.13),0,0,.55); s.area(curve([(x+w*.16,y+h*.2),(x+w*.06,y+h*.32),(x+w*.06,y+h*.86),(x+w*.2,y+h*.97),(x+w*.8,y+h*.97),(x+w*.94,y+h*.86),(x+w*.94,y+h*.32),(x+w*.84,y+h*.2),(x+w*.16,y+h*.2)],5),'#cfe7ea',edge=1)
        s.area([(x+w*.09,y+h*.38),(x+w*.91,y+h*.38),(x+w*.91,y+h*.86),(x+w*.79,y+h*.94),(x+w*.21,y+h*.94),(x+w*.09,y+h*.86)],lambda X,Y:mix('#6fb3d0','#2a6796',np.clip((Y-y-h*.4)/(h*.5),0,1)),along=88); s.area(oval(x+w*.5,y+h*.385,w*.41,h*.05),'#a9d9e4',edge=.5)
        for i in range(4): u=x+w*(.24+.14*i); s.line(curve([(u,y+h*.9),(u+4,y+h*.7),(u-3,y+h*.52+i%2*8)],5),1.7,'#3f7a46',end=.5)
        s.area(box(x+w*.12,y+h*.03,w*.76,h*.16),'#c9682f',along=0,edge=.8); s.line([(x+w*.16,y+h*.075),(x+w*.8,y+h*.075)],1.6,'#f3b07a'); s.line([(x+w*.17,y+h*.36),(x+w*.17,y+h*.82)],2,'#f6ffff',end=.8)
        q=[(x+w*.10,y+h*.55),(x+w*.9,y+h*.55),(x+w*.9,y+h*.82),(x+w*.1,y+h*.82)]; s.area(q,'#fdf6e4',edge=.6,edge_colour='#8f7f78')
        return [(W,B9,min(15.5,14*w*.74/wide(W,B9,14)),x+w*.5,y+h*.735,'#1f4f8a','center')]
    a,b=x+2,y+h*.36; k=h*.5; cast(s,v,box(a+6,b+3,w*.8,k),6,6,.45)
    s.area(curve([(a+w*.2,b+k*.1),(a+w*.3,b),(a+w*.88,b),(a+w*.97,b+k*.2),(a+w*.97,b+k*.8),(a+w*.88,b+k),(a+w*.3,b+k),(a+w*.2,b+k*.9),(a+w*.2,b+k*.1)],5),'#d6e6e8',edge=1,strength=.75); s.area(oval(a+w*.2,b+k*.5,w*.07,k*.4),'#a9bcc8',edge=1); s.line([(a+w*.34,b+k*.16),(a+w*.85,b+k*.16)],2.2,'#ffffff'); s.line([(a+w*.36,b+k*.86),(a+w*.88,b+k*.86)],1.2,'#8fa6b8')
    s.area(box(a+w*.33,b+k*.3,w*.56,k*.4),'#fdf6e4',edge=.6,edge_colour='#8f7f78')
    return [('no water',B7,13,a+w*.61,b+k*.59,'#6a4a4a','center')]
def pebble(s,v,x,y,a,kind='granite',seed=3): s.area(oval(x-v.sun*a*.7,y+a*.4,a*1.3,a*.6),'#2b2f58',strength=.6,over=True,soft=1.5); s.stone(kind,x,y,a,a*.72,-12,seed=seed,shadow=False)
def note(s,v,j,x,y,w,h):
    if not j.get('note'): return []
    r=random.Random(len(j['note'])); e=[(x,y+2)]+[(x+w*i/16,y+r.uniform(-1,3.2)) for i in range(1,17)]+[(x+w+1,y+h*.5),(x+w-2,y+h),(x+w*.4,y+h+1.5),(x+1,y+h-1)]
    cast(s,v,e,4,5); s.area(e,'#ffe9a6',along=2,edge=.6,edge_colour='#9a7f58'); n=len(wrap(j['note'],HANDW,21,w-46))
    for i in range(int(h/22)+1): 
        a=y+15+i*21
        if a<y+h-3: s.line([(x+5,a),(x+w-6,a+.8)],.45,'#9ab6c4')
    pebble(s,v,x+13,y+11,13,seed=len(j['id'])); L=wrap(j['note'],HANDW,21,w-62); q=y+(h-(len(L)-1)*20)/2+6
    return [(tidy(a),HANDW,21,x+30,q+i*20,'#253f7a') for i,a in enumerate(L)]
def book(s,v,j,x,y,w,h):
    """her field book, open: why on one page, what to watch and the next step on the other"""
    cols=(NAVY,'#4a3a4c'); out=[]
    cov=lie(v,x-5,y-5,w+10,h+10,-.3,v(5200,2600)); cast(s,v,cov,11,10); s.area(cov,'#b5502f',along=2,edge=.9); thick(s,cov,'#7a3340',4)
    F=[]
    if v.desk: P1,P2=(x,y,w/2-3,h),(x+w/2+3,y,w/2-3,h)
    else: P1,P2=(x,y,w,h*.44),(x,y+h*.44+6,w,h*.56-6)
    for i,(a,b,c,d) in enumerate((P1,P2)):
        for e in(3,1.5): s.area(quad(a+e*.6,b+e,c,d,.6),'#e6d6b4',edge=.4,edge_colour='#9a8670')
        s.area(lie(v,a,b,c,d,0,v(5200,2600)),'#fff8e6',along=1,length=30,edge=.6,edge_colour='#9a8670')
        s.strokes([([(a+12+m*13,b+12+n*13),(a+12.8+m*13,b+12+n*13)],.75,'#b9c9cc',.7) for m in range(int((c-18)/13)) for n in range(int((d-16)/13))])
    if v.desk:
        s.area([(x+w/2-16,y+1),(x+w/2,y+1),(x+w/2,y+h),(x+w/2-16,y+h)],'#c9b48f',strength=.35,soft=5,over=True)
        for i in range(int(h/17)): b=y+11+i*17; s.line([(x+w/2-8,b),(x+w/2-5,b-4.5),(x+w/2+5,b-4.5),(x+w/2+8,b)],1.7,'#4a5672')
    else:
        b=y+h*.44+3; s.area(box(x+1,b-14,w-2,11),'#c9b48f',strength=.3,soft=4,over=True)
        for i in range(int(w/17)): a=x+10+i*17; s.line([(a,b-8),(a-4,b-5),(a-4,b+5),(a,b+8)],1.7,'#4a5672')
    z=15.5; ld=1.3
    a,b,c,d=P1; q=b+27; out.append(('Why',B9,19,a+v(15,19),q,'#b5402a')); q+=23
    for t in j['why']:
        for l in wrap(t,B7,z,c-v(30,34)): out.append((l,B7,z,a+v(15,19),q,NAVY)); q+=z*ld
        q+=3
    F.append((a,q-8,c,b+d-q+2))
    a,b,c,d=P2; q=b+v(30,27)
    for head,t,col in(('Watch out',j['watch'],'#8a5a1a'),('Next step',j['step'],'#23694f')):
        out.append((head,B9,19,a+15,q,col)); q+=23
        for l in wrap(t,B7,z,c-v(30,46)): out.append((l,B7,z,a+15,q,NAVY)); q+=z*ld
        q+=13
    F.append((a,q-20,c,b+d-q+14))
    a,b,c,d=max(F,key=lambda f:f[3])
    if d>34 and j['id'] in DRAWN: g=min(d-10,v(96,96)); u=min(c-34,g*3.1); DRAWN[j['id']](Pen(s,a+c-18-u,b+(d-g)/2,u,g))
    return out
def envelope(s,v,j,x,y,w,h):
    if not j.get('send'): return []
    q=lie(v,x,y,w,h,-2,v(900,3200)); cast(s,v,q,7,7); s.area(q,'#fdf4dd',along=1,edge=.8); thick(s,q,'#d9c39c',2.5); f1,f2=at(q,.46,.5),at(q,.54,.5); s.area([q[0],f1,f2,q[1]],'#f3e0b8',along=12); s.line([q[0],f1,f2,q[1]],1.3,'#b0906e',smooth=False); pebble(s,v,*at(q,.05,.1),10,'gneiss',7)
    s.area(oval(x+w*.5,y+h*.47,9.5),'#c9382a',round=2,edge=.6); s.area(oval(x+w*.5,y+h*.47,5),'#e8604a')
    return [('Your letter',B9,18,x+13,y+h-12,NAVY)]
def advert(s,v,j,x,y,w,h):
    q=lie(v,x,y,w,h,1.8,v(900,3200)); cast(s,v,q,6,6); s.area(q,'#eef3f0',along=1,edge=.7,edge_colour='#7a8088'); r=random.Random(len(j['role']))
    e=x+w*.09; s.area(box(e,y+11,w*.27,h*.42),'#9cc4d2',along=0,edge=.4); s.area(list(map(tuple,curve([(e,y+h*.36),(e+w*.12,y+h*.27),(e+w*.27,y+h*.33)],5)))+[(e+w*.27,y+11+h*.42),(e,y+11+h*.42)],'#7f9a5a')
    for i in range(5): s.line([(x+w*.42,y+15+i*8.4),(x+w*(.86 if i%3 else .7),y+15.6+i*8.4)],2.6 if i==0 else 1.2,'#4a5068' if i==0 else '#9aa2ae')
    s.line([(x+w*.5,y+h-1),(x+w*.505,y+3)],.6,'#c2cacc')
    return [('The advertisement' if w>150 else 'The advert',B9,16.5,x+12,y+h-13,NAVY)]
def boots(s,v,x,y,k=1.):
    """her own two, from above: wet green rubber, a sole of mud, frost on the caps"""
    for m,t in((-1,-7),(1,6)):
        X=lambda a,b:(x+m*28*k+(a*math.cos(math.radians(t))-b*math.sin(math.radians(t)))*k,y+(a*math.sin(math.radians(t))+b*math.cos(math.radians(t)))*k)
        o=[X(*p) for p in curve([(-18,80),(-21,40),(-19,12),(-9,-3),(4,-4),(16,8),(20,38),(17,80)],6)]; s.area([(a-v.sun*9,b+4) for a,b in o],'#232a55',strength=.6,over=True,soft=1.5)
        s.area([X(a*1.13,b-3) for a,b in curve([(-18,80),(-21,40),(-19,12),(-9,-3),(4,-4),(16,8),(20,38),(17,80)],6)],'#3a2f3c'); s.area(o,'#3f7a55',along=88,round=5,edge=.8)
        s.area([X(*p) for p in curve([(-14,14),(-6,3),(5,2),(12,13),(0,19),(-14,14)],5)],'#8fc49a',strength=.8); s.line([X(*p) for p in curve([(-18,30),(-6,23),(8,23),(18,31)],6)],1.6,'#21503c'); 
        for b in(44,53): s.line([X(-19,b),X(-4,b-4),X(19,b+1)],1.1,'#2a5a43')
        s.area([X(-24,64),X(-10,56),X(12,56),X(25,64),X(25,96),X(-24,96)],'#2f558c',along=88,edge=.8); s.line([X(-22,66),X(-8,59),X(12,59),X(23,66)],1.6,'#86acd6')
# ------------------------------------------------------------ where each lies: x, y, w, h
PHONE=dict(pay=(16,654,358,140),week=(18,816,354,108),way=(16,946,232,84),jar=(272,934,92,102),note=(18,1054,236,76),own=(268,1052,104,92),book=(20,1158,350,452),letter=(16,1638,172,108),advert=(202,1650,172,98),boots=(195,1822))
DESK=dict(pay=(40,516,404,138),week=(44,676,330,112),jar=(388,680,80,104),book=(500,520,560,270),note=(1092,512,226,72),own=(1330,506,86,86),way=(1094,604,250,82),letter=(1092,700,154,98),advert=(1262,706,154,90),boots=(780,850))
def head(s,v,j):
    c=v.sky; n=j['company']; m=v.w-40 if not v.desk else 700; z=v(46,62)
    L=[n]
    if wide(n,B9,z)>m:
        z=min(z,max(40,1)) if not v.desk else z
        if wide(n,B9,z)>m: a=n.split(' '); k=min(range(1,len(a)),key=lambda i:abs(len(' '.join(a[:i]))-len(' '.join(a[i:])))); L=[' '.join(a[:k]),' '.join(a[k:])]; z=min(44,z*min(m/wide(l,B9,z) for l in L))
    x=v(20,64); y=v(98,104) if len(L)==1 else 88
    for l in L: s.words(l,B9,z,x,y,c); y+=z*1.02
    y+=v(-12,-14)-(z-46)*.35; s.words(j['role'],B7,v(18.5,23),x,y,c); y+=v(23,29); s.words(j['city'],B7,v(18.5,23),x,y,'#ffd98a'); y+=v(33,42)
    lines(s,j['head'],B9,v(22,29),x,y,getattr(v,'narrow',v(330,600)),c,1.16)
STATE=dict(worth='Worth it',perhaps='Perhaps',no='Leave it',sent='Sent',talking='In talks',over='Over')
def says(j):
    """what the page writes beside the pile today"""
    if j['st']=='talking' and j.get('talk'): return 'the call: Tuesday, 10:00'
    if j['st']=='talking': return 'schoolyard, by Monday'
    if j['st']=='over': return {'rejected':'they said no','missed':'missed'}.get(j['state'],'closed')
    return j['left']
def stand(s,v,j,dry=False):
    """the pile of the first picture: a lit lantern on it, worth it; bare, perhaps; a rope, sent; a gull, in talks; broken, over"""
    import scene; x,y,K=v((338,612,92),(330,468,92)); w0,r0=scene.back,scene.ripple
    if dry: scene.back=scene.ripple=lambda *a,**k:None; s.area([(x-6,y+2),(x+7,y+1),(x-v.sun*92,y+20),(x-v.sun*100,y+16)],'#27305e',strength=.5,over=True,soft=1.5)
    st={'no':'perhaps'}.get(j['st'],j['st']); H=dict(worth=1.3,perhaps=1.15,sent=1.2,talking=1.25,over=.5)[st]; stake(s,x,y,K,H,.19,0,5,st=='over'); t=y-H*K; w=.19*K
    if st=='worth': lantern(s,x,t-2,40)
    if st=='talking': gull(s,x,t-2,38)
    if st=='sent':
        for i in range(4): s.line([(x-w*.6,t+16+i*4.4),(x,t+18.4+i*4.4),(x+w*.6,t+16+i*4.4)],3.4,('#f3dcae','#fff3d6','#d9b57c','#f3dcae')[i])
        s.line(curve([(x+w*.5,t+24),(x+w*1.2,t+38),(x+w*.9,t+66),(x+w*1.3,t+84)],6),3,'#f3dcae')
    scene.back,scene.ripple=w0,r0
    a,b=v((20,588),(64,432)); s.words(STATE[j['st']],B9,24,a,b,'#ffd98a'); s.words(says(j),B7,18,a,b+22,'#fff6e0')
def lay_out(s,v,j,own=None,foot=('#fff6e0',),near=('','')):
    M=DESK if v.desk else PHONE; W=[]
    for n,f in(('pay',pay),('week',week),('way',way),('jar',jar)): W+=f(s,v,j,*M[n])
    if own: W+=own(s,v,j,*M['own']) or []
    W+=book(s,v,j,*M['book']); W+=note(s,v,j,*M['note']); W+=(envelope if j.get('send') else screen if j['st']=='talking' else lambda *a:[])(s,v,j,*M['letter']); W+=advert(s,v,j,*M['advert']); boots(s,v,*M['boots'])
    for t in W: s.words(t[0],t[1],t[2],t[3],t[4],t[5],align=t[6] if len(t)>6 else 'left')
    y=v(1846,846)
    if foot[0]!=NAVY: s.area(box(-60,v.h-v(96,74),v.w+120,190),'#1f2748',soft=v(30,22),strength=.62,over=True); boots(s,v,*M['boots'])
    for i,n in enumerate(near):
        a=wrap(n,B9,18,118 if not v.desk else 400)
        for k,l in enumerate(a): s.words(l,B9,18,v.w-20 if i else 20,y-(len(a)-1)*10+k*20,foot[0],align='right' if i else 'left')
    s.words('All 34',B9,18,v.w/2,v(1802,832),foot[0],align='center')
def screen(s,v,j,x,y,w,h):
    """her own computer stands open, three people behind its glass"""
    m=h*.74; q=[(x+6,y),(x+w-6,y),(x+w-2,y+m),(x+2,y+m)]; k=[(x+2,y+m),(x+w-2,y+m),(x+w+7,y+h+3),(x-7,y+h+3)]; cast(s,v,[q[0],q[1],k[2],k[3]],6,6)
    s.area(k,'#b9cbd8',along=0,edge=.8); thick(s,k,'#6f86a0',3); s.strokes([([(lerp(x+10,x+w-14,i/13)-(a*1.5),y+m+5+a*6),(lerp(x+10,x+w-14,i/13)+7-(a*1.5),y+m+5+a*6)],3,'#33405e',.9) for a in range(3) for i in range(14)]); s.area(q,'#232a45',edge=1); a,b,c,d=x+10,y+5,w-20,m-9; g=d*.66; s.area(box(a,b,c,d),'#ffd77a',along=0)
    for i,(co,hd,sk) in enumerate((('#8a3340','#3a2433','#eab58c'),('#2f5a8a','#d9a05a','#f0c29a'),('#3f7a5a','#2a2338','#c98a64'))):
        X=a+c*(i+.5)/3; Y=b+g; z=g*.215; s.area(box(X-c/6+1.5,b+1.5,c/3-3,g-1.5),('#cfe3e6','#f3dcae','#bcd3b4')[i],along=88)
        s.area(curve([(X-z*1.9,Y),(X-z*1.5,Y-z*1.0),(X,Y-z*1.5),(X+z*1.5,Y-z*1.0),(X+z*1.9,Y)],5),co); s.area(oval(X,Y-z*2.4,z*.88,z*1.1),sk); s.area(curve([(X-z*1.05,Y-z*(2.0 if i!=1 else 1.1)),(X-z,Y-z*3.3),(X,Y-z*3.8),(X+z,Y-z*3.3),(X+z*1.05,Y-z*(2.4 if i!=1 else 1.1)),(X+z*.6,Y-z*2.9),(X-z*.4,Y-z*3.05)],4),hd)
        for u in(-.32,.32): s.area(oval(X+u*z,Y-z*2.35,.8),DARK)
        s.line([(X-z*.28,Y-z*1.8),(X,Y-z*1.7),(X+z*.28,Y-z*1.8)],.7,'#a8443a')
    s.area(box(a,b+g,c,d-g),'#2f4a78')
    return [('What to prepare',B9,15.5,a+6,b+g+(d-g)*.72,'#fff6e0')]
# ------------------------------------------------------------ her pencil: what each office works on, in a few lines
class Pen:
    """a box to draw in, 300 x 100 units, y up; soft pencil, two washes"""
    def __init__(p,s,x,y,w,h): p.s,p.x,p.y,p.k,p.h=s,x,y+h,min(w/300,h/100),h
    def l(p,pts,w=1.,c='#4a5478',smooth=False,**q): q['smooth']=smooth; p.s.line([(p.x+a*p.k,p.y-b*p.k) for a,b in pts],w,c,**q)
    def f(p,pts,c): p.s.area([(p.x+a*p.k,p.y-b*p.k) for a,b in pts],c,strength=.7,rough=.25)
    def c(p,x,y,r,c='#4a5478',w=.9): p.l([(x+r*math.cos(t),y+r*math.sin(t)) for t in np.linspace(0,6.4,18)],w,c)
    def tuft(p,x,y,h,n=6,seed=1):
        r=random.Random(seed+int(x)); 
        for i in range(n): a=r.uniform(-.5,.5); p.l([(x+a*5,y),(x+a*h*.7,y+h*r.uniform(.6,1))],.7,'#5f8a4a')
    def tree(p,x,y,h): p.l([(x,y),(x+1,y+h*.5)],1); r=random.Random(int(x)); p.l(curve([(x-h*.3,y+h*.5),(x-h*.34,y+h*.8),(x,y+h),(x+h*.33,y+h*.78),(x+h*.28,y+h*.5),(x-h*.3,y+h*.5)],5),.9,'#5f8a4a'); [p.l([(x+1,y+h*(.4+.1*i)),(x+(-1)**i*h*.2,y+h*(.55+.1*i))],.6) for i in range(4)]
    def tide(p,x0,x1,y): p.f([(x0,y),(x1,y),(x1,y-7),(x0,y-7)],'#a9d3e2'); p.l([(x0,y),(x1,y)],1.1,'#2f7ab0')
def d_marsk(p):
    p.tide(4,96,34); p.f([(120,8),(165,64),(188,64),(262,14),(262,8)],'#cfd89a'); p.l([(0,20),(60,16),(120,18),(165,64),(188,64),(262,18),(300,18)],1.4); p.l([(4,52),(110,52)],.8,'#c9432f'); p.l([(100,46),(100,52),(97,57),(103,57),(100,52)],.7,'#c9432f')
    for x in(30,48,66,84,274,288): p.tuft(x,18,20)
def d_bremen(p):
    p.f([(70,36),(110,12),(180,12),(220,36)],'#a9d3e2'); p.l([(0,40),(66,40),(108,10),(182,10),(226,40),(300,40)],1.4); p.l([(0,40),(0,90),(40,90),(40,40)],1.1); p.l([(40,84),(46,84),(46,44),(72,38)],1.1,'#2f7ab0')
    for x in(84,104,124,146,168,188,206): p.tuft(x,14+abs(x-146)*.25,34,7)
    p.tree(262,40,54); [p.l([(120+i*14,6),(118+i*14,0)],.7,'#2f7ab0') for i in range(5)]
def d_luebeck(p):
    p.tide(170,300,16); p.f([(0,4),(0,78),(74,76),(96,40),(120,16),(180,8),(180,4)],'#ecc79a'); p.l([(0,78),(74,76),(92,44),(118,18),(190,8)],1.4); [p.l([(76+i*5,62-i*10),(60+i*5,58-i*10)],.6) for i in range(4)]
    p.tree(22,78,30); p.tree(48,77,24); [p.c(x,r+9,r) for x,r in((138,6),(152,4),(166,5))]; p.l([(74,86),(118,86)],.8,'#c9432f'); p.l([(110,90),(118,86),(110,82)],.8,'#c9432f')
def d_bergen(p):
    p.tide(170,300,20); p.f([(0,4),(0,30),(168,30),(168,4)],'#d9d2c4'); p.l([(0,30),(168,30),(168,2)],1.5)
    for i in range(5): x=6+i*27; p.l([(x,30),(x,62),(x+12,82),(x+24,62),(x+24,30)],1.1); [p.l([(x+a,38+b),(x+a+5,38+b),(x+a+5,46+b),(x+a,46+b),(x+a,38+b)],.6) for a in(4,14) for b in(0,14)]
    p.l([(196,22),(204,12),(256,12),(268,24),(196,22)],1.2); p.l([(226,22),(226,78),(258,28),(226,26)],1)
    for x in(150,160): p.l([(x,30),(x,38)],2.2)
def d_aarhus(p):
    p.f([(20,62),(96,84),(270,78),(196,6)],'#d6ebf0'); p.l([(20,62),(96,84),(270,78),(196,6),(20,62)],1.5); p.c(92,68,10); p.l([(180,66),(238,66),(210,28),(154,40),(180,66)],1.1,'#2f7ab0'); p.l([(126,70),(146,70),(142,58),(122,58),(126,70)],1); p.l([(276,92),(276,84),(210,0)],.8,'#c9432f'); [p.l([(40+i*22,58-i*7.2),(44+i*22,63-i*7.2)],.7) for i in range(7)]
def d_trondheim(p):
    p.l([(0,18),(60,24),(150,20),(300,32)],1.3); p.l(curve([(0,60),(60,92),(120,66),(190,96),(300,58)],6),.9,'#8a93a8')
    for x,h in((36,26),(84,20),(130,30),(186,22),(236,28)): p.f([(x,22),(x,22+h),(x+34,22+h),(x+34,22)],'#eebfa0'); p.l([(x,22),(x,22+h),(x+17,22+h*1.6),(x+34,22+h),(x+34,22)],1.2); p.l([(x+13,22),(x+13,22+h*.6),(x+21,22+h*.6),(x+21,22)],.8)
    p.tree(284,30,40); p.tree(14,20,36)
DRAWN={'marsk':d_marsk,'blau-gruen-partner':d_bremen,'stadt-luebeck-gruenflaechen':d_luebeck,'kystnaer':d_bergen,'fjord-falk':d_aarhus,'bygd':d_trondheim}
