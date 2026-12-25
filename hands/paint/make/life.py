"""life.py: what lives there. woman(), goosander(), reeds(), rings()"""
from scene import *
def _flat(cv,P,c,hw,ang,seed,j=.03,streak=.03,wob=.6):
    """a shape filled with parallel marks of one colour"""
    sh=cv.c.shape[:2]; P=round_(P,2,.2); m=poly(sh,P,.6,wob*.5,seed); cx,cy=P.mean(0); d=np.array([math.cos(ang),math.sin(ang)]);n=np.array([-d[1],d[0]]); a=(P-[cx,cy])@d; b=(P-[cx,cy])@n; r=np.random.default_rng(seed)
    for t in np.arange(b.min(),b.max()+hw,hw*1.2): 
        q=np.array([cx,cy])+n*t; lay(cv,[q+d*(a.min()-hw),q+d*(a.max()+hw)],hw,np.clip(np.array(c)*(1+r.normal(0,j)),0,1),clip=m,streak=streak,rag=0,seed=int(r.integers(1e6)))
    return m
def woman(cv,x,y,s,src='src/manB.jpg'):
    """A woman who has just let the stone go: red jumper, black wool hat, jeans turned up. After one figure in manB.jpg, drawn by hand in the px of a 900 x 1050 enlargement; x,y her front foot, s px for one of those"""
    q=lambda P:[(x+(a-720)*s,y+(b-990)*s) for a,b in P]; r=cv.r
    F=lambda P,c,hw,ang,seed,**k:_flat(cv,q(P),c,max(1.4,hw*s),ang,seed,**k)
    L=lambda P,w,c,**k: lay(cv,q(P),np.array(w,float)*s if np.ndim(w) else w*s,c,**k)
    # her shadow on the stones, to the lower left
    V=q([(790,1012),(560,1000),(330,960),(60,930),(-160,935),(-60,900),(60,880),(300,905),(560,955),(700,960)]); m=poly(cv.c.shape[:2],round_(V),2.,2,4)
    for t in range(8): L([(-200,885+t*10),(200,900+t*13),(800,950+t*10)],8,(.20,.18,.24),clip=m*.62,dry=.2)
    J=[(.16,.21,.33),(.24,.32,.47),(.36,.47,.62),(.52,.64,.76)]; Rr=[(.36,.06,.12),(.58,.09,.12),(.80,.17,.13),(.93,.35,.22)]
    back=[(300,370),(278,440),(290,520),(310,600),(320,675),(230,718),(105,752),(125,810),(165,862),(240,880),(330,822),(412,760),(442,650),(458,500),(380,475),(328,440)]
    front=[(440,470),(560,455),(690,480),(712,520),(726,590),(738,700),(766,842),(640,887),(626,760),(624,612),(560,562),(500,535),(448,522)]
    F([(52,868),(80,825),(130,810),(182,858),(172,890),(75,896)],(.25,.24,.30),10,.4,1); L([(56,890),(110,900),(176,893)],5,(.86,.84,.80))
    F(back,J[1],22,1.9,2); mb=poly(cv.c.shape[:2],q(back),.6)
    L([(300,400),(296,520),(330,640),(330,700)],24,J[0],clip=mb,dry=.3); L([(340,700),(240,760),(130,800)],20,J[0],clip=mb,dry=.4)
    L([(400,490),(405,600),(380,690),(300,750)],26,J[2],clip=mb,dry=.3); L([(425,520),(428,610),(400,700)],10,J[3],clip=mb,dry=.6); L([(385,700),(290,765),(170,815)],10,J[2],clip=mb,dry=.6); L([(340,560),(360,650),(400,665)],4,J[0],dry=.5)
    F([(108,744),(80,788),(86,838),(128,822),(118,784)],(.74,.80,.86),12,1.4,3)
    F([(640,900),(700,902),(772,880),(802,965),(798,1008),(742,992),(652,945)],(.20,.19,.27),12,.5,5); L([(650,948),(735,998),(800,1014)],6,(.92,.89,.82)); L([(700,915),(716,950)],5,(.95,.72,.25)); L([(722,908),(742,945)],5,(.95,.72,.25))
    F(front,J[1],24,1.45,4); mf=poly(cv.c.shape[:2],q(front),.6)
    L([(460,505),(570,545),(640,620),(645,760),(660,880)],26,J[0],clip=mf,dry=.25); L([(690,500),(706,600),(715,720),(742,840)],17,J[2],clip=mf,dry=.3); L([(700,520),(718,600),(728,700)],7,J[3],clip=mf,dry=.6); L([(560,470),(640,490),(700,505)],14,J[0],clip=mf)
    F([(636,884),(770,836),(780,882),(702,906),(645,912)],(.80,.85,.90),12,-.3,6); L([(640,896),(710,892),(778,868)],4,(.55,.63,.74),dry=.4)
    jum=[(572,108),(520,125),(478,190),(390,262),(326,316),(310,380),(330,450),(380,484),(470,497),(560,468),(640,492),(735,516),(778,482),(768,430),(702,415),(665,378),(660,330),(610,200)]
    F(jum,Rr[1],26,2.5,7); mj=poly(cv.c.shape[:2],q(jum),.6)
    L([(320,390),(345,455),(440,482),(540,470)],22,Rr[0],clip=mj,dry=.2); L([(470,400),(560,455),(650,485),(735,512)],15,Rr[0],clip=mj,dry=.3)
    L([(560,130),(490,215),(400,290),(340,345)],26,Rr[2],clip=mj,dry=.35); L([(545,140),(470,215),(390,275)],10,Rr[3],clip=mj,dry=.6)
    L([(545,330),(610,395),(680,430),(755,455)],24,Rr[2],clip=mj,dry=.2); L([(580,365),(670,415),(755,440)],8,Rr[3],clip=mj,dry=.55); L([(480,300),(470,380),(500,440)],7,Rr[0],clip=mj,dry=.6); L([(420,330),(400,400),(420,450)],6,Rr[0],clip=mj,dry=.7)
    H=(.25,.15,.12)
    F([(660,280),(690,300),(700,312),(694,335),(676,352),(655,335)],(.76,.50,.41),8,1.,12,wob=0)
    F([(530,205),(600,235),(662,240),(668,285),(690,318),(668,352),(692,412),(640,392),(596,356),(545,308)],H,14,1.1,8)
    for k in range(8): L([(556+k*11,240+k*3),(580+k*11,310+k*5),(606+k*10,360+k*5)],5,np.array(H)*r.uniform(.8,2.0),dry=.5)
    F([(645,236),(742,190),(750,206),(766,232),(752,240),(754,256),(746,264),(738,290),(716,304),(690,304),(664,286)],(.91,.70,.57),8,-.5,9,wob=0); L([(662,262),(684,296),(716,304)],9,(.72,.45,.37),dry=.3); L([(742,206),(752,226)],5,(.99,.86,.74)); L([(708,262),(724,268)],7,(.90,.55,.46),dry=.5); L([(716,226),(734,219)],4,(.20,.12,.12)); L([(712,214),(734,206)],3,(.35,.20,.16)); L([(732,272),(748,266)],3.4,(.62,.22,.20))
    hat=[(560,150),(575,100),(620,74),(690,85),(735,130),(750,186),(655,240),(600,248),(560,225)]
    F(hat,(.13,.15,.22),16,1.2,10); mh=poly(cv.c.shape[:2],q(hat),.6); L([(650,92),(705,115),(735,165)],13,(.30,.35,.46),clip=mh,dry=.4); L([(565,218),(640,225),(745,178)],8,(.22,.25,.34),clip=mh,dry=.3); L([(690,100),(726,140)],4,(.55,.62,.72),clip=mh,dry=.5)
    F([(764,432),(790,424),(812,440),(806,466),(780,490),(766,470)],(.93,.72,.58),8,.3,11); L([(790,432),(822,436)],5,(.95,.76,.62)); L([(774,484),(800,470)],4,(.70,.44,.36))

def goosander(cv,x,y,w_,M=None):
    """A drake goosander after goosA.jpg; x,y left end of the waterline, w_ its length"""
    im=load('src/cut/goos.png','RGBA'); h_=int(206*w_/664*1.06); im=cv2.resize(im,(int(w_),h_),interpolation=cv2.INTER_AREA); H,W=cv.c.shape[:2]; k=w_/664.; 
    q=lambda P:[(x+a*k,y+(b-200)*k*1.06) for a,b in P]; L=lambda P,w,c,**kk: lay(cv,q(P),np.array(w,float)*k if np.ndim(w) else w*k,c,**kk)
    # what the water gives back of it, broken
    r=cv.r
    for t in range(46):
        d=r.uniform(4,175); u=r.uniform(110,560) if d<95 else r.uniform(110,240); c=(.90,.90,.86) if d<95 and r.random()<.85 else (.17,.24,.32); l=r.uniform(30,120)
        if u<215 and d>80: c=(.10,.18,.18)
        L([(u-l/2+r.normal(0,6),200+d),(u,200+d+r.normal(0,3)),(u+l/2,200+d)],r.uniform(4,8),c,dry=.3,op=.85)
    m=np.zeros((H,W),np.float32);R=np.zeros((H,W,3),np.float32); X,Y=int(x),int(y-h_*200/206); ys,xs=slice(max(0,Y),min(H,Y+h_)),slice(max(0,X),min(W,X+int(w_))); s=im[ys.start-Y:ys.stop-Y,xs.start-X:xs.stop-X]; m[ys,xs]=s[...,3]; c=s[...,:3]
    l=c.mean(2); sat=c.max(2)-c.min(2); P=planes(cv2.GaussianBlur(l,(0,0),1),(.12,.3,.55,.86),[(.07,.10,.12),(.12,.22,.22),(.42,.44,.47),(.80,.80,.80),(.97,.94,.88)]); P=np.where((c[...,0]>c[...,1]*1.6)[...,None]&(l>.12)[...,None],np.array((.76,.17,.12),np.float32),P); yy=np.linspace(0,1,s.shape[0])[:,None,None]; P=P*(1-.20*np.clip((yy-.72)/.28,0,1)*(l>.5)[...,None]*np.array((1.1,.9,.55))); R[ys,xs]=P
    region(cv,R.astype(np.float32),(m>.5).astype(np.float32),(max(2.5,11*k),max(1.6,5*k),1.3),ratio=3.5,theta=.1,trust=.8,err=(0,.03,.03),thr=.2,dry=(0,.1,.2),streak=.03,jit=.015,seed=4,clip=cv2.GaussianBlur(m,(0,0),.5),pull=.2)
    L([(105,80),(60,82),(8,84)],[8,6,3],(.80,.17,.12)); L([(4,84),(3,92)],3,(.45,.1,.1)); L([(150,20),(180,28),(196,60)],7,(.13,.36,.30),dry=.5); L([(110,42),(114,43)],5,(.05,.05,.06)); L([(112,40),(114,41)],1.8,(.95,.93,.88))
    L([(224,146),(300,114),(400,101),(500,111),(590,140)],[7,11,11,10,5],(.09,.11,.15),dry=.2)
    L([(240,130),(300,105),(400,92),(500,110)],6,(.32,.35,.40),dry=.6)
    L([(105,203),(250,209),(420,208),(560,196)],4,(.10,.20,.25),dry=.3); L([(60,212),(150,218),(300,216)],3,(.90,.93,.93),dry=.5); L([(430,214),(560,212),(700,220)],3,(.86,.91,.93),dry=.7); L([(560,200),(680,206),(780,224)],3,(.75,.84,.90),dry=.8)

def rings(cv,x,y,a,n=3,seed=0,light=(.95,.95,.90),dark=(.12,.25,.34)):
    """where the stone touched: flat rings, thicker in front, with a few drops"""
    r=np.random.default_rng(seed)
    for k in range(n):
        A=a*(k+.75)/n; 
        for t0,t1,c,w in ((200,335,light,1.),(20,160,light,1.3),(30,150,dark,1.1)):
            t=np.radians(np.linspace(t0+r.uniform(-12,12),t1+r.uniform(-12,12),9)); o=2.5 if c is dark else 0
            lay(cv,np.stack([x+np.cos(t)*A,y+o*a/60+np.sin(t)*A*.24],1),np.sin(np.linspace(.15,3.0,9))*max(1.,a*.022)*w,c,dry=.35,smooth=False,op=.95-.18*k)
    for k in range(7): u=r.normal(0,a*.16); v=r.uniform(.06,.5)*a; lay(cv,[(x+u,y-v),(x+u*1.15,y-v-r.uniform(2,6)*a/60)],r.uniform(1,2.4)*a/60+.5,light)
def reeds(cv,x0,x1,ybase,h_,n,seed=0,lean=-.12,heads=.35):
    """Common reed, late October: straw and grey-green stems, blades that break over, a few dark plumes; each stands in the water and gives a short broken reflection"""
    r=np.random.default_rng(seed); S=[(.34,.30,.18),(.55,.47,.24),(.74,.62,.33),(.88,.77,.47),(.47,.48,.24)]
    its=sorted([(ybase(x)+r.normal(0,14),x) for x in r.uniform(x0,x1,n)])
    for i,(yb,x) in enumerate(its):
        H=h_*r.uniform(.55,1.05); c=np.array(S[r.choice(5,p=[.25,.27,.22,.1,.16])]); l=lean+r.normal(0,.06); w=r.uniform(2.2,3.8)*h_/520
        for k in range(5): d=r.uniform(3,H*.24); xx=x-l*d*.8+r.normal(0,1.5+d*.04); lay(cv,[(xx-9,yb+d),(xx+9,yb+d+r.normal(0,1))],r.uniform(1.2,2.4),c*.72,dry=.4,op=.75)
        P=[(x,yb),(x+l*H*.3,yb-H*.35),(x+l*H*.75,yb-H*.7),(x+l*H*1.25,yb-H)]; lay(cv,P,[w,w*.9,w*.7,w*.4],c,dry=.1); 
        if i%3==0: lay(cv,[(p[0]+w*.5,p[1]) for p in P[:3]],w*.3,np.clip(c*1.35,0,1),dry=.5)
        for k in range(r.integers(1,4)):
            t=r.uniform(.25,.85); s=1 if r.random()<.35 else -1; bx,by=x+l*H*t*1.05,yb-H*t; Lb=h_*r.uniform(.18,.36); cc=np.array(S[r.integers(1,5)])
            lay(cv,[(bx,by),(bx+s*Lb*.35,by-Lb*.42),(bx+s*Lb*.75,by-Lb*.38),(bx+s*Lb*1.05,by-Lb*r.uniform(-.1,.2))],[w*.6,w*1.5,w*1.2,w*.15],cc*r.uniform(.85,1.1),dry=.2)
        if r.random()<heads:
            tx,ty=P[-1]
            for k in range(44):
                t=k/44; a=.09*h_*math.sin(math.pi*min(1,.12+t*.95))*.30; px=tx-t*h_*.012-(1-t)**2*0+l*h_*(-.13*t+.02)*-.2; py=ty-h_*.10+t*h_*.15; sd=r.choice([-1,1,-1]); lh=h_*r.uniform(.022,.05)
                lay(cv,[(px,py),(px+sd*a*.6,py+lh*.45),(px+sd*a*.8-1,py+lh)],h_*.0042,np.array([(.33,.22,.18),(.47,.33,.25),(.64,.48,.36),(.76,.62,.48)][r.integers(4) if sd>0 else r.integers(3)]),dry=.4)
