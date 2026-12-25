"""Ten upcards, and out of a hundred deals how often each breaks: chips on edge in the dealer's tray."""
from views import *
FACE={2:'2C',3:'3D',4:'4S',5:'5H',6:'6C',7:'7D',8:'8S',9:'9H',10:'TC',1:'AS'}
def chips(n,first):
    """what lies in one groove: every fifth chip is of another colour, so that one can count"""
    return n
def upcard(u,f,X,Y,turn,z,dx,dv):
    reg('up-%d'%u,'rest',playing(f[0],f[1],X,Y,turn,z=z)); o=playing(f[0],f[1],X+dx,Y+dv,turn-4.5,z=z+24,scale=1.05,name='lift'); reg('up-%d'%u,'lifted',o)
def halftray(ups,E,x,y,s,look,seed,deep=205,p=41.,turn=-90,size=24):
    """five grooves of the dealer's float lying across; x,y points of its upper left inner corner"""
    r=np.random.default_rng(seed); W=p*5; st=mat('steel','#b9b4aa',rough=.28,metal=1); ln=mat('lining','#2b2523',rough=.6,spec=.3,noise=(.8,.03)); obs=[]; N=16; V=[];F=[]
    for yy in (0,deep):
        for i in range(5):
            for j in range(N+1): a=math.pi*(1+j/N); V.append((p*(i+.5)+19.9*math.cos(a),yy,24+20.4*math.sin(a)*.8))
    m=(N+1)*5; F=[(i,i+1,i+1+m,i+m) for i in range(m-1)]; obs.append(body('grooves',V,F,ln))
    for a in ((-6,W+6,-7,0),(-6,W+6,deep,deep+7),(-6,0,0,deep),(W,W+6,0,deep)): obs.append(boxm('rim',*a,0,26,st,2))
    for i,u in enumerate(ups):
        yy=3.
        for q in range(BUST[u]):
            o=chip(look[1] if q%5==4 else look[0],0,0,0); o.rotation_euler=(Matrix.Rotation(math.radians(-90),3,'X')@Matrix.Rotation(float(r.uniform(0,6.28)),3,'Z')).to_euler(); o.location=((p*(i+.5)+r.normal(0,.12))*U,yy*U,(24+4+r.normal(0,.15))*U); yy+=3.36; obs.append(o)
    X,Y=E.at(x,y); g=group(obs,X,Y,turn)
    for i,u in enumerate(ups):
        n=str(BUST[u]); k=BUST[u]*3.36
        g+=decal('n%d'%u,n,size,X+k+10,Y-p*(i+.5)-size*.36,27,CREAM,900) if turn else decal('n%d'%u,n,size,X+p*(i+.5)-width(n,T('Besley',900,size))/2-1,Y+k+10,27,CREAM,900)
    return g
LINE_='A six is the dealer’s worst card. Stand on hard 12 and up, and let the dealer break. This is the card to double and split against.'
def scene(px,form='phone',parts=None,words=True):
    if form=='desk': return desk(px,parts,words)
    t.reset(); on=lambda n:parts is None or n in parts; s=1.18; E=Eye(390,844,90,1500*s,1500); E.put(px); w=Words(E); p=41; row=p*s; y0,y1=101,101+5*row+44
    def printing(c):
        w(c,'A six breaks 42 times',20,117,30,800); w(c,'in 100. A seven, 26.',20,117,54,800)
        w(c,'One chip for each time in 100 the dealer goes over 21.',12.6,16,81,500)
        w(c,'From 7 up, play as if a ten lay below.',13.4,240,y0+5*row+28,700,GOLD,'m')
    x0,v0=E.at(0,0),E.at(390,844); c=flat.Cloth(-190,190,-400,380,px=6); t.cloth(c,c.make(printing))
    for k,(ups,y,look) in enumerate(((UPS[:5],y0,(901,902)),(UPS[5:],y1,(903,902)))):
        halftray(ups,E,118,y,s,look,3+k)
        for i,u in enumerate(ups):
            f=FACE[u]; r=np.random.default_rng(u*7); X,Y=E.at(10+63.5*s/2+r.normal(0,.6),y-3+i*row+88.9*s/2); upcard(u,f,X,Y,float(r.normal(0,.7)),(i+5*k)*.42,13/s,3/s)
    reg('back','rest',back(E,56,29)); VC=E.at(195,235)[1]+560; t.rail((E.at(195,816)[1]+900,900),a0=70,a1=110)
    light(2.05,0,40); return E
def desk(px,parts=None,words=True):
    t.reset(); s=2.55; E=Eye(1440,900,90,2000*s,2000); E.put(px); w=Words(E); p=41; x0=40; x1=x0+5*p*s+52; deep=172; yb=616
    def printing(c):
        w(c,'A six breaks 42 times in 100.',39,196,62,900,track=-.3); w(c,'A seven, 26.',39,196,107,900,GOLD,track=-.3)
        w(c,'One chip for each time in 100 the dealer goes over 21.',17,484,106,500)
        for i,q in enumerate(('From 7 up,','play as if a','ten lay below.')): w(c,q,22,1226,560+i*28,700,GOLD)
    a,b=E.at(-10,-10); a1,b1=E.at(1450,910); c=flat.Cloth(a,a1,b1,b,px=5.5); t.cloth(c,c.make(printing))
    for k,(ups,x,look) in enumerate(((UPS[:5],x0,(901,902)),(UPS[5:],x1,(903,902)))):
        halftray(ups,E,x,yb,s,look,3+k,deep=deep,turn=0,size=23)
        for i,u in enumerate(ups):
            f=FACE[u]; r=np.random.default_rng(u*7); X,Y=E.at(x+(i*p-3)*s+63.5*s/2+r.normal(0,1),yb+24+r.normal(0,1.5)+88.9*s/2); upcard(u,f,X,Y,float(r.normal(0,.7)),(i+5*k)*.42,2,10)
    reg('back','rest',back(E,96,50,152,65)); t.rail((E.at(720,874)[1]+3600,3600),a0=82,a1=98); light(2.2,0,30); return E
LINES={'phone':dict(text=(20,708,350,16,500,CREAM,False,4),prev=(20,797,180,15,600,CREAM,False,1),next=(374,797,190,15,600,CREAM,False,1)),
       'desk':dict(text=(968,44,450,19,500,CREAM,False,4),prev=(1226,776,200,17,600,CREAM,False,1),next=(1226,806,200,17,600,CREAM,False,1,'left'))}
SAY_={'text':LINE_,'prev':PREV['ten'],'next':NEXT['ten']}
FLAT=(); FIRST={'up-6':'lifted'}; OVER={'up-%d'%u:2+i for i,u in enumerate(UPS)}
