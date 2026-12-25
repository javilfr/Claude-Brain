from build import *
def plaque(word,s=1):
    w,d,h,R=.036,.0465,.0042,.0042; V=[];UV=[];F=[]; prof=[(-.0007,h),(-.0002,h-.0003),(0,h-.0010),(0,.0008),(-.0006,0)]; out=[]
    for q,(cx,cy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
        for i in range(10): a=math.pi/2*(q+i/9); out.append((cx*(w/2-R),cy*(d/2-R),math.cos(a),math.sin(a)))
    n=len(out)
    for ins,z in prof:
        for cx,cy,a,b in out: x,y=cx+(R+ins)*a,cy+(R+ins)*b; V.append((x,y,z)); UV.append((x/w+.5,y/d+.5))
    F=[tuple(range(n))]+[(j*n+i,(j+1)*n+i,(j+1)*n+(i+1)%n,j*n+(i+1)%n) for j in range(len(prof)-1) for i in range(n)]+[tuple(range((len(prof)-1)*n,len(prof)*n))[::-1]]
    o=mesh('plaque_'+word,V,F,[M('plq_'+word,tex='move_'+word,rough=.40,coat=.10 if word!='SPLIT' else 0),M('plqedge'+('s' if word=='SPLIT' else ''),col='#1d3f86' if word!='SPLIT' else '#77766f',rough=.3,coat=.4)],uv=UV,mi=[0]+[0]*n+[1]*(n*(len(prof)-2))+[1]); sharp(o,40); o.scale=(s,)*3; return reg(o,'plaque')
def rounded(w,d,R,k=8):
    out=[]
    for q,(cx,cy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
        for i in range(k): a=math.pi/2*(q+i/(k-1)); out.append((cx*(w/2-R)+R*math.cos(a),cy*(d/2-R)+R*math.sin(a)))
    return out
def slab(name,out,z0,z1,m,bev=0,uvbox=None,mi=None,puff=0):
    n=len(out); V=[(x,y,z0) for x,y in out]+[(x,y,z1) for x,y in out]; F=[tuple(range(n))[::-1],tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
    uv=None
    if uvbox: x0,y0,x1,y1=uvbox; uv=[((x-x0)/(x1-x0),(y-y0)/(y1-y0)) for x,y,_ in V]
    o=mesh(name,V,F,m,smooth=True,uv=uv,mi=mi); sharp(o,40)
    if bev: bevel(o,bev)
    return o
def book(w=.078,d=.110,h=.017,slips=0,seed=3):
    """a thumbed pocket book, closed: boards a little sprung, its leaves uneven, a ribbon out of it"""
    e=group('book',(0,0,0)); p=[]; r=np.random.default_rng(seed); red=M('bookcloth',col='#9d201c',rough=.75,sheen=.4,bump=(2600,.25,.0004)); top=M('bookcover',tex='cover',rough=.62,sheen=.2)
    leaf=[M('leaf%d'%i,col=c,rough=.85) for i,c in enumerate(('#f1e4c2','#e4d2a8','#f7edd2'))]
    n=26; dz=(h-.0044)/n
    for i in range(n):
        o=slab('leaf',[(x+r.normal(0,.0003)-.001,y+r.normal(0,.0003)) for x,y in rounded(w-.006,d-.007,.003,4)],.0022+i*dz,.0022+i*dz+dz*.86,leaf[i%3]); p.append(reg(o,'leaves','leaves'))
    # boards: a grid, bent up at the free edge
    def board(z,m,upk,name):
        X=np.linspace(-1,1,20);Y=np.linspace(-1,1,26); V=[];UV=[]; R=.0035
        for y in Y:
            for x in X:
                px,py=x*w/2,y*d/2; ex,ey=abs(px)-(w/2-R),abs(py)-(d/2-R)
                if ex>0 and ey>0:
                    q=math.hypot(ex,ey)
                    if q>R: px=math.copysign(w/2-R+ex*R/q,px); py=math.copysign(d/2-R+ey*R/q,py)
                V.append((px,py,z+upk*(max(0,x+.2)**2.2*(1.2+.5*y*y)))); UV.append((px/w+.5,py/d+.5))
        F=[(j*20+i,j*20+i+1,(j+1)*20+i+1,(j+1)*20+i) for j in range(25) for i in range(19)]
        o=mesh(name,V,F,m,uv=UV); s=o.modifiers.new('s','SOLIDIFY'); s.thickness=.0021; s.offset=1; bevel(o,.0006,2); return reg(o,'bookcover')
    p.append(board(.0001,red,0,'board0')); p.append(board(h-.0022,top,.0011,'board1'))
    # the spine, round
    V=[];F=[]; 
    for y in (-d/2,d/2):
        for i in range(13): a=math.pi*(.5+i/12); V.append((-w/2+.0015+.0052*math.cos(a),y,h/2+(h/2)*math.sin(a)))
    F=[(i,i+1,13+i+1,13+i) for i in range(12)]; o=mesh('spine',V,F,red); s=o.modifiers.new('s','SOLIDIFY'); s.thickness=.0018; p.append(reg(o,'bookcover'))
    rib=[(.008,-d/2+.01,h*.55),(.009,-d/2-.002,h*.50),(.0100,-d/2-.0040,h*.30),(.0110,-d/2-.0062,.0012),(.0125,-d/2-.0085,.0010)]
    from scipy.interpolate import CubicSpline as CS
    q=CS(range(5),rib)(np.linspace(0,4,40)); V=[];F=[]
    for i,(x,y,z) in enumerate(q): V+=[(x-.0028,y+.0010,max(z,.0008)),(x+.0028,y-.0010,max(z,.0008))]
    F=[(2*i,2*i+1,2*i+3,2*i+2) for i in range(39)]; o=mesh('ribbon',V,F,M('ribbon',col='#e6ab34',rough=.45,sheen=.5)); s=o.modifiers.new('s','SOLIDIFY'); s.thickness=.0004; p.append(reg(o,'ribbon'))
    return under(e,p)
def dayblock(w=.055,d=.059,h=.013,seed=5):
    """a tear-off block: the top leaf lifts at one corner, the stubs of torn days stand under its head"""
    e=group('days',(0,0,0)); p=[]; r=np.random.default_rng(seed); 
    lm=[M('dl%d'%i,col=c,rough=.85) for i,c in enumerate(('#f8efd8','#e8dabb'))]; n=22
    for i in range(n): o=slab('dleaf',[(x+r.normal(0,.0002),y+r.normal(0,.0002)) for x,y in rounded(w,d,.0008,3)],.0016+i*h/n,.0016+i*h/n+h/n*.84,lm[i%2]); p.append(reg(o,'leaves','dleaves'))
    p.append(reg(slab('dback',rounded(w+.005,d+.007,.002,5),0,.0016,M('dback',col='#23467f',rough=.7)),'board'))
    X=np.linspace(-1,1,24);Y=np.linspace(-1,1,24); V=[];UV=[]
    for y in Y:
        for x in X:
            c=max(0,(x-y)/2-.60); V.append((x*w/2-c*c*.010,y*d/2+c*c*.010,.0021+h+c**2*.040+.0003*math.sin(3*x+2*y))); UV.append(((x+1)/2,(y+1)/2))
    o=mesh('today',V,[(j*24+i,j*24+i+1,(j+1)*24+i+1,(j+1)*24+i) for j in range(23) for i in range(23)],[M('today',tex='days',rough=.8)],uv=UV); s=o.modifiers.new('s','SOLIDIFY'); s.thickness=.00025; p.append(reg(o,'print'))
    # the bound head with two brass pins and what is left of the days gone
    p.append(reg(box('dhead',w+.0045,.0085,h+.0050,M('dhead',col='#23467f',rough=.45,coat=.2),.0012,at=(0,d/2+.0008,0)),'board'))
    for x in (-1,1): q=lathe('pin',[(.0001,.0012),(.0014,.0010),(.0019,0)],M('brass'),18); q.location=(x*w*.3,d/2+.0008,h+.0050); p.append(reg(q,'brass'))
    for i in range(9):
        x0=-w/2+.002+i*(w-.004)/9; V=[(x0,d/2-.0034,h+.0026),(x0+(w-.004)/9,d/2-.0034,h+.0026),(x0+(w-.004)/9*.9,d/2-.0034-r.uniform(.0003,.0014),h+.0028+r.uniform(0,.0006)),(x0+r.uniform(0,.002),d/2-.0034-r.uniform(.0002,.0012),h+.0028)]
        p.append(reg(mesh('stub',V,[(0,1,2,3)],lm[0],smooth=False),'leaves','stubs'))
    return under(e,p)
def signstand(w=.098,h=.089,tilt=16):
    e=group('sign',(0,0,0)); p=[]; a=clear(); t=.0022; rx=-tilt
    V=[(-w/2,0,.006),(w/2,0,.006),(w/2,0,.006+h),(-w/2,0,.006+h)]; T=math.radians(tilt)
    def L(x,u,off): return (x,u*math.sin(T)+off*math.cos(T),.007+u*math.cos(T)-off*math.sin(T)*-1*-1)
    o=mesh('sign_print',[L(-w/2+.003,.003,0),L(w/2-.003,.003,0),L(w/2-.003,h-.003,0),L(-w/2+.003,h-.003,0)],[(0,1,2,3)],[M('signp',tex='sign',rough=.35,coat=.3)],smooth=False,uv=[(0,0),(1,0),(1,1),(0,1)]); p.append(reg(o,'print'))
    b=mesh('sign_back',[L(-w/2+.003,.003,.0006),L(w/2-.003,.003,.0006),L(w/2-.003,h-.003,.0006),L(-w/2+.003,h-.003,.0006)],[(3,2,1,0)],[M('signb',col='#e9dcc0',rough=.7)],smooth=False); p.append(reg(b,'board'))
    br=M('brass'); path=[L(-w/2,0,.0),L(w/2,0,0),L(w/2,h,0),L(-w/2,h,0)]
    for i in range(4): A,B=np.array(path[i]),np.array(path[(i+1)%4]); p.append(reg(tube('sign_fr',[A,(A+B)/2,B],.0017,br,8),'brass'))
    for c in path: q=lathe('ball',[(.0001,.0026),(.0018,.0018),(.0026,0),(.0018,-.0018),(.0001,-.0026)],br,16); q.location=c; p.append(reg(q,'brass'))
    p.append(reg(box('sign_foot',w*.62,.040,.0055,M('traywood',col='#6d2f18',rough=.28,coat=.6),.0018,at=(0,.008,0)),'wood'))
    return under(e,p)
def tumbler(r=.034,h=.060,fill=.74,seed=1,lemon=True,z=0):
    """a tumbler: thick foot, four blocks of ice, something amber, a slice of lemon on the rim"""
    e=group('glass',(0,0,0)); p=[]; g=M('glass',col='#ffffff',rough=.0,trans=1,ior=1.12,coat=.6)
    o=lathe('glass',[(.0001,0),(r*.80,0),(r*.86,.002),(r*.93,h*.5),(r,h-.001),(r-.0009,h),(r-.0020,h-.001),(r*.93-.0023,h*.5),(r*.80-.001,.011),(r*.70,.009),(.0001,.0085)],g); p.append(reg(o,'glass'))
    rr=np.random.default_rng(seed); zt=.009+(h-.012)*fill; rad=r*.95-.0022
    o=lathe('drink',[(.0001,.0088),(r*.70,.0093),(r*.80-.0011,.0113),(rad*.97,zt*.7),(rad,zt),(.0001,zt)],M('drink',col='#ffa52e',rough=.05,trans=.45,ior=1.08,emit=.12)); p.append(reg(o,'drink'))
    ice=M('ice',col='#eaf5ff',rough=.08,trans=.7,ior=1.12,emit=.55,bump=(260,.4,.002))
    for i,(x,y) in enumerate(((.013,.011),(.014,-.009),(-.006,-.016),(-.010,.012))):
        o=box('ice',.0175,.0175,.0165,ice,.0032); o.matrix_world=Matrix.Translation((x*r/.034,y*r/.034,zt-.0125+rr.uniform(.002,.007)+(0 if i<3 else -.012)))@Matrix.Rotation(rr.uniform(0,1.5),4,'Z')@Matrix.Rotation(rr.uniform(-.4,.4),4,'X')@Matrix.Rotation(rr.uniform(-.4,.4),4,'Y'); p.append(reg(o,'ice'))
    if lemon:  # a slice afloat between the ice
        R=r*.50; q=[]; pul=M('pulp',col='#ffd23c',rough=.3,sss=.3,emit=.06); pith=M('pith',col='#fff3bf',rough=.6,emit=.06); rind=M('rind',col='#f3b40f',rough=.4,bump=(900,.4,.0005))
        q.append(reg(lathe('rind',[(R*.93,-.0017),(R,-.0013),(R,.0013),(R*.93,.0017)],rind,56),'lemon')); q.append(reg(lathe('pith',[(.0001,.0015),(R*.95,.0015),(R*.95,-.0015),(.0001,-.0015)],pith,56),'lemon'))
        for i in range(9):
            a0,a1=(i+.07)*2*math.pi/9,(i+.93)*2*math.pi/9; am=(a0+a1)/2; V=[(R*.10*math.cos(am),R*.10*math.sin(am))]+[(R*.84*math.cos(a0+(a1-a0)*j/6),R*.84*math.sin(a0+(a1-a0)*j/6)) for j in range(7)]
            q.append(reg(slab('pulp',V,-.0020,.0020,pul,.0006),'lemon'))
        le=group('lemon',(0,0,0)); under(le,q); le.matrix_world=Matrix.Translation((-r*.34,r*.12,zt+.0040))@Matrix.Rotation(.5,4,'Z')@Matrix.Rotation(.20,4,'X')@Matrix.Rotation(-.16,4,'Y'); p.append(le)
    lip=M('lip',col='#f4fbff',rough=.1,emit=.35); p.append(reg(tube('lip',[((r-.0010)*math.cos(t),(r-.0010)*math.sin(t),h) for t in np.linspace(0,2*math.pi,73)],.00085,lip,8),'edge'))
    return under(e,p)
def cupholder(R=.041):
    br=M('brass'); o=lathe('cup',[(R*.97,-.001),(R*.98,.0005),(R*1.02,.0022),(R*1.10,.0026),(R*1.16,.0012),(R*1.17,-.001)],br); reg(o,'brass'); q=lathe('cupin',[(R*.97,.0004),(.0001,.0004)],M('cupin',col='#8a5a26',rough=.5)); reg(q,'wood'); return [o,q]
def rail(E,wid=.075,hi=.030,th=(180,360),n=420,stitch=True,col='#8f4a28',drop=.055):
    """the padded rail along the ellipse E=(cx,cy,a,b): leather over foam, two rows of stitching, a cord where it meets the cloth"""
    cx,cy,a,b=E; T=np.radians(np.linspace(*th,n)); base=np.c_[cx+a*np.cos(T),cy+b*np.sin(T)]; t=np.gradient(base,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; nn=np.c_[t[:,1],-t[:,0]]
    sc=np.r_[0,np.cumsum(np.linalg.norm(np.diff(base,axis=0),axis=1))]
    prof=[(0,0),(-.0008,.006),(.0020,.0155),(.009,.0238),(.019,.0282),(wid*.5,.030),(wid*.75,.0275),(wid*.92,.019),(wid,.006),(wid+.001,-.010),(wid-.002,-.028),(wid-.006,-drop)]
    from scipy.interpolate import PchipInterpolator as PI
    s0=np.linspace(0,1,len(prof)); pf=PI(s0,np.array(prof))(np.linspace(0,1,60)); pf[:,1]*=hi/.030
    rng=np.random.default_rng(1); V=[];F=[]
    for i in range(n):
        puck=(.0004+.0003*math.sin(sc[i]/.31*6.28+2))*math.sin(sc[i]/.021*2*math.pi+1.6*math.sin(sc[i]/.173*6.28))+.0007*math.sin(sc[i]/.077*2*math.pi+1.9*math.sin(sc[i]/.41*6.28))
        for j,(o,z) in enumerate(pf):
            g=math.exp(-((o-.0165)/.0016)**2)*(z>.02)+math.exp(-((o-.0600*wid/.075)/.0016)**2)*(z>.02); V.append((base[i,0]+nn[i,0]*o,base[i,1]+nn[i,1]*o,z-.0016*g+puck*math.sin(math.pi*min(1,o/wid))))
    m=len(pf); F=[(i*m+j,i*m+j+1,(i+1)*m+j+1,(i+1)*m+j) for i in range(n-1) for j in range(m-1)]
    out=[reg(mesh('rail',V,F,M('leather',col=col,rough=.50,coat=.05,bump=(420,.35,.0009))),'leather')]
    zz=PI(pf[:36,0].cumsum()*0+np.arange(36),pf[:36,1]) 
    def zat(o): k=np.argmin(abs(pf[:45,0]-o)); return pf[k,1]
    out.append(reg(tube('cord',np.c_[base+nn*.0002,np.full(n,.0016)],.0021,M('cord',col='#e3b04a',rough=.5,sheen=.4),8),'cord'))
    if stitch:
        th_=M('thread',col='#f3dfb0',rough=.6); V=[];F=[]
        for o in (.0140,.0190,.0580*wid/.075,.0625*wid/.075):
            L=sc[-1]; k=int(L/.0058); 
            for q in range(k):
                s1=(q+.16)*.0058; s2=(q+.86)*.0058; pp=[]
                for s_ in (s1,(s1+s2)/2,s2):
                    i=min(n-2,np.searchsorted(sc,s_)); f=(s_-sc[i-1])/(sc[i]-sc[i-1]) if i else 0; B=base[i-1]*(1-f)+base[i]*f if i else base[0]; pp.append((*(B+nn[i]*o),zat(o)-.0002))
                pp=np.array(pp); pp[1,2]+=.0007; d=pp[2]-pp[0]; d/=np.linalg.norm(d); sd=np.cross(d,(0,0,1)); c0=len(V)
                for q_,r_ in zip(pp,(.0004,.0007,.0004)):
                    for a_ in range(6): V.append(q_+r_*(math.cos(a_*math.pi/3)*sd+math.sin(a_*math.pi/3)*np.array([0,0,1])))
                F+=[(c0+6*u+a_,c0+6*u+(a_+1)%6,c0+6*(u+1)+(a_+1)%6,c0+6*(u+1)+a_) for u in range(2) for a_ in range(6)]
        out.append(reg(mesh('stitches',V,F,th_),'thread'))
    return out
def tablecloth(E,texbox,view,straight,n=300):
    """the cloth: everything inside the ellipse on your side of the straight edge"""
    cx,cy,a,b=E; T=np.linspace(math.pi,2*math.pi,n); pts=[(cx+a*math.cos(t),cy+b*math.sin(t)) for t in T]+[(cx+a,straight),(cx-a,straight)]
    x0,y0,x1,y1=texbox; uv=[((x-x0)/(x1-x0),(y-y0)/(y1-y0)) for x,y in pts]; o=mesh('cloth',[(x,y,0) for x,y in pts],[tuple(range(len(pts)))],[M('baize',tex='cloth_'+view,rough=.95,sheen=.35,bump=(1500,.12,.0004))],smooth=False,uv=uv); return reg(o,'baize')
def torso(at,yaw=0,w=.36,d=.22,h=.42):
    """the dealer from the belt to the chest: waistcoat with its points, buttons, a watch chain; no face"""
    e=group('dealer',(0,0,0)); p=[]; V=[];F=[]; n=120; m=70; mi=[]; UVt=[]; brocade()
    vest=M('vest',tex='brocade',rough=.6,sheen=.5,bump=(900,.25,.0006)); vest.node_tree.nodes['Image Texture'].extension='REPEAT'; back_=M('vest2',col='#5b1526',rough=.5); trous=M('trousers',col='#2b2a3a',rough=.85); shirt=M('shirt',col='#f4eee0',rough=.8)
    for j in range(m+1):
        z=-.10+(h+.10)*j/m
        k=1+.10*math.sin(max(0,z)/h*2.2)-.02*math.exp(-((z-.02)/.03)**2)
        for i in range(n):
            a=2*math.pi*i/n; c,s=math.cos(a),math.sin(a); x=w/2*k*math.copysign(abs(c)**.86,c); y=d/2*k*math.copysign(abs(s)**.86,s); f=1+.010*math.sin(z*70+2*math.sin(a*3))*math.exp(-((z-.08)/.10)**2)+.006*math.sin(z*38+a*4); V.append((x*f,y*f,z)); UVt.append((i/n*26 if i<n else 26,(z+.1)/.042*1.0))
    def front(x): return .012+.030*max(0,1-abs(abs(x)-.035)/.05)*-1
    for j in range(m):
        z=-.10+(h+.10)*(j+.5)/m
        for i in range(n):
            F.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i)); a=2*math.pi*(i+.5)/n; x=w/2*math.cos(a); fr=math.sin(a)<0
            hem=.010-.034*math.exp(-((abs(x)-.040)/.026)**2) if fr else .0
            mi.append(2 if z<hem else 0)
    o=mesh('torso',V,F,[vest,shirt,trous],mi=mi,uv=UVt); p.append(reg(o,'sleeve','torso'))
    def surf_(x,z):
        k=1+.10*math.sin(max(0,z)/h*2.2)-.02*math.exp(-((z-.02)/.03)**2); c=x/(w/2*k); c=math.copysign(abs(c)**(1/.86),c); s=-math.sqrt(max(0,1-c*c)); return np.array([x,d/2*k*-(abs(s)**.86)-.0012,z])
    seam=M('seam',col='#5a1224',rough=.7)
    p.append(reg(tube('seam',[surf_(.012,z) for z in np.linspace(-.012,h,60)],.0016,seam,8),'cord'))
    for z in np.arange(.022,h,.052): q=lathe('button',[(.0001,.0022),(.004,.0026),(.0058,.0016),(.0062,0)],M('brass'),24); s=surf_(0.0,z); q.matrix_world=Matrix.Translation(s)@Matrix.Rotation(math.radians(90),4,'X'); p.append(reg(q,'brass'))
    for sg in (-1,1):  # welt pockets
        p.append(reg(tube('pocket',[surf_(sg*x,.070+.010*(x-.05)/.06) for x in np.linspace(.052,.112,14)],.0032,seam,8),'cord'))
    # watch chain from button to pocket
    A,B=surf_(0,.074),surf_(-.075,.074); ch=[A*(1-t)+B*t+np.array([0,-.003,-.028*4*t*(1-t)]) for t in np.linspace(0,1,46)]; br=M('brass')
    for i,c in enumerate(ch): 
        s=surf_(c[0],c[2]); q=lathe('link',[(.0016,-.0006),(.0024,0),(.0016,.0006)],br,10); q.matrix_world=Matrix.Translation(s+np.array([0,-.0012,0]))@Matrix.Rotation(1.57 if i%2 else .5,4,'X'); p.append(reg(q,'brass'))
    under(e,p); e.location=at; e.rotation_euler=(0,0,math.radians(yaw)); return e

def carpet():
    """the carpet of the room: big medallions and tendrils, plum and gold"""
    import art, skia
    n=1400; s=art.surf(n,n,0xff5a2344); c=s.getCanvas(); g=0xffd29a45; b=0xff2c6a94; r=0xffb23a48
    for x in (0,n/2,n):
        for y in (0,n/2,n):
            if ((x+y)/(n/2))%2: continue
            for R,col,w in ((230,r,0),(214,g,10),(190,b,0),(120,g,0),(104,0xff5a2344,0)): c.drawCircle(x,y,R,art.P(col,w))
            for k in range(16):
                a=k/16*6.283; c.save(); c.translate(x+155*math.cos(a),y+155*math.sin(a)); c.rotate(math.degrees(a)+90); c.scale(17,30); c.drawPath(art.spade(),art.P(g)); c.restore()
            c.save(); c.translate(x,y); c.scale(62,72); c.drawPath(art.diamond(),art.P(r)); c.restore()
    for x in (0,n/2,n):
        for y in (0,n/2,n):
            if not ((x+y)/(n/2))%2: continue
            for k in range(4): art.leafscroll(c,x+120*math.cos(k*1.571+.785),y+120*math.sin(k*1.571+.785),118,k*1.571,1,7,art.P(g,14),art.P(b if k%2 else r))
    art.save(s,'carpet')
def room(z=-.62):
    carpet(); m=M('carpet',tex='carpet',rough=1,sheen=.2); m.node_tree.nodes['Image Texture'].extension='REPEAT'; o=mesh('floor',[(-7,-2,z),(7,-2,z),(7,14,z),(-7,14,z)],[(0,1,2,3)],[m],smooth=False,uv=[(-7,-2),(7,-2),(7,14),(-7,14)]); reg(o,'carpet')
def stool(x,y,z=-.62,rz=0,h=.40,r=.125):
    """a round stool with a buttoned back"""
    e=group('stool',(x,y,z),rz); p=[]; le=M('stoolleather',col='#27406f',rough=.45,coat=.2); wd=M('stoolwood',col='#6b3a1e',rough=.4,coat=.3); br=M('brass')
    p.append(reg(lathe('seat',[(.0001,h+.045),(r*.6,h+.044),(r*.92,h+.034),(r,h+.015),(r*.97,h),(.0001,h)],le,64),'stool'))
    p.append(reg(lathe('ring',[(r*1.0,h+.002),(r*1.03,h-.004),(r*1.0,h-.012),(r*.9,h-.012)],br,64),'brass'))
    for k in range(4):
        a=k*1.571+.785; A=np.array([r*.75*math.cos(a),r*.75*math.sin(a),h-.01]); B=np.array([r*1.05*math.cos(a),r*1.05*math.sin(a),0]); p.append(reg(tube('leg',[A,(A+B)/2,B],.013,wd,12),'wood'))
    q=[(r*.86*math.cos(a),r*.86*math.sin(a),h*.45) for a in np.linspace(0,6.283,49)]; p.append(reg(tube('foot',q,.006,br,8),'brass'))
    V=[];F=[]; n=40; m=16
    for i in range(n):
        a=math.radians(-20+220*i/(n-1)); 
        for j in range(m): t=j/(m-1); tuft=.004*math.cos(i*math.pi/4)*math.cos(j*math.pi/3); R=r*(1.02+.10*t)+.010*math.sin(math.pi*t)-tuft; V.append((R*math.cos(a),R*math.sin(a),h+.05+(.20*(math.sin(math.pi*i/(n-1))**.45))*t))
    F=[(i*m+j,(i+1)*m+j,(i+1)*m+j+1,i*m+j+1) for i in range(n-1) for j in range(m-1)]; o=mesh('stoolback',V,F,[le]); s=o.modifiers.new('s','SOLIDIFY'); s.thickness=.018; p.append(reg(o,'stool'))
    top=[V[i*m+m-1] for i in range(n)]; p.append(reg(tube('piping',top,.0045,M('cord',col='#e3b04a',rough=.5,sheen=.4),8),'cord'))
    return under(e,p)

def brocade():
    """the stuff of the waistcoat: small lozenges with a flower, tone on tone"""
    import art, skia
    n=400; s=art.surf(n,n,0xffa02746); c=s.getCanvas(); a=0xffc04060; b=0xff7c1a34
    for x,y in ((0,0),(n,0),(0,n),(n,n),(n/2,n/2)):
        q=skia.Path(); q.moveTo(x,y-n/2); q.lineTo(x+n/2,y); q.lineTo(x,y+n/2); q.lineTo(x-n/2,y); q.close(); c.drawPath(q,art.P(b,16)); 
        for k in range(8): c.save(); c.translate(x,y); c.rotate(k*45); c.translate(0,-54); c.scale(17,40); c.drawPath(art.diamond(),art.P(a)); c.restore()
        c.drawCircle(x,y,15,art.P(0xffe6a544))
    art.save(s,'brocade')
