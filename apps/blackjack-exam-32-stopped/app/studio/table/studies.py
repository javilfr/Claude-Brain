import sys, math, numpy as np, skia
sys.path.insert(0,'TRIALS/looks/exam-32-cards-studio-1-1798143635/user/Claude-Brain/kits/look/hands')
from world import font
W,H,PX=390,844,2
C=lambda h,a=1.: (lambda n: skia.Color((n>>16)&255,(n>>8)&255,n&255,int(255*a)))(int(h[1:],16))
F={}
def T(name,w=400,size=20,it=False):
    k=(name,w,it)
    if k not in F: F[k]=skia.Typeface.MakeFromFile(str(font(name,w,it)))
    return skia.Font(F[k],size)
def P(col,a=1.,w=0,blur=0,dash=None):
    p=skia.Paint(AntiAlias=True,Color=C(col,a))
    if w: p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(w); p.setStrokeJoin(skia.Paint.kRound_Join)
    if blur: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,blur))
    if dash: p.setPathEffect(skia.DashPathEffect.Make(dash,0))
    return p
def poly(pts,close=True):
    q=skia.Path(); q.addPoly([skia.Point(float(a),float(b)) for a,b in pts],close); return q
def text(c,s,f,x,y,p,al='l',track=0):
    w=f.measureText(s)+track*(len(s)-1); x-= {'l':0,'m':w/2,'r':w}[al]
    if not track: c.drawString(s,x,y,f,p); return
    for ch in s: c.drawString(ch,x,y,f,p); x+=f.measureText(ch)+track
def arctext(c,s,f,cx,cy,r,mid,p,track=0,sg=-1):
    # sg=-1: read by somebody outside the arc below its centre, angles in degrees, 90 = towards the players
    w=sum(f.measureText(ch)+track for ch in s)-track; a=math.radians(mid)+w/2/r
    for ch in s:
        cw=f.measureText(ch); a-=cw/2/r
        c.save(); c.translate(cx+r*math.cos(a),cy+r*math.sin(a)); c.rotate(math.degrees(a)-90); c.drawString(ch,-cw/2,0,f,p); c.restore()
        a-=(cw/2+track)/r
class Cam:
    def __init__(s,E,Tg,f,cx=195,cy=422):
        E=np.array(E,float);Tg=np.array(Tg,float); d=Tg-E; d/=np.linalg.norm(d); h=d[:2]/np.linalg.norm(d[:2])
        r=np.array([-h[1],h[0],0]); u=np.array([0,0,1])-d*d[2]; u/=np.linalg.norm(u)
        s.M=np.array([[f,0,cx],[0,-f,cy],[0,0,1]])@np.stack([r,u,d]); s.E=E
    def __call__(s,x,y,z=0):
        q=s.M@(np.array([x,y,z])-s.E); return q[0]/q[2],q[1]/q[2]
    def plane(s,z=0):
        t=np.array([-s.E[0],-s.E[1],z-s.E[2]]); m=np.stack([s.M[:,0],s.M[:,1],s.M@t],1); m=m/m[2,2]; return skia.Matrix(m.flatten().tolist())
SUIT={}
def suit(k):
    if k not in SUIT:
        q=skia.Path()
        if k=='d': q=poly([(0,-.6),(.45,0),(0,.6),(-.45,0)])
        elif k in 'hs':
            q.moveTo(0,.55); q.cubicTo(-.15,.25,-.55,.05,-.55,-.22); q.cubicTo(-.55,-.6,-.08,-.6,0,-.25); q.cubicTo(.08,-.6,.55,-.6,.55,-.22); q.cubicTo(.55,.05,.15,.25,0,.55)
            if k=='s':
                m=skia.Matrix(); m.setScale(1,-1); q.transform(m); q.addPath(poly([(0,.1),(.18,.6),(-.18,.6)]))
        else:
            for a,b in ((0,-.3),(-.29,.1),(.29,.1)): q.addCircle(a,b,.27)
            q.addPath(poly([(0,-.1),(.18,.6),(-.18,.6)]))
        SUIT[k]=q
    return SUIT[k]
def pip(c,k,x,y,s,flip=False,col=None):
    c.save(); c.translate(x,y); c.scale(s,-s if flip else s); c.drawPath(suit(k),P(col or ('#c4161f' if k in 'hd' else '#17161c'))); c.restore()
COURT=None
def card(c,rk,k,w=63.5,h=88.9,back=None,paper='#fbf6ea',sh=(2.2,2.8)):
    global COURT
    r=skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-w/2,-h/2,w,h),3.4,3.4)
    c.save(); c.translate(*sh); c.drawRRect(r,P('#1a0618',.55,blur=1.6)); c.restore()
    c.drawRRect(r,P(paper))
    if back:
        c.save(); c.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-w/2+4,-h/2+4,w-8,h-8),1.5,1.5),doAntiAlias=True); c.drawColor(C(back))
        for i in range(-40,41):
            c.drawLine(i*4-60,-60,i*4+60,60,P(paper,.8,.7)); c.drawLine(i*4+60,-60,i*4-60,60,P(paper,.8,.7))
        c.restore(); return
    col='#c4161f' if k in 'hd' else '#17161c'
    f=T('Roboto Slab',500,17); 
    if rk=='10': f.setScaleX(.78)
    for t in (0,180):
        c.save(); c.rotate(t); text(c,rk,f,-w/2+8.2,-h/2+16,P(col),'m'); pip(c,k,-w/2+8.2,-h/2+22.5,8.6); c.restore()
    if rk in 'KQJ':
        d=skia.SVGDOM.MakeFromStream(skia.FILEStream('/tmp/cards/one/ref/cards/%s_%s.svg'%({'K':'king','Q':'queen','J':'jack'}[rk],{'h':'hearts','s':'spades','c':'clubs','d':'diamonds'}[k])))
        z=d.containerSize(); c.save(); c.clipRect(skia.Rect.MakeXYWH(-w/2+13.5 if 0 else -w/2+1,-h/2+1,w-2,h-2)); c.translate(-w/2,-h/2); c.scale(w/z.width(),h/z.height()); d.render(c); c.restore()
        return
    n=int(rk); X=11.5; R={6:[(-X,-26),(X,-26),(-X,0),(X,0),(-X,26),(X,26)],10:[(a,b) for a in (-X,X) for b in (-29,-9.7,9.7,29)]+[(0,-19.5),(0,19.5)],8:[(a,b) for a in (-X,X) for b in (-27,0,27)]+[(0,-13.5),(0,13.5)],4:[(a,b) for a in(-X,X) for b in (-26,26)]}[n]
    for a,b in R: pip(c,k,a,b,13.5,b>1)
CH={5:('#c0262c','#f4e7d0','#25408f'),25:('#1f7a4d','#f1e3c4','#e88a2a'),100:('#20202a','#f1e3c4','#d9a52c'),1:('#e9e2d4','#2d5fa8','#c0262c')}
def chipface(c,v,r=19.5,t=0):
    a,b,d=CH[v]; c.drawCircle(0,0,r,P(a))
    for i in range(8):
        for q,co in ((-7,b),(0,d),(7,b)):
            q=i*45+q+t; p=skia.Path(); p.arcTo(skia.Rect.MakeLTRB(-r,-r,r,r),q-3.6,7.2,True); p.arcTo(skia.Rect.MakeLTRB(-r*.74,-r*.74,r*.74,r*.74),q+3.6,-7.2,False); p.close(); c.drawPath(p,P(co))
    c.drawCircle(0,0,r*.64,P('#f5ecd8')); c.drawCircle(0,0,r*.58,P(a,1,.5))
    f=T('Young Serif',400,r*(.62 if v<100 else .5)); c.save(); c.rotate(t); text(c,'$%d'%v,f,0,r*.22,P('#201c28'),'m'); c.restore()
def stack(c,cam,x,y,vs,rot=0):
    n=len(vs)*3.3
    c.save(); c.concat(cam.plane(0)); q=skia.Path(); q.addCircle(x,y,20)
    for k in range(6): c.drawCircle(x+n*.14*k,y+n*.12*k,19.5,P('#1a0618',.16,blur=1.5))
    c.restore()
    for i,v in enumerate(vs):
        rr=np.random.default_rng(i+abs(int(x))); dx,dy=rr.normal(0,.7,2)
        for z in np.linspace(i*3.3,(i+1)*3.3-.3,5):
            c.save(); c.concat(cam.plane(z)); c.translate(x+dx,y+dy); c.rotate(float(rr.integers(0,40)) if z<0 else i*17.)
            c.drawCircle(0,0,19.5,P(CH[v][0]))
            for k in range(8):
                p=skia.Path(); p.addArc(skia.Rect.MakeLTRB(-19.4,-19.4,19.4,19.4),k*45-9,18); c.drawPath(p,P(CH[v][1],1,.8))
            c.restore()
        c.save(); c.concat(cam.plane((i+1)*3.3)); c.translate(x+dx,y+dy); c.rotate(i*17.); 
        if i==len(vs)-1: chipface(c,v,t=-i*17.+rot)
        else: c.drawCircle(0,0,19.5,P('#140a14',.5))
        c.restore()
def box3(c,cam,pts,z0,z1,cols,top=None):
    c_=np.mean(pts,0); E=cam.E[:2]; n=len(pts); fs=[]
    for i in range(n):
        a,b=np.array(pts[i]),np.array(pts[(i+1)%n]); m=(a+b)/2; fs.append((-np.linalg.norm(m-E),i))
    for _,i in sorted(fs):
        a,b=pts[i],pts[(i+1)%n]; c.drawPath(poly([cam(*a,z0),cam(*b,z0),cam(*b,z1),cam(*a,z1)]),P(*cols[i%len(cols)]) if isinstance(cols[i%len(cols)],tuple) else P(cols[i%len(cols)]))
    if top: c.drawPath(poly([cam(*p,z1) for p in pts]),P(*top) if isinstance(top,tuple) else P(top))
PRINT='#f3e2bd'
def layout(c,ink=PRINT,cx=0,cy=-120,second='#e6b64c',r0=600,k=1.,mids=(90,),bm=90,ends=(12,168)):
    arctext(c,'BLACKJACK PAYS 3 TO 2',T('Young Serif',400,40*k),cx,cy,r0,bm,P(second,.98),4*k)
    arctext(c,'Dealer must stand on all 17s',T('Young Serif',400,24*k),cx,cy,r0+33*k,bm,P(ink,.9),3*k)
    for r in (46,84): r=r0+r*k; c.drawArc(skia.Rect.MakeLTRB(cx-r,cy-r,cx+r,cy+r),ends[0],ends[1]-ends[0],False,P(ink,.92,2.6*k))
    for m in mids: arctext(c,'INSURANCE PAYS 2 TO 1',T('Young Serif',400,25*k),cx,cy,r0+74*k,m,P(ink,.95),4*k)
def sleeve_hand(c,pts,k,skin='#c98d68',cuff='#fbf3e6',cloth='#241c2a'):
    """a right hand laid flat, seen from its wrist: x along the fingers; units about a millimetre"""
    c.save(); c.translate(*pts[0]); c.rotate(pts[1]); c.scale(k,k)
    q=skia.Path(); q.addPoly([skia.Point(*p) for p in ((-260,-52),(-78,-37),(-78,37),(-260,52))],True); c.drawPath(q,P(cloth)); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-84,-37,-58,37),5,5),P(cuff))
    q=skia.Path(); q.moveTo(-62,-27); q.cubicTo(-40,-30,-10,-42,14,-40); q.lineTo(20,36); q.cubicTo(-5,40,-40,30,-62,27); q.close(); c.drawPath(q,P(skin))
    for y,l,a in ((-32,58,-5),(-12,72,-1),(9,69,2),(28,52,7)):
        c.save(); c.translate(10,y); c.rotate(a); q=skia.Path(); q.moveTo(-8,-10.5); q.quadTo(l*.6,-10,l-5,-7.5); q.quadTo(l+4,0,l-5,7.5); q.quadTo(l*.6,10,-8,10.5); q.close(); c.drawPath(q,P(skin)); c.drawPath(q,P('#7d4636',.55,1)); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(l-14,-5,l-2,5),4,4),P('#efc4a4')); c.restore()
    q=skia.Path(); q.moveTo(-40,28); q.cubicTo(-20,56,8,64,34,58); q.cubicTo(42,54,38,46,30,46); q.cubicTo(14,46,4,40,-4,26); q.close(); c.drawPath(q,P(skin)); c.drawPath(q,P('#7d4636',.5,1)); c.restore()
def chart(c,w=54,h=86):
    c.drawRect(skia.Rect.MakeXYWH(-w/2+2,-h/2+3,w,h),P('#1a0618',.5,blur=2)); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-w/2,-h/2,w,h),2,2),P('#fbf3df'))
    r=np.random.default_rng(4); y=-h/2+9
    for n,t in ((9,.55),(8,.35),(9,.7)):
        for i in range(n):
            for j in range(10):
                co=['#e05a45','#f2d06a','#6aa7a0','#e8e0cc'][0 if (i>n*t)==(j<5) else (1 if (i+j)%5 else 2)]; c.drawRect(skia.Rect.MakeXYWH(-w/2+7+j*4.3,y+i*2.6,3.9,2.2),P(co))
        y+=n*2.6+2.6
def glass(c,x,y,r):
    c.drawCircle(x,y,r*1.32,P('#5a4020')); c.drawCircle(x,y,r*1.25,P('#d6ac5c')); c.drawCircle(x,y,r*1.08,P('#3a2412')); c.drawCircle(x,y,r,P('#f0e4d0')); c.drawCircle(x,y,r*.88,P('#b9651c'))
    for a,b,t in ((-.3,-.2,20),(.25,.2,50)): c.save(); c.translate(x+a*r,y+b*r); c.rotate(t); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-r*.3,-r*.3,r*.6,r*.6),4,4),P('#f8d9a2',.7)); c.restore()
def table(inset,n=80,a=1050,b=1010):
    o=[(-a+inset,0+inset)]+[((a-inset)*math.cos(t),90+(b-inset)*math.sin(t)) for t in np.linspace(math.pi,0,n)]+[(a-inset,inset)]; return o
def fields(c,ink=PRINT,sleep=('SPLIT',)):
    """my place, millimetres, the bet at 0,0, y towards me"""
    g=lambda col,a,w:P(col,a,w)
    c.drawCircle(0,0,29,g(ink,.95,2.6)); c.drawCircle(0,0,33.5,g(ink,.9,.9))
    for sx,wd in ((-1,'HIT'),(1,'STAND')):
        p=skia.Path(); p.moveTo(sx*12,-43); p.lineTo(sx*104,-31); p.quadTo(sx*117,-28,sx*117,-15); p.lineTo(sx*117,28); p.lineTo(sx*31,28)
        p.arcTo(skia.Rect.MakeLTRB(-40,-40,40,40),45 if sx>0 else 135,-135*sx if sx>0 else 135,False); p.close()
        c.drawPath(p,P(ink,.13)); c.drawPath(p,g(ink,.95,2.4))
        text(c,wd,T('Young Serif',400,31 if wd=='HIT' else 17.6),sx*(79 if sx<0 else 79.5),8 if sx<0 else 5,P(ink),'m',.6)
    text(c,'DOUBLE',T('Young Serif',400,14),-80,79,P(ink),'m',.6); text(c,'SPLIT',T('Young Serif',400,14),80,79,P(ink,.45),'m',.6)
    for x in (68,92): c.drawCircle(x,50,12,g(ink,.45,1.3))
    c.drawLine(-37,46,37,46,g(ink,1,3.2)); c.drawLine(-37,51,37,51,g(ink,1,1)); text(c,'SURRENDER',T('Young Serif',400,11.6),0,66,P(ink),'m',.3)
def start(bg):
    s=skia.Surface(W*PX,H*PX); c=s.getCanvas(); c.scale(PX,PX); c.drawColor(C(bg)); return s,c
def light(c,x,y,r,dark,a):
    c.drawRect(skia.Rect.MakeWH(W,H),skia.Paint(Shader=skia.GradientShader.MakeRadial(skia.Point(x,y),r,[C('#ffd9a0',.20),C('#ffd9a0',0),C(dark,a)],[0,.45,1])))
def shoe(c,cam,at,ang,cuts,body='#e9dff0',back='#b3262d',L=330):
    """a clear shoe from the model of photograph 7: its mouth towards +x of its own frame"""
    A=math.radians(ang); g=lambda u,v:(at[0]+u*math.cos(A)-v*math.sin(A),at[1]+u*math.sin(A)+v*math.cos(A))
    c.save(); c.concat(cam.plane(0)); c.drawPath(poly([g(-L+14,-46),g(12,-46),g(12,64),g(-L+14,64)]),P('#1a0618',.5,blur=9)); c.restore()
    R=lambda a,b,w=43:[g(a,-w),g(b,-w),g(b,w),g(a,w)]
    box3(c,cam,R(-L,0,50),0,5,['#241722'],'#2c1d29')
    box3(c,cam,R(-L+10,-225,42),5,84,['#17121a'],'#221a26')
    u0,u1=-225,-35
    lean=22
    def sl(u,z): return u+lean*(1-z/92)
    q=lambda u,v,z:cam(*g(sl(u,z),v),z)
    side=1 if np.dot(np.array(cam.E[:2])-np.array(at),[-math.sin(A),math.cos(A)])>0 else -1
    v=43*side
    c.drawPath(poly([q(u0,v,5),q(u1,v,5),q(u1,v,92),q(u0,v,92)]),P('#efe4d3'))
    for i in range(1,19):
        u=u0+(u1-u0)*i/19; c.drawPath(poly([q(u,v,5),q(u,v,92)],False),P('#a08a86',.55,.5))
    c.drawPath(poly([q(u0,-43,92),q(u1,-43,92),q(u1,43,92),q(u0,43,92)]),P('#fffaf0'))
    for i in range(1,19):
        u=u0+(u1-u0)*i/19; c.drawPath(poly([q(u,-43,92),q(u,43,92)],False),P('#cbb9ae',.7,.4))
    for t,co in cuts:
        u=u0+(u1-u0)*t; c.drawPath(poly([q(u,v,5),q(u,v,92)],False),P(co,1,2.2)); c.drawPath(poly([q(u,-43,92),q(u,43,92),q(u,43,112),q(u,-43,112)]),P(co)); c.drawPath(poly([q(u,-43,112),q(u,43,112)],False),P('#ffffff',.7,.8))
    f=lambda k,v:q(u1+k*62,v,92*(1-k)+6*k)
    c.drawPath(poly([f(0,-43),f(0,43),f(1,43),f(1,-43)]),P('#fbf6ea')); c.drawPath(poly([f(.07,-38),f(.07,38),f(.95,38),f(.95,-38)]),P(back))
    for a,b in (((-L,50),(0,50)),((-L,-50),(0,-50))): 
        p=[cam(*g(*a),104),cam(*g(-35,a[1]),104),cam(*g(12,a[1]),20),cam(*g(12,a[1]),0),cam(*g(*a),0)]
        c.drawPath(poly(p),P(body,.13)); c.drawPath(poly(p),P(body,.75,1.3))
    c.drawPath(poly([cam(*g(-L,-50),104),cam(*g(-L,50),104)],False),P(body,.8,1.3)); c.drawPath(poly([cam(*g(-35,-50),104),cam(*g(-35,50),104)],False),P(body,.9,2))
def rack(c,cam,at,ang,n,back='#b3262d'):
    A=math.radians(ang); g=lambda u,v:(at[0]+u*math.cos(A)-v*math.sin(A),at[1]+u*math.sin(A)+v*math.cos(A)); R=lambda a,b:[g(-a,-b),g(a,-b),g(a,b),g(-a,b)]
    c.save(); c.concat(cam.plane(0)); c.drawPath(poly([g(-30,-45),g(75,-40),g(75,70),g(-30,60)]),P('#1a0618',.45,blur=9)); c.restore()
    box3(c,cam,R(40,54),0,6,['#241722'],'#2c1d29'); box3(c,cam,R(32,45),6,6+n,['#efe4d3','#d9c9ba'],'#fbf6ea')
    c.save(); c.concat(cam.plane(6+n)); c.translate(*at); c.rotate(ang); card(c,'','s',back=back,sh=(0,0)); c.restore()
    box3(c,cam,R(38,52),6,88,[('#efe4f4',.12)],None)
    for p in R(38,52): c.drawPath(poly([cam(*p,6),cam(*p,88)],False),P('#f3e8f4',.7,1.6))
def save(s): return np.array(s.makeImageSnapshot())[...,[2,1,0]] if s.imageInfo().colorType()==skia.kBGRA_8888_ColorType else np.array(s.makeImageSnapshot())[...,:3]
Y,RD='#ffc21f','#e0322d'
def tray(c,cam,x0,x1,y0,y1,rot=False):
    box3(c,cam,[(x0,y0),(x1,y0),(x1,y1),(x0,y1)],0,14,['#8f8791','#c9bfb8'],'#4a4250')
    n=10; dx=(x1-x0)/n; cs=[1,1,5,5,5,25,25,100,100,25]
    for i in range(n):
        a=x0+dx*(i+.5); c.save(); c.concat(cam.plane(20))
        c.drawRect(skia.Rect.MakeLTRB(a-dx*.44,y0+8,a+dx*.44,y1-8-(i*37%50)),P(CH[cs[i]][0]))
        for k in range(int((y1-y0-20-(i*37%50))/3.4)):
            yy=y0+10+k*3.4; c.drawLine(a-dx*.44,yy,a+dx*.44,yy,P('#140a14',.35,.5)); 
            if (k*7+i)%3: c.drawRect(skia.Rect.MakeXYWH(a-dx*.12,yy,dx*.22,2.8),P(CH[cs[i]][1]))
        c.restore()
def rail(c,y,sag,col,hi,st):
    p=lambda o:(lambda q:(q.moveTo(-9,y+o),q.quadTo(195,y+o+2*sag,399,y+o),q)[-1])(skia.Path())
    c.drawPath(p(-3),P('#14040e',.6,16,blur=8)); q=p(0); q.lineTo(399,1000); q.lineTo(-9,1000); q.close(); c.drawPath(q,P(col)); c.drawPath(p(40),P(hi,.55,26,blur=13)); c.drawPath(p(11),P('#14040e',.45,2.5)); c.drawPath(p(15),P(st,.95,1.7,dash=[6.5,4]))
def there():
    s,c=start('#24141f'); B=np.array([-585.,560.]); v=np.array([.80,-.60]); r=np.array([.60,.80]); L=lambda a,b:tuple(B+r*a+v*b); deg=math.degrees(math.atan2(r[1],r[0]))
    h,bk,p0=450,-240,math.radians(48); cam=Cam((*L(0,bk),h),(*L(0,bk+h/math.tan(p0)),0),800,cy=336)
    c.save(); c.concat(cam.plane(0)); c.drawPath(poly(table(0)),P('#981a34')); layout(c,r0=606,k=.92,mids=(38,90,136),bm=122)
    for a in (118,96,74,52,30): c.drawCircle(700*math.cos(math.radians(a)),-120+897*math.sin(math.radians(a)),30,P(PRINT,.9,3))
    c.save(); c.translate(*B); c.rotate(deg); c.scale(.93,.93); fields(c); c.restore(); c.restore()
    tray(c,cam,-300,330,-160,10)
    shoe(c,cam,L(98,400),187,[(.12,Y),(.34,Y),(.52,Y),(.66,Y),(.88,Y)],L=300); rack(c,cam,L(-172,262),deg-8,40)
    q=cam(*L(150,500),40)
    for (a,b,t,rk,k,bk) in ((-48,318,-3,'','s','#b3262d'),(22,316,2,'10','c',None),(-26,100,-4,'J','d',None),(14,116,3,'6','s',None)):
        c.save(); c.concat(cam.plane(.6)); c.translate(*L(a,b)); c.rotate(deg+t); c.scale(1.1,1.1); card(c,rk,k,back=bk); c.restore()
    stack(c,cam,*L(104,104),[5]*7+[25],deg)
    stack(c,cam,*L(0,0),[5,5,25],deg); stack(c,cam,*L(-86,-38),[5,5,25],deg); stack(c,cam,*L(-62,-41),[5],deg)
    light(c,130,330,620,'#260616',.6); rail(c,722,17,'#1f4a52','#5fa3a3','#f0d9a8'); 
    c.save(); c.translate(92,806); c.rotate(-72); c.scale(1.5,1.5); chart(c); c.restore(); glass(c,318,812,38)
    text(c,'Third Base',T('Young Serif',400,43),18,86,P(PRINT)); text(c,'78 days to the table.',T('Young Serif',400,16),20,110,P(PRINT))
    return save(s)
def above():
    s,c=start('#1b4c93'); k=1.3; cam=Cam((0,0,9000),(0,-.01,0),9000*k,195,556)
    c.save(); c.concat(cam.plane(0)); layout(c,cx=0,cy=-920,second='#ffd257',r0=720,k=.5,bm=90,ends=(70,110))
    for x in (-215,215): c.drawCircle(x,-22,30,P(PRINT,.9,2.6))
    fields(c); c.restore()
    shoe(c,cam,(86,-262),112,[(.2,RD),(.4,RD),(.62,RD),(.7,RD)],back='#24305e',L=300); rack(c,cam,(-146,-122),0,34,back='#24305e')
    for (a,b,t,rk,kk,bk) in ((-44,-262,0,'','s','#24305e'),(14,-258,2,'10','c',None),(-22,-107,-3,'J','d',None),(12,-114,3,'6','s',None)):
        c.save(); c.concat(cam.plane(.6)); c.translate(a,b); c.rotate(t); card(c,rk,kk,back=bk); c.restore()
    sleeve_hand(c,((52,176),14),.72)
    stack(c,cam,118,-90,[5]*7+[25]); stack(c,cam,0,0,[5,5,25]); stack(c,cam,-90,44,[5,5,25]); stack(c,cam,-68,47,[5])
    light(c,60,330,680,'#06102c',.55); rail(c,708,22,'#8a4526','#dc9558','#f6dcae'); c.save(); c.translate(92,800); c.rotate(-78); c.scale(1.4,1.4); chart(c); c.restore(); glass(c,316,806,42)
    text(c,'Third Base',T('Young Serif',400,43),18,78,P(PRINT)); text(c,'78 days to the table.',T('Young Serif',400,16),20,102,P(PRINT))
    return save(s)
def held():
    INK='#5a1a22'; s,c=start('#c9924c'); cam=Cam((40,330,900),(0,-20,0),1500,cy=392)
    c.save(); c.concat(cam.plane(0)); c.drawArc(skia.Rect.MakeLTRB(40-790,-900-790,40+790,-900+790),40,100,False,P(INK,.9,2.4)); c.drawArc(skia.Rect.MakeLTRB(40-836,-900-836,40+836,-900+836),40,100,False,P(INK,.9,2.4))
    arctext(c,'INSURANCE PAYS 2 TO 1',T('Young Serif',400,26),40,-900,823,95,P(INK,.9),4); c.restore()
    shoe(c,cam,(58,-96),116,[(.25,RD),(.45,RD),(.7,RD),(.78,RD)],back='#24305e',body='#fff6e0')
    for (a,b,t,rk,kk,bk) in ((-74,-140,-3,'10','c',None),(-72,-22,-7,'J','d',None),(-34,-30,2,'6','s',None)):
        c.save(); c.concat(cam.plane(.6)); c.translate(a,b); c.rotate(t); c.scale(1.1,1.1); card(c,rk,kk,back=bk); c.restore()
    light(c,330,120,760,'#3a1420',.6)
    c.save(); c.translate(192,602); c.rotate(-4); r=skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-166,-116,332,232),14,14)
    c.save(); c.translate(14,20); c.drawRRect(r,P('#2a0c10',.5,blur=12)); c.restore()
    c.drawRRect(r,P(RD)); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-165,-115,330,230),13,13),P('#ff8a70',.8,1))
    text(c,'No. Surrender.',T('Young Serif',400,34),-146,-66,P('#fff3da'))
    for i,l in enumerate(('Against a ten, 16 loses about three','times in four. Give up half the bet','and keep the other half.')): text(c,l,T('Young Serif',400,16.5),-145,-30+i*25,P('#fff3da'))
    text(c,'Back into the shoe',T('Young Serif',400,18),-145,84,P('#ffd77a')); c.restore()
    c.save(); c.translate(296,716); c.rotate(-128); sk='#d69a70'
    q=skia.Path(); q.moveTo(-190,-46); q.cubicTo(-120,-44,-60,-34,-20,-30); q.cubicTo(20,-30,40,-24,48,0); q.cubicTo(46,24,20,30,-20,31); q.cubicTo(-70,34,-120,60,-190,90); q.close()
    c.save(); c.translate(-6,-12); c.drawPath(q,P('#3a0a10',.45,blur=8)); c.restore(); c.drawPath(q,P(sk)); c.drawPath(q,P('#8a4a34',.6,1.2)); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(8,-18,46,17),15,15),P('#f3c8a8')); c.restore()
    text(c,'Third Base',T('Young Serif',400,43),18,78,P('#451119')); text(c,'78 days to the table.',T('Young Serif',400,16),20,102,P('#451119'))
    return save(s)
if __name__=='__main__':
    import cv2
    ims=[f() for f in (there,above,held)]; g=np.full((H*PX,30,3),255,np.uint8)
    out=np.concatenate([g,ims[0],g,ims[1],g,ims[2],g],1); out=np.concatenate([np.full((30,out.shape[1],3),255,np.uint8),out,np.full((30,out.shape[1],3),255,np.uint8)],0)
    cv2.imwrite('/tmp/cards/one/studies.jpg',cv2.resize(out,None,fx=.78,fy=.78,interpolation=cv2.INTER_AREA)[...,::-1],[1,92])
