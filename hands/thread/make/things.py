"""things.py: things sewn with stitch.py. Each function gives a list of stitches (or lays them) for a place and a size.

load(name)                     photograph as float picture
grade(img, ...)                light and colour of the hour put on a photograph
place(img, alpha, W, H, ...)   photograph and its outline put at a place on the big picture
shape(pts, angle, w, col, ..)  one outlined area in satin or long-and-short, colour may be a function
poly(pts)                      outline through points, rounded
write(text, font, ...)         a line of letters in satin
pebble(...), ground(...)       a beach of pebbles, each its own stone
reed(...), swan(...), girl(...), boathouse(...), herostone(...)
"""
import os,math,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
from stitch import *
HERE=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def rgb(h): h=h.lstrip('#');return np.array([int(h[i:i+2],16)/255 for i in(0,2,4)])
def mix(a,b,t): return np.asarray(a)*(1-t)+np.asarray(b)*t
def load(n):
    a=cv2.imread(f'{HERE}/ph/{n}.jpg')[...,::-1].astype(np.float32)/255;return a
def grade(im,gain=(1,1,1),con=1.,sat=1.,mid=.45,lift=0.):
    im=im*np.asarray(gain,np.float32);g=im.mean(2,keepdims=True)
    return np.clip(((g+(im-g)*sat)-mid)*con+mid+lift,0,1).astype(np.float32)
def poly(p,n=3):
    """Chaikin rounding of a closed outline."""
    p=np.asarray(p,float)
    for _ in range(n): q=np.roll(p,-1,0);p=np.stack([p*.75+q*.25,p*.25+q*.75],1).reshape(-1,2)
    return p
def bend(p,n=40):
    """Smooth open line through points (Catmull-Rom)."""
    p=np.asarray(p,float);P=np.vstack([2*p[0]-p[1],p,2*p[-1]-p[-2]]);o=[]
    for i in range(1,len(P)-2):
        t=np.linspace(0,1,n//(len(p)-1)+2)[:-1,None];a,b,c,d=P[i-1:i+3]
        o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.vstack(o+[p[-1:]])
def shape(pts,angle,w,col,rng,gloss=.45,maxlen=None,round_=0,pitch=.72,edge=None,edgew=None,over=.6):
    """Area inside pts in satin (maxlen None) or long and short; col a colour or f(x,y) in picture places; edge: colour of an outline in split stitch."""
    p=poly(pts,round_) if round_ else np.asarray(pts,float)
    x0,y0=np.floor(p.min(0)-4);q=p-[x0,y0];h,wd=int(q[:,1].max()+6),int(q[:,0].max()+6)
    m=np.zeros((h,wd),np.uint8);cv2.fillPoly(m,[np.round(q*16).astype(np.int32)],1,cv2.LINE_8,4)
    f=col if callable(col) else (lambda x,y:col)
    S=satin(m>0,angle,w,None,rng,gloss,pitch,lambda x,y:f(x+x0,y+y0),over,.8,maxlen)
    if len(S): S[:,[0,2,4]]+=x0;S[:,[1,3,5]]+=y0
    o=[S]
    if edge is not None: o.append(split_line(np.vstack([p,p[:1]]),edgew or w*.8,edge,w*3.6,rng=rng))
    return np.concatenate(o) if len(S) else np.zeros((0,N))
def move(S,x,y,s=1.,flip=False,w=None):
    """Stitches sewn at their own size put at a place: scaled, mirrored."""
    S=S.copy();S[:,[0,2,4]]=S[:,[0,2,4]]*(-s if flip else s)+x;S[:,[1,3,5]]=S[:,[1,3,5]]*s+y
    if w: S[:,6]*=w
    return S
def place(im,al,W,H,x,y,sw,sh=None,flip=False):
    """im h×w×3 and al h×w brought to width sw, upper left corner at x,y of a W×H picture. Gives picture, mask."""
    h,w=al.shape;sh=sh or sw*h/w;fx,fy=sw/w,sh/h
    M=np.array([[-fx,0,x+sw],[0,fy,y]] if flip else [[fx,0,x],[0,fy,y]],np.float32)
    I=cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_CUBIC if fx>1 else cv2.INTER_AREA,borderMode=cv2.BORDER_REPLICATE)
    A=cv2.warpAffine(al.astype(np.float32),M,(W,H),flags=cv2.INTER_LINEAR);return np.clip(I,0,1),A
def write(C,text,font,size,x,y,col,w,rng,angle=-.35,align='l',edge=None,wght=None,track=0,maxlen=None,shade=None,gloss=.5,pitch=.7):
    """Letters in satin; x,y = left (or centre) and baseline. Lays them on C, gives their right end."""
    f=ImageFont.truetype(f'{HERE}/fonts/{font}',size)
    if wght: f.set_variation_by_axes([wght])
    adv=[f.getlength(c)+track for c in text];tot=sum(adv)
    if align=='c': x=x-tot/2
    for i,c in enumerate(text):
        kx=x+(f.getlength(text[:i+1])-f.getlength(c))+track*i
        if c==' ': continue
        W=int(f.getlength(c)+size*.5);im=Image.new('L',(W,int(size*1.6)));ImageDraw.Draw(im).text((size*.2,size*1.1),c,font=f,fill=255,anchor='ls')
        m=np.asarray(im)>127;ox,oy=kx-size*.2,y-size*1.1
        if edge is not None:
            cs,_=cv2.findContours(m.astype(np.uint8),cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE)
            lay(C,[split_line(np.vstack([k[:,0],k[:1,0]])+[ox,oy],w*1.1,edge,w*4,rng=rng) for k in cs if len(k)>6])
        S=satin(m,angle,w,None,rng,gloss,pitch,(lambda X,Y:shade(X+ox,Y+oy)) if shade else (lambda X,Y:col),.7,.6,maxlen)
        S[:,[0,2,4]]+=ox;S[:,[1,3,5]]+=oy;lay(C,S,.5)
    return x+tot

# ---------- stones -------------------------------------------------------
PEB=[rgb(c) for c in('#7f8890','#6d7a80','#97a09c','#8a8f86','#a9a497','#b9ae9c','#5d6670','#8b7f78','#a58d78','#7c6d6c','#c9c2b2','#76867c','#935f4c','#9a8f9a','#69707c','#b7a58a')]
PW=np.array([9,8,8,7,7,5,7,6,4,4,3,6,2,4,7,2.]);PW/=PW.sum()
def pebble(cx,cy,r,rng,w,tint=None,col=None,flat=.68):
    """One pebble about r pixels: uneven outline, satin across, light from upper left, now and then a vein or a band."""
    n=9;a=np.linspace(0,2*np.pi,n,endpoint=False)+rng.uniform(-.2,.2,n)
    el=rng.uniform(.72,1.);rr=r*(1+rng.uniform(-.17,.15,n));p=np.stack([np.cos(a)*rr,np.sin(a)*rr*el],1)
    t=rng.normal(0,.5);c,s=math.cos(t),math.sin(t);p=p@np.array([[c,s],[-s,c]]);p[:,1]*=flat;p+=[cx,cy]
    base=(PEB[rng.choice(len(PEB),p=PW)] if col is None else col)*rng.uniform(.82,1.12)
    if tint: base=mix(base,tint[0],tint[1])
    vein=rng.random()<.14 and r>13;vo=rng.uniform(-.4,.4);va=rng.uniform(-1,1)
    def f(x,y):
        u,v=(x-cx)/r,(y-cy)/(r*flat);k=-(u*.5+v*.8)
        q=base*(1+.30*k)
        if vein and abs(u*math.sin(va)+v*math.cos(va)-vo)<.13: q=mix(q,(.88,.87,.83),.75)
        return np.clip(q,0,1)
    ang=t+rng.choice([0,0,1.2,-.9])+rng.normal(0,.25)
    sh=[]
    for k in range(2 if r>9 else 1): sh.append(stitch(cx-r*.7+w*.4,cy+r*flat*(.72+.22*k)+w*.35,cx+r*.95,cy+r*flat*(.55+.3*k)+w*.35,w*1.2,rgb('#2b2c30'),.12,.05))
    return np.concatenate([np.array(sh),shape(p,ang,w,f,rng,.34,r*1.5 if r>26 else None,2)])
def ground(W,y0,y1,rng,line,r0,r1,wfun,tint=None,keep=None,density=1.):
    """Pebbles over the strip y0..y1, larger towards the viewer (r0 far, r1 near). line(x): where the strip begins.
    keep(x,y,r) False = no pebble there. tint(x,y)->(colour, share) for what lies under water. Gives stitches, back to front."""
    P=[];y=y0
    while y<y1+r1:
        t=np.clip((y-y0)/(y1-y0),0,1);r=r0+(r1-r0)*t**1.2;x=-r+rng.uniform(0,r)
        while x<W+r:
            q=r*np.clip(rng.lognormal(-.12,.38),.45,2.1);X=x+q*.8;Y=y+rng.normal(0,r*.35)
            if Y>line(X) and (keep is None or keep(X,Y,q)): P.append((Y+q*.3,X,Y,q))
            x+=q*1.62/density
        y+=r*.93/density
    P.sort();o=[]
    for _,X,Y,q in P:
        w=wfun(q)
        if q<6.5:
            c=PEB[rng.choice(len(PEB),p=PW)]*rng.uniform(.85,1.12);t=tint(X,Y) if tint else None
            o.append(knot(X,Y,max(3.2,q*.8),mix(c,*t) if t else c,.3,rng))
        else: o.append(pebble(X,Y,q,rng,w,tint(X,Y) if tint else None))
    return np.concatenate(o)
def herostone(C,pts,rng,pattern,w=5.5,length=46,tilt=0.,box=None,grain=.0):
    """A large stone lying on the beach. pts outline; pattern(u,v,rng field)->colour picture for coordinates -1..1; sewn long and short round its form."""
    p=poly(pts,2);x0,y0=np.floor(p.min(0)-40).astype(int);x1,y1=np.ceil(p.max(0)+60).astype(int);h,wd=y1-y0,x1-x0
    m=np.zeros((h,wd),np.uint8);cv2.fillPoly(m,[np.round((p-[x0,y0])*16).astype(np.int32)],1,cv2.LINE_AA,4)
    yy,xx=np.mgrid[0:h,0:wd].astype(np.float32);cx,cy=(p-[x0,y0]).mean(0);rx,ry=np.ptp(p,0)/2;u,v=(xx-cx)/rx,(yy-cy)/ry
    up=int(ry*.30)                                         # a flat stone: its upper face, and under it the rim
    face=cv2.erode(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(int(rx*.13)|1,int(ry*.13)|1)))
    face=cv2.warpAffine(face,np.float32([[.985,0,cx*.015],[0,.86,cy*.14-up*.42]]),(wd,h));F=cv2.GaussianBlur(face.astype(np.float32),(0,0),max(2.,ry*.055))*(m>0)
    d=cv2.distanceTransform(m,cv2.DIST_L2,5)
    li=(1.10-.11*u-.13*v)*F+(1-F)*(.60-.16*u-.12*v+.40*np.clip(-(v+.35),0,1)-.22*np.clip(1-d/(ry*.16),0,1)*(v>.1))
    li=li+np.clip(1-np.abs(F-.55)/.3,0,1)*.16*np.clip(.55-.75*u-.25*v,0,1)
    im=np.clip(pattern(u,v)*li[...,None]*np.array([1.03,1,.95])+ np.clip(1-li[...,None],0,1)*np.array([0,.01,.035]),0,1).astype(np.float32)
    # its shadow makes the threads beneath it darker
    H_,W_=C.shape[:2];q=p+[rx*.10,ry*.20];sh=np.zeros((h,wd),np.uint8);cv2.fillPoly(sh,[np.round((q-[x0,y0])*16).astype(np.int32)],1,cv2.LINE_AA,4)
    sh=cv2.GaussianBlur(sh.astype(np.float32),(0,0),4)*.68;a0,a1,b0,b1=max(0,y0),min(H_,y1),max(0,x0),min(W_,x1)
    C[a0:a1,b0:b1]*=(1-sh[a0-y0:a1-y0,b0-x0:b1-x0,None]*np.array([1,.97,.9])).astype(np.float32)
    A=(tilt+.16*u*v*2-.10*np.sin(u*2.2)*np.sign(v)*np.abs(v)+(1-F)*np.clip(v+.2,0,1)*(-.55*u)).astype(np.float32)
    bx=threads(im[m>0],16);mm=(m>0).astype(np.float32)
    for W2,L_,cv_ in((w*1.25,length*1.1,1.9),(w,length,2.7)):
        S=fill(im,mm,A,bx,rng,W2,L_,cv_,.26,.42,1.4,.025,None,None,.03,3.2);S[:,[0,2,4]]+=x0;S[:,[1,3,5]]+=y0;lay(C,S,.36)
    return (x0+cx,y0+cy,rx,ry)

# ---------- plants ---------------------------------------------------------
def reed(x,y,h,lean,rng,w=5.,plume=True,leaves=4,tone=0.):
    """One stem of common reed in October: stem, blades that bend with the wind, the brown plume. Foot at x,y."""
    pal=[rgb(c) for c in('#c49a4a','#d8b566','#a98340','#8f8a45','#b9a25a')]
    P=bend([(x,y),(x+lean*.22*h*.5,y-h*.5),(x+lean*.22*h*1.0+lean*6,y-h)],40);o=[]
    c=mix(rgb('#a98a4e'),rgb('#7d7a45'),rng.random()*.7)*(1-tone)
    o.append(split_line(P+[w*.5,1],w*.9,c*.55,34,.1,rng));o.append(split_line(P,w,c*1.12,34,.4,rng))
    for k in range(leaves):
        t=rng.uniform(.25,.82);i=int(t*(len(P)-1));p=P[i];sd=1 if rng.random()<(.5+.35*np.sign(lean)) else -1
        L=h*rng.uniform(.22,.38);up=rng.uniform(.25,.75)
        q=bend([p,p+[sd*L*.45,-L*up*.62],p+[sd*L*.92,-L*up*.55+L*rng.uniform(0,.28)]],24)
        col=pal[rng.integers(5)]*rng.uniform(.85,1.08)*(1-tone)
        n=len(q);nn=np.gradient(q,axis=0);nn=np.stack([-nn[:,1],nn[:,0]],1);nn/=np.hypot(nn[:,0],nn[:,1])[:,None]+1e-9
        for f,cc in((.55,.72),(-.35,1.05),(.08,1.18)):
            e=np.sin(np.linspace(.35,np.pi,n))[:,None]*w*f;o.append(split_line(q+nn*e,w*.86,col*cc,30,.45,rng,.35))
    if plume:
        top=P[-1];d=np.array([lean*.75,-1.]);d/=np.hypot(*d);L=h*.2
        base=[rgb('#6f5147'),rgb('#8d6a58'),rgb('#a98672'),rgb('#5b4240'),rgb('#c2a48a')]
        for k in range(46):
            t=rng.random()**.8;a=top-d*L*.35+d*L*1.1*t;spread_=(1-t)*.75+.12
            v=d*.75+np.array([-d[1],d[0]])*(rng.normal(np.sign(lean)*.45,.55))*spread_*1.6+[0,.18];v/=np.hypot(*v)
            l=L*rng.uniform(.16,.36);b=a+v*l+[0,l*.12];o.append(stitch(*a,*b,w*.62,base[rng.integers(5)]*rng.uniform(.9,1.1)*(1-tone),rng.uniform(-.08,.08),.35)[None])
    return np.concatenate([q for q in o if len(q)])

# ---------- beings ---------------------------------------------------------
def swan(rng,s=1.,w=5.):
    """Mute swan from the side, traced from the photograph (units: its 1220×780 cut), foot of the breast at 0,0 of (560,660)."""
    T=lambda p:(np.asarray(p,float)-[560,660])*s
    sh=lambda a,b,ang:(lambda x,y:a if (y/s+660)<ang else b)
    def body(x,y):
        X,Y=x/s+560,y/s+660;k=np.clip((Y-430)/230,0,1);c=mix((.985,.975,.95),(.70,.74,.80),k**1.5*.9)
        return mix(c,(.80,.80,.80),.5*np.clip((230-X)/200,0,1))*rng.uniform(.975,1.015)
    def wing(x,y):
        X,Y=x/s+560,y/s+660;k=np.clip((Y-380)/200,0,1);return mix((1,.995,.975),(.80,.84,.89),k*.8+.12*(math.sin(X/22-Y/30)>.55))
    def neck(x,y):
        X,Y=x/s+560,y/s+660;mid=900+(np.clip(Y,120,600)-120)*.26;k=np.clip((X-mid)/70*.5+.35,0,1);return mix((1.12,1.09,1.02),(.88,.85,.80),k*.7)
    o=[]
    tail=[(25,515),(110,535),(200,545),(290,540),(345,590),(360,655),(200,655),(150,610),(90,560)]
    bod=[(200,655),(210,600),(330,560),(480,560),(700,560),(880,570),(960,590),(985,520),(1080,520),(1100,600),(1092,655),(980,662),(560,662)]
    far=[(500,370),(610,375),(720,412),(800,460),(870,520),(925,575),(950,600),(820,600),(700,480)]
    wg=[(205,480),(240,430),(225,405),(265,385),(300,352),(345,345),(330,305),(380,315),(450,340),(520,370),(640,420),(740,480),(820,560),(850,612),(700,618),(520,610),(400,600),(320,570),(260,530)]
    nk=[(960,592),(962,500),(945,400),(915,300),(890,220),(868,130),(872,80),(905,40),(955,22),(1010,32),(1050,55),(1010,72),(1000,130),(965,146),(985,190),(1010,270),(1045,360),(1078,440),(1095,530),(1100,600),(1060,625)]
    o.append(shape(T(tail),.45,w,body,rng,.55,34,1));o.append(shape(T(bod),.04,w,body,rng,.55,52,1))
    o.append(shape(T(far),.62,w,lambda x,y:mix(wing(x,y),(.78,.82,.88),.35),rng,.55,44,1));o.append(shape(T(wg),.36,w,wing,rng,.6,46,0))
    for k,(a,b,c_) in enumerate([((235,430),(420,440),(640,520)),((225,478),(400,490),(640,560)),((290,385),(470,410),(660,478)),((262,525),(420,545),(640,592)),((345,345),(500,385),(680,462))]):
        o.append(split_line(bend(T([a,b,c_]),30),w*.62,(.66,.71,.79),w*4.5,.3,rng))
    o.append(shape(T(nk),1.25,w,neck,rng,.6,40,1))
    o.append(shape(T([(1000,58),(1045,52),(1082,72),(1084,105),(1050,108),(1040,75),(1012,130),(1003,132),(998,85),(975,66)]),.5,w*.8,(.10,.10,.12),rng,.4,None,0))
    o.append(shape(T([(1040,75),(1052,108),(1090,140),(1117,165),(1108,178),(1060,152),(1006,130)]),.72,w*.8,(.93,.42,.12),rng,.5,None,0))
    o.append(stitch(*T((1090,150)),*T((1117,180)),w*.7,(.12,.1,.1),0,.2)[None]);o.append(knot(*T((982,66)),max(2.2,w*.5),(.06,.06,.08),.6,rng))
    o.append(split_line(T([(25,515),(110,560),(200,655),(560,664),(1090,658)]),w*.7,(.50,.57,.66),w*5,.25,rng))
    return np.concatenate(o)
def girl(rng,s=1.,w=5.):
    """A girl about to let a stone go, traced from a photograph (units: 756×875), her feet at (310,770)."""
    T=lambda p:(np.asarray(p,float)-[310,770])*s;I=lambda x,y:(x/s+310,y/s+770)
    def cloth_(a,b,fx=260,wd=150,fold=0):
        def f(x,y):
            X,Y=I(x,y);k=np.clip((X-fx)/wd,0,1);q=mix(a,b,k);return q*(1-.16*(math.sin(Y/13+X/19)>.5)*fold)
        return f
    jean=cloth_(rgb('#5f7fa6'),rgb('#27374f'),285,100,1);wool=cloth_(rgb('#fffbf0')*1.16,rgb('#e6d6ba'),300,150,1)
    skin=cloth_(rgb('#efc3a2'),rgb('#c98e70'),120,160);o=[]
    boot=rgb('#3f4a34')
    # far leg, near leg, boots
    far_=cloth_(rgb('#54739a'),rgb('#22314a'),330,110,1)
    o.append(shape(T([(335,440),(398,425),(425,500),(440,575),(452,650),(462,722),(412,728),(396,655),(376,590),(345,520)]),1.45,w,far_,rng,.35,36,1))
    o.append(shape(T([(404,668),(464,662),(468,722),(502,744),(506,764),(420,768),(404,752)]),1.4,w,boot*.9,rng,.5,30,0,edge=boot*.5,edgew=w*.7));o.append(shape(T([(400,656),(464,650),(465,672),(403,678)]),.05,w*.9,rgb('#b8a88a'),rng,.4))
    o.append(shape(T([(296,455),(385,430),(384,520),(362,600),(322,680),(300,735),(236,735),(252,680),(288,600),(304,540)]),1.85,w,jean,rng,.4,36,1))
    o.append(shape(T([(226,690),(308,692),(302,745),(334,768),(330,784),(262,782),(218,768)]),1.4,w,boot,rng,.5,30,0,edge=boot*.55,edgew=w*.7))
    o.append(shape(T([(242,670),(314,672),(310,696),(238,694)]),.05,w*.9,rgb('#d8c9ab'),rng,.4))
    # body in a cream jumper, sleeve and arm behind her
    o.append(shape(T([(290,195),(330,180),(385,200),(415,250),(420,320),(398,350),(396,440),(345,470),(290,470),(285,380),(272,300),(258,245)]),1.45,w,wool,rng,.35,30,1,edge=rgb('#a08d74'),edgew=w*.55))
    for y in(456,466): o.append(split_line(T([(290,y),(345,y+2),(397,y-20)]),w*.8,rgb('#b9a78f'),w*2,.3,rng))
    o.append(shape(T([(300,190),(335,215),(300,268),(230,330),(172,378),(145,352),(205,300),(255,240)]),2.35,w,cloth_(rgb('#fffaea')*1.3,rgb('#ecdcc0')*1.2,180,170,1),rng,.35,26,1,edge=rgb('#a08d74'),edgew=w*.55))
    o.append(shape(T([(150,350),(170,376),(150,395),(142,425),(118,430),(108,398),(120,370)]),2.,w*.8,skin,rng,.35,None,1))
    o.append(shape(T([(78,424),(100,410),(142,414),(150,428),(120,440),(88,438)]),.1,w*.8,rgb('#4d5663'),rng,.4,None,1,edge=rgb('#262b33'),edgew=w*.55))
    # satchel
    o.append(split_line(T([(300,200),(330,260),(318,340)]),w*1.1,rgb('#5b3524'),w*3.5,.4,rng))
    o.append(shape(T([(255,350),(328,325),(326,430),(292,480),(212,462),(226,410)]),1.2,w,cloth_(rgb('#a2603a'),rgb('#5b3524'),230,90),rng,.5,26,0,edge=rgb('#3b2117'),edgew=w*.7))
    o.append(split_line(T([(238,424),(290,408),(326,372)]),w*.7,rgb('#e0a565'),w*3,.4,rng))
    # head and hair
    o.append(shape(T([(352,170),(382,176),(380,214),(350,205)]),1.4,w*.8,rgb('#dba685'),rng,.3))
    o.append(shape(T([(425,120),(446,130),(450,152),(446,170),(430,186),(405,180)]),1.5,w*.8,rgb('#eebd9c'),rng,.3,None,1))
    hc=[rgb(c) for c in('#b4491f','#8f3417','#cf6a2d','#6e2712','#e0854a')]
    o.append(shape(T([(356,120),(372,98),(400,88),(430,98),(442,125),(440,190),(462,250),(478,292),(440,320),(410,322),(405,250),(380,205),(352,190)]),1.35,w,rgb('#7c2c14'),rng,.4,34,1))
    for k in range(30):
        t=k/29;a=(358+80*t,122-34*math.sin(t*3.1)+8);b=(362+82*t+rng.normal(0,3),196-6*t);c=(398+76*t+rng.normal(0,5),318-34*t+rng.normal(0,10))
        o.append(split_line(bend(T([(400+10*(t-.5),90+rng.uniform(0,6)),a if t<.5 else (a[0],a[1]),b,c][1:]),24),w*.72,hc[rng.integers(5)],w*7,.6,rng))
    return np.concatenate([q for q in o if len(q)])

def boathouse(rng,s=1.,w=4.):
    """The Duke of Portland's boathouse on Ullswater, measured from the photograph (units: its 380×190 cut); foot of the doors at (185,178)."""
    T=lambda p:(np.asarray(p,float)-[185,178])*s;o=[]
    oak_=[rgb(c) for c in('#c9743b','#b5602c','#dd8f52')];dk=rgb('#6b3318')
    stone=[rgb(c) for c in('#8c857b','#6f6b68','#a39a8b','#5b5a5c','#b8ab97','#7d7370')]
    def wall(pts,lt,step=5.2):
        """Rubble wall: courses of short stitches, each stone two or three threads of one colour."""
        P=np.array(pts,float);m=P.min(0);M=P.max(0);y=m[1];pol=P.astype(np.float32).reshape(-1,1,2)
        o.append(shape(T(pts),0,w*1.1,rgb('#4a4747')*lt,rng,.1,30))
        while y<M[1]:
            x=m[0]+rng.uniform(-6,0)
            while x<M[0]:
                l=rng.uniform(5,12);a,b=max(x,m[0]),min(x+l*.88,M[0])
                c=stone[rng.integers(6)]*lt*rng.uniform(.88,1.12)
                for d in(0,step*.45):
                    xm=(a+b)/2
                    if b-a>2 and cv2.pointPolygonTest(pol,(float(a+1),float(y+d)),False)>0 and cv2.pointPolygonTest(pol,(float(b-1),float(y+d)),False)>0: o.append(stitch(*T((a,y+d)),*T((b,y+d+rng.normal(0,.3))),w*.92,c*rng.uniform(.95,1.06),0,.25)[None])
                x+=l
            y+=step
    beam=lambda a,b,wd,c:shape(T([(a[0],a[1]-wd/2),(b[0],b[1]-wd/2),(b[0],b[1]+wd/2),(a[0],a[1]+wd/2)]) if abs(b[0]-a[0])>=abs(b[1]-a[1]) else T([(a[0]-wd/2,a[1]),(a[0]+wd/2,a[1]),(b[0]+wd/2,b[1]),(b[0]-wd/2,b[1])]),math.atan2(b[1]-a[1],b[0]-a[0]),w*.95,c,rng,.5)
    wall([(248,58),(342,62),(342,146),(246,166)],.62);wall([(112,60),(174,30),(244,60),(248,166),(214,172),(214,178),(126,178),(126,110),(112,100)],1.02)
    # slate roof
    def slate(x,y): X=x/s+185;return mix(rgb('#7d8590'),rgb('#4d525c'),np.clip((X-180)/170,0,1))*rng.uniform(.86,1.14)
    o.append(shape(T([(173,21),(284,33),(300,40),(348,62),(243,57)]),.53,w,slate,rng,.45,9*s,edge=rgb('#383b44'),edgew=w*.8))
    o.append(shape(T([(286,36),(300,36),(299,56),(287,53)]),0,w*.9,rgb('#b3a793'),rng,.3));o.append(shape(T([(290,26),(297,26),(297,37),(290,37)]),1.57,w*.9,rgb('#b04a33'),rng,.4))
    # shade under the gable, the round door
    o.append(shape(T([(120,58),(174,33),(232,58),(228,63),(174,40),(126,63)]),.1,w,rgb('#3a3433'),rng,.1))
    o.append(shape(T([(172,100),(172,72),(178,62),(186,59),(194,62),(199,72),(199,100)]),1.57,w,rgb('#33241e'),rng,.3));o.append(split_line(T([(172,100),(172,72),(178,62),(186,58),(194,62),(199,72),(199,100)]),w,oak_[2],w*4,.5,rng))
    o.append(shape(T([(205,66),(212,66),(212,86),(205,86)]),1.57,w*.8,rgb('#2f3740'),rng,.5));o.append(shape(T([(136,64),(143,64),(143,84),(136,84)]),1.57,w*.8,rgb('#2f3740'),rng,.5))
    # under the balcony, doors, braces
    o.append(shape(T([(112,112),(246,112),(240,121),(120,121)]),.02,w,rgb('#2f2827'),rng,.1));o.append(shape(T([(154,118),(214,118),(214,179),(154,179)]),1.57,w,rgb('#2c1c16'),rng,.2))
    for k in range(15): x=156+k*4.05;o.append(split_line(T([(x,119),(x,176)]),w*.95,oak_[k%3]*rng.uniform(.8,.98),18*s,.4,rng)) if k!=7 else None
    for y in(127,166): o.append(split_line(T([(155,y),(213,y)]),w*.8,dk,14*s,.3,rng))
    for a,b,c in(((120,113),(126,130),(128,150)),((142,113),(149,130),(152,150)),((213,113),(217,130),(219,150)),((236,113),(242,130),(245,150))): o.append(split_line(bend(T([a,b,c]),14),w*1.35,oak_[1],w*4,.5,rng))
    # balcony
    o.append(shape(T([(103,76),(246,76),(246,101),(103,101)]),0,w,rgb('#5a4a42'),rng,.05,30)) if False else None
    for x in(113,234): o.append(beam((x,58),(x,76),4,oak_[0]))
    n=29
    for k in range(n): x=106+k*(118/n);o.append(stitch(*T((x,76)),*T((x,101)),w*.72,oak_[k%3]*1.02,0,.5)[None])
    for k in range(4): x=229+k*4.6;o.append(stitch(*T((x,76)),*T((x,101)),w*.72,oak_[1]*.8,0,.4)[None])
    o.append(beam((103,75),(246,75),3.4,oak_[2]));o.append(beam((101,105),(248,105),8.5,oak_[0]));o.append(split_line(T([(101,110),(248,110)]),w*.7,dk,14*s,.3,rng))
    for x in(104,164,225,245): o.append(beam((x,71),(x,112),4.6,oak_[2] if x<240 else oak_[1]))
    # barge boards
    for a,b,c in(((174,25),(106,57),oak_[2]),((174,25),(243,58),oak_[0])):
        a,b=np.array(a),np.array(b)
        for d in(-2.,1.2,4.): o.append(split_line(T([a+[0,d],b+[0,d]]),w*1.05,c*(1.06-.05*d),20*s,.5,rng))
    # slipway and jetty
    o.append(shape(T([(214,178),(246,166),(300,150),(350,143),(368,146),(330,160),(272,181)]),-.28,w,lambda x,y:rgb('#b5a48e')*rng.uniform(.92,1.06),rng,.3,16*s))
    o.append(shape(T([(100,158),(128,158),(128,178),(100,178)]),0,w,rgb('#6b645c'),rng,.2,12*s))
    for x in np.r_[np.linspace(10,96,9)]: o.append(split_line(T([(x,154),(x,183)]),w*1.1,rgb('#5a3c2b')*rng.uniform(.8,1.15),12*s,.3,rng))
    for d in(-1.5,1.2): o.append(split_line(T([(6,161+d),(128,159+d)]),w*1.05,mix(oak_[1],rgb('#7a5b49'),.35)*(1.1-.08*d),18*s,.4,rng))
    return np.concatenate([q for q in o if q is not None and len(q)])

def oakleaf(x,y,L,a,rng,col=('#a4552a','#7c3a1c','#c98240'),w=4.):
    """A fallen oak leaf: two halves of satin that meet at the rib, lobes at the edge."""
    c=[rgb(q) for q in col];t=np.linspace(0,1,60);wd=np.sin(np.pi*t**.8)**.8*(.20+.07*np.cos(t*2*np.pi*4.2))*L
    R=np.array([[math.cos(a),-math.sin(a)],[math.sin(a),math.cos(a)]]);G=lambda p:np.asarray(p)@R.T+[x,y];o=[]
    for s_ in(-1,1): o.append(shape(G(np.vstack([np.stack([t*L,wd*s_],1),[[L,0],[0,0]]])),a+s_*.95,w,(lambda X,Y,k=c[0] if s_<0 else c[1]:mix(k,c[2],rng.random()*.35)),rng,.5))
    o.append(split_line(G([(-L*.22,L*.05),(0,0),(L*.5,L*.015),(L*.97,0)]),w*.8,c[2]*1.15,w*4,.5,rng));return np.concatenate(o)
