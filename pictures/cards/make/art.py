"""Everything that is printed, engraved or gilded: card faces, the back, the plaques of the five moves, sign, day block, book cover, chips.
Every function returns a skia image or writes work/tex/<name>.png."""
import skia, numpy as np, math, os, re, cv2, sys
HERE=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,HERE+'/make')
OUT=HERE+'/work/tex/'
INK=0xff17161c; RED=0xffc81e1e; BLUE=0xff17489c; GOLD=0xfff0b323; PAPER=0xfffbf6e8; NAVY=0xff16305e; CREAM=0xfff6e3b0
_f={}
def face(n):
    if n not in _f: _f[n]=skia.Typeface.MakeFromFile(HERE+f'/assets/fonts/{n}.ttf')
    return _f[n]
def P(c,w=0,cap=True):
    p=skia.Paint(Color=c,AntiAlias=True)
    if w: p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(w); p.setStrokeJoin(skia.Paint.kRound_Join); p.setStrokeCap(skia.Paint.kRound_Cap if cap else skia.Paint.kButt_Cap)
    return p
def surf(w,h,c=0): 
    s=skia.Surface(int(w),int(h)); s.getCanvas().clear(c); return s
def save(s,n): s.makeImageSnapshot().save(OUT+n+'.png')
def glyphs(t,fn):
    f=skia.Font(face(fn),1000); f.setHinting(skia.FontHinting.kNone); f.setSubpixel(True); f.setLinearMetrics(True); g=f.textToGlyphs(t); return f,g,[w/1000 for w in f.getWidths(g)]
def textpath(t,fn,size,track=0,kern=True):
    f,g,w=glyphs(t,fn); out=skia.Path(); x=0
    for a,b in zip(g,w):
        q=f.getPath(a)
        if q is not None: q.transform(skia.Matrix.Scale(size/1000,size/1000)); out.addPath(q,x,0)
        x+=b*size+track
    return out,x-track
def words(c,t,fn,size,x,y,paint,track=0,at='c',width=None,tall=1):
    p,w=textpath(t,fn,size,track); k=1
    if width: k=width/w
    c.save(); c.translate(x-(w*k/2 if at=='c' else w*k if at=='r' else 0),y); c.scale(k,tall); c.drawPath(p,paint); c.restore(); return w*k
# --- suits, in a box of -1..1
def heart():
    p=skia.Path(); p.moveTo(0,1); p.cubicTo(-.22,.58,-.92,.18,-.92,-.42); p.cubicTo(-.92,-.80,-.66,-1,-.42,-1); p.cubicTo(-.18,-1,-.04,-.80,0,-.56); p.cubicTo(.04,-.80,.18,-1,.42,-1); p.cubicTo(.66,-1,.92,-.80,.92,-.42); p.cubicTo(.92,.18,.22,.58,0,1); p.close(); return p
def spade():
    p=skia.Path(); p.moveTo(0,-1); p.cubicTo(.18,-.62,.90,-.20,.90,.30); p.cubicTo(.90,.62,.68,.76,.46,.76); p.cubicTo(.28,.76,.14,.66,.07,.48); p.cubicTo(.09,.76,.18,.92,.36,1); p.lineTo(-.36,1); p.cubicTo(-.18,.92,-.09,.76,-.07,.48); p.cubicTo(-.14,.66,-.28,.76,-.46,.76); p.cubicTo(-.68,.76,-.90,.62,-.90,.30); p.cubicTo(-.90,-.20,-.18,-.62,0,-1); p.close(); return p
def diamond():
    p=skia.Path(); p.moveTo(0,-1); p.quadTo(.28,-.40,.74,0); p.quadTo(.28,.40,0,1); p.quadTo(-.28,.40,-.74,0); p.quadTo(-.28,-.40,0,-1); p.close(); return p
def club():
    p=skia.Path(); 
    for x,y in ((0,-.52),(-.48,.20),(.48,.20)): p.addCircle(x,y,.46)
    q=skia.Path(); q.moveTo(-.06,-.1); q.lineTo(.06,-.1); q.cubicTo(.08,.7,.16,.92,.36,1); q.lineTo(-.36,1); q.cubicTo(-.16,.92,-.08,.7,-.06,-.1); q.close(); p.addPath(q,0,0); return p
SUIT=dict(s=(spade,INK),h=(heart,RED),d=(diamond,RED),c=(club,INK))
def pip(c,s,x,y,r,turn=False,col=None):
    c.save(); c.translate(x,y); c.scale(r,-r if turn else r); c.drawPath(SUIT[s][0](),P(col or SUIT[s][1])); c.restore()
W,H,U=1270,1778,20  # card in 1/20 mm
def index(c,t,s):
    col=SUIT[s][1]
    for turn in (0,1):
        c.save()
        if turn: c.translate(W,H); c.rotate(180)
        if t=='10':
            words(c,'1','Copse-Regular',285,62,268,P(col),at='c',width=78); words(c,'0','Copse-Regular',285,142,268,P(col),at='c',width=92)
            for ch,x in (('1',62),('0',142)): words(c,ch,'Copse-Regular',285,x,268,P(col,7),at='c',width=78 if ch=='1' else 92)
        else:
            words(c,t,'Copse-Regular',300,112,272,P(col),at='c',width=138); words(c,t,'Copse-Regular',300,112,272,P(col,8),at='c',width=138)
        pip(c,s,112,365,62); c.restore()
def paper(rng=1):
    s=surf(W,H); c=s.getCanvas(); c.drawRoundRect(skia.Rect(0,0,W,H),66,66,P(PAPER)); return s,c
def number(t,s):
    S,c=paper(); index(c,t,s); L,R,M=395,W-395,W/2; r=122
    ys=[270+i*(H-540)/3 for i in range(4)] if t in('9','10') else [270,H/2,H-270]
    lay=[(x,y) for x in (L,R) for y in ys]
    if t=='10': lay+=[(M,(ys[0]+ys[1])/2),(M,(ys[2]+ys[3])/2)]
    for x,y in lay: pip(c,s,x,y,r,turn=y>H/2+5)
    save(S,t+s)
def king():
    svg=open(HERE+'/assets/kd_notp.svg').read()
    for a,b in (('#df0000','#cf2320'),('#e2d200','#f2b32a'),('#1156a1','#17489c'),('#6194bb','#4f86c6'),('#66901c','#a9761a'),('#1a5b22','#5a3410'),('#FFFFFF','#fbf6e8')): svg=svg.replace(a,b)
    d=skia.SVGDOM.MakeFromStream(skia.MemoryStream(svg.encode())); cs=d.containerSize(); k=1400/cs.width()
    s=surf(1400,cs.height()*k); c=s.getCanvas(); c.scale(k,k); d.render(c); im=s.makeImageSnapshot().toarray()
    # inside of the frame only: the figure, its two large pips; the frame is drawn anew
    h,w=im.shape[:2]; x0,x1,y0,y1=[int(v) for v in (w*.138,w*.862,h*.0985,h*.9025)]
    fig=skia.Image.fromarray(cv2.cvtColor(im[y0:y1,x0:x1],cv2.COLOR_BGRA2RGBA),colorType=skia.kRGBA_8888_ColorType)
    S,c=paper(); B=skia.Rect(212,150,W-212,H-150)
    c.drawImageRect(fig,B,skia.SamplingOptions(skia.CubicResampler.Mitchell())); c.drawRect(B,P(BLUE,9)); c.drawRect(B.makeOutset(13,13),P(BLUE,4))
    index(c,'K','d'); save(S,'Kd')
def leafscroll(c,x,y,r,a0,sg,n,paint,fill):
    # a tendril rolled up, leaves on its outside
    pts=[]
    for i in range(80):
        t=i/79; a=a0+sg*t*4.6; q=r*(1-t)**.85+r*.10; pts.append((x+q*math.cos(a),y+q*math.sin(a)))
    p=skia.Path(); p.moveTo(*pts[0]); [p.lineTo(*q) for q in pts[1:]]; c.drawPath(p,paint); c.drawCircle(*pts[-1],r*.13,fill)
    for i in range(4,62,60//n):
        (ax,ay),(bx,by)=pts[i],pts[i+1]; d=math.atan2(by-ay,bx-ax)-sg*.95; l=r*.42*(1-i/90)
        q=skia.Path(); q.moveTo(ax,ay); q.quadTo(ax+l*.7*math.cos(d-.55),ay+l*.7*math.sin(d-.55),ax+l*math.cos(d),ay+l*math.sin(d)); q.quadTo(ax+l*.5*math.cos(d+.5),ay+l*.5*math.sin(d+.5),ax,ay); c.drawPath(q,fill)
def openbook(c,x,y,r,line,fill,ground):
    c.save(); c.translate(x,y); c.scale(r,r)
    p=skia.Path(); p.moveTo(0,-.42); p.cubicTo(-.3,-.66,-.75,-.62,-1,-.5); p.lineTo(-1,.42); p.cubicTo(-.75,.30,-.3,.28,0,.52); p.cubicTo(.3,.28,.75,.30,1,.42); p.lineTo(1,-.5); p.cubicTo(.75,-.62,.3,-.66,0,-.42); p.close()
    q=skia.Path(p); q.offset(0,.12); c.drawPath(q,P(fill)); c.drawPath(p,P(ground)); c.drawPath(p,P(line,.055)); c.drawLine(0,-.42,0,.52,P(line,.05))
    for i in range(4):
        yy=-.34+i*.17
        for sg in (-1,1):
            q=skia.Path(); q.moveTo(sg*.14,yy+.03); q.cubicTo(sg*.35,yy-.12,sg*.7,yy-.10,sg*.86,yy-.05); c.drawPath(q,P(line,.04))
    c.restore()
def back(col=0xff1c4696,name='back'):
    S,c=paper(); B=skia.Rect(62,62,W-62,H-62); pc=PAPER
    c.drawRoundRect(B,30,30,P(col)); c.save(); c.clipRect(B.makeInset(30,30))
    # engine-turned ground: two families of waves crossing, a dot in every mesh
    for sg in (1,-1):
        for k in range(-60,120):
            p=skia.Path(); 
            for i in range(0,121):
                t=i/120*(H+80)-40; x=k*34+sg*t*.72+9*math.sin(t*.0924+k*math.pi); (p.moveTo if i==0 else p.lineTo)(x,t)
            c.drawPath(p,P(pc,4.2))
    c.restore()
    c.drawRect(B.makeInset(30,30),P(pc,7)); c.drawRect(B.makeInset(16,16),P(pc,4))
    for k in range(46):  # beads round the edge
        pass
    for turn in (0,1):
        c.save()
        if turn: c.translate(W,H); c.rotate(180)
        # corner fans
        for sx,x in ((1,96),(-1,W-96)):
            c.save(); c.translate(x,96); c.scale(sx,1); q=skia.Path(); q.moveTo(0,0); q.lineTo(268,0); q.arcTo(skia.Rect(-268,-268,268,268),0,90,False); q.close(); c.clipPath(q,True); c.drawPaint(P(col))
            for i in range(10):
                a=math.radians(4.5+i*9); c.drawLine(40*math.cos(a),40*math.sin(a),228*math.cos(a),228*math.sin(a),P(pc,6)); c.drawCircle(238*math.cos(a),238*math.sin(a),9,P(pc))
            for r in (44,266): c.drawCircle(0,0,r,P(pc,7))
            c.drawCircle(0,0,24,P(pc)); c.restore()
        # medallion of the half
        x,y,r=W/2,H*.295,300
        q=skia.Path(); n=16
        for i in range(n*12+1):
            a=i/(n*12)*2*math.pi; rr=r+20*abs(math.sin(a*n/2)); (q.moveTo if i==0 else q.lineTo)(x+rr*math.cos(a),y+rr*math.sin(a))
        c.drawPath(q,P(pc)); c.drawCircle(x,y,r-8,P(col)); c.drawCircle(x,y,r-26,P(pc,5))
        for i in range(72):
            a=i/72*2*math.pi; c.drawLine(x+(r-40)*math.cos(a),y+(r-40)*math.sin(a),x+(r-(74 if i%2 else 96))*math.cos(a),y+(r-(74 if i%2 else 96))*math.sin(a),P(pc,5))
        c.drawCircle(x,y,r-108,P(pc,6)); openbook(c,x,y+8,128,col,pc,pc)
        c.save(); c.translate(x,y-124); c.scale(26,26); c.drawPath(spade(),P(pc)); c.restore()
        c.drawCircle(x,y+126,9,P(pc)); c.drawCircle(x-34,y+118,6,P(pc)); c.drawCircle(x+34,y+118,6,P(pc))
        # scrolls between the medallions, at the sides
        for sg in (-1,1):
            q=skia.Path(); q.addOval(skia.Rect.MakeXYWH(x+sg*400-140,H/2-215-8,280,215)); 
            c.drawCircle(x+sg*395,H/2-118,122,P(col)); c.drawCircle(x+sg*395,H/2-118,116,P(pc,5)); leafscroll(c,x+sg*395,H/2-118,86,math.pi/2 if sg>0 else math.pi/2,sg,7,P(pc,8),P(pc))
        c.restore()
    # heart of the back: a band across the middle with four suits
    c.drawRoundRect(skia.Rect.MakeXYWH(W/2-285,H/2-62,570,124),62,62,P(pc)); c.drawRoundRect(skia.Rect.MakeXYWH(W/2-274,H/2-51,548,102),51,51,P(col)); c.drawRoundRect(skia.Rect.MakeXYWH(W/2-262,H/2-39,524,78),39,39,P(pc,4))
    for i,s in enumerate('shdc'): 
        c.save(); c.translate(W/2-165+110*i,H/2); c.scale(30,-30 if i>1 else 30); c.drawPath(SUIT[s][0](),P(pc)); c.restore()
    save(S,name)
# --- engraved hands for the plaques
def engrave(pose,view,size,lift=0,sex='male',box=None,step=9.,light=(-.5,.55,.75)):
    """ink (0..1) of a hand seen along `view` = 3x3 rows right, up, towards us; crop box in metres (x0,y0,x1,y1); size in px wide"""
    import hands
    p,f=hands.hand(sex,{**hands.POSES[pose]} if isinstance(pose,str) else pose,'R'); p=p@np.array(view,float).T
    x0,y0,x1,y1=box; SS=2; k=size*SS/(x1-x0); w,h=int(size*SS),int((y1-y0)*k)
    n=np.cross(p[f[:,1]]-p[f[:,0]],p[f[:,3]]-p[f[:,0]]); n/=np.linalg.norm(n,axis=1)[:,None]+1e-12; q=p[f].mean(1)
    tone=np.ones((h,w),'f4'); dep=np.full((h,w),-1.,'f4'); L=np.array(light); L=L/np.linalg.norm(L)
    xy=np.stack([(p[:,0]-x0)*k,(y1-p[:,1])*k],1).astype('i4')
    for i in np.argsort(q[:,2]):
        if n[i,2]<=0: continue
        cv2.fillConvexPoly(tone,xy[f[i]],float(max(0,n[i]@L))); cv2.fillConvexPoly(dep,xy[f[i]],float(q[i,2]))
    m=(dep>-.9).astype('f4'); g=cv2.GaussianBlur(np.where(m>0,dep,dep[m>0].min()-.03),(0,0),1.6)
    e=np.hypot(cv2.Sobel(g,5,1,0),cv2.Sobel(g,5,0,1)); line=np.clip((e-.010)/.010,0,1)
    crease=cv2.GaussianBlur(tone,(0,0),2)-cv2.GaussianBlur(tone,(0,0),7); line=np.maximum(line,np.clip((-crease-.05)/.05,0,1)*m)
    line=cv2.GaussianBlur(cv2.dilate(line,np.ones((3,3))),(0,0),1)
    t=cv2.GaussianBlur(tone,(0,0),4); yy,xx=np.mgrid[:h,:w].astype('f4'); u=(yy*.55+xx*.84+14*t)/(step*SS)
    wave=np.abs((u%1)-.5)*2; dark=np.clip((.66-t)/.62,0,.8); hat=np.clip((dark-(1-wave)*1.0+.0)/.10,0,1)*(dark>.03)*m; hat=np.clip((wave-(1-dark))/.14,0,1)*m
    ink=np.clip(np.maximum(line,hat*.9),0,1); return cv2.resize(ink,(size,h//SS),interpolation=cv2.INTER_AREA),cv2.resize(m,(size,h//SS),interpolation=cv2.INTER_AREA)
PW,PH=720,930  # plaque 36 x 46.5 mm, 20 px to the mm
def pearl(seed,w=PW,h=PH,base=(250,241,220)):
    r=np.random.default_rng(seed); n=np.zeros((h,w),'f4')
    for s,a in ((420,1.),(200,.5),(90,.18)):
        q=r.normal(size=(h//s+4,w//s+4)).astype('f4'); n+=a*cv2.resize(q,(w,h),interpolation=cv2.INTER_CUBIC)
    v=np.sin(n*2.6); u=np.sin(n*1.9+1.3); im=np.array(base,'f4')+v[...,None]*np.array([3,4,7.])+u[...,None]*np.array([4,0,-6.])
    return np.clip(im,0,255).astype(np.uint8)
def stamp(im,ink,mask,x,y,col,ground=None):
    h,w=ink.shape; Y0,X0=max(0,y),max(0,x); a=ink[Y0-y:min(h,im.shape[0]-y),X0-x:min(w,im.shape[1]-x)]; b=mask[Y0-y:min(h,im.shape[0]-y),X0-x:min(w,im.shape[1]-x)]
    R=im[Y0:Y0+a.shape[0],X0:X0+a.shape[1]].astype('f4')
    if ground is not None: R=R*(1-b[...,None])+np.array(ground)*b[...,None]
    im[Y0:Y0+a.shape[0],X0:X0+a.shape[1]]=(R*(1-a[...,None])+np.array(col)*a[...,None]).astype(np.uint8)
TOP=[[0,1,0],[1,0,0],[0,0,-1]]        # back of the hand, fingers up
def tilt(v,ax,d):
    import hands; return (hands.rot(ax,d)@np.array(v,float))
def chipstack(c,x,y,n,r,col,pc):
    ry=r*.36; t=r*.27
    for i in range(n):
        yy=y-i*t; dx=(0,3,-2,4,-1)[i%5]*r/90
        q=skia.Path(); q.addArc(skia.Rect(x+dx-r,yy-ry,x+dx+r,yy+ry),0,180); q.arcTo(skia.Rect(x+dx-r,yy-t-ry,x+dx+r,yy-t+ry),180,-180,False); q.close(); c.drawPath(q,P(pc)); 
        for a in range(8,180,27):
            A=math.radians(a+i*11%27); xx=x+dx+r*math.cos(A); yb=yy+ry*math.sin(A); xx2=x+dx+r*math.cos(A+.2); yb2=yy+ry*math.sin(A+.2); z=skia.Path(); z.moveTo(xx,yb); z.lineTo(xx2,yb2); z.lineTo(xx2,yb2-t); z.lineTo(xx,yb-t); z.close(); c.drawPath(z,P(col))
        c.drawPath(q,P(col,r*.055)); c.drawOval(skia.Rect(x+dx-r,yy-t-ry,x+dx+r,yy-t+ry),P(pc)); c.drawOval(skia.Rect(x+dx-r,yy-t-ry,x+dx+r,yy-t+ry),P(col,r*.055))
    c.drawOval(skia.Rect(x+dx-r*.62,yy-t-ry*.62,x+dx+r*.62,yy-t+ry*.62),P(col,r*.045)); c.save(); c.translate(x+dx,yy-t); c.scale(r*.26,r*.13); c.drawPath(spade(),P(col)); c.restore()
MOVES=('HIT','STAND','DOUBLE','SPLIT','SURRENDER')
def plaque(word,seed):
    rest_=word=='SPLIT'; ink=(23,48,94) if not rest_ else (122,120,116); a=0xff000000|(ink[0]<<16)|(ink[1]<<8)|ink[2]
    im=pearl(seed,base=(250,241,220) if not rest_ else (214,206,186)); g=(255,250,236) if not rest_ else (222,214,196)
    s=surf(PW,PH); c=s.getCanvas(); c.drawImage(skia.Image.fromarray(np.dstack([im,np.full(im.shape[:2],255,np.uint8)]).copy(),colorType=skia.kRGBA_8888_ColorType),0,0)
    gold=0xffc8922c if not rest_ else 0xff9f9a8c; red=0xffc3281f if not rest_ else a
    c.drawRoundRect(skia.Rect(22,22,PW-22,PH-22),58,58,P(gold,9)); c.drawRoundRect(skia.Rect(40,40,PW-40,PH-40),44,44,P(a,5))
    words(c,word,'FjallaOne-Regular',158,PW/2,PH-84,P(a),track=5,width=594 if word=='SURRENDER' else None)
    c.drawLine(78,PH-246,PW-78,PH-246,P(gold,6))
    bot=PH-262
    if word=='DOUBLE': 
        pg=0xfffffaec; chipstack(c,222,bot-66,6,138,a,pg); chipstack(c,PW-212,bot-66,6,138,red,pg)
    if word=='SURRENDER': chipstack(c,PW/2+130,205,2,96,a,0xfffffaec)
    im=cv2.cvtColor(s.makeImageSnapshot().toarray(),cv2.COLOR_BGRA2RGB).copy()
    V=lambda *r: r
    if word=='HIT':
        v=tilt([[1,0,0],[0,0,-1],[0,1,0]],(0,0,1),-34) ; v=tilt(v,(0,1,0),-28)
        e,m=engrave('point',v,640,box=(.045,-.150,.225,.020)); stamp(im,e,m,-6,bot-10-e.shape[0]+0,ink,g)
    if word=='STAND':
        e,m=engrave('flat',TOP,560,box=(-.072,.062,.072,.222)); stamp(im,e,m,80,54,ink,g)
    if word=='SPLIT':
        e,m=engrave('two',TOP,560,box=(-.062,.070,.082,.226)); stamp(im,e,m,80,60,ink,g)
    if word=='SURRENDER':
        v=tilt(TOP,(0,0,1),38); e,m=engrave('point',v,600,box=(-.16,.035,-.005,.170)); stamp(im,e,m,46,bot-e.shape[0],ink,g)
    s2=surf(PW,PH); c=s2.getCanvas(); c.drawImage(skia.Image.fromarray(np.dstack([im,np.full(im.shape[:2],255,np.uint8)]).copy(),colorType=skia.kRGBA_8888_ColorType),0,0)
    if word=='HIT':
        for i in (1,2,3): c.drawArc(skia.Rect.MakeXYWH(520-46*i-(-0),bot-36-20*i,92*i,40*i),200,140,False,P(red,9))
        c.drawLine(420,bot-4,630,bot-4,P(a,7))
    if word=='STAND':
        for sg in (-1,1):
            for i in (0,1): q=skia.Path(); xx=PW/2+sg*(232+i*36); q.moveTo(xx,300-40*i+30); q.quadTo(xx+sg*26,390,xx,470+40*i-30); c.drawPath(q,P(red,10))
    if word=='SURRENDER': c.drawLine(92,300,430,300,P(red,13)); 
    save(s2,'move_'+word)
def sign():
    w,h=1500,1360; s=surf(w,h,0xfffbf4e0); c=s.getCanvas(); c.drawRect(skia.Rect(34,34,w-34,h-34),P(NAVY,14)); c.drawRect(skia.Rect(62,62,w-62,h-62),P(0xffb9822a,6))
    c.drawRect(skia.Rect(62,62,w-62,330),P(NAVY)); words(c,'6 DECKS','Gloock-Regular',250,w/2,278,P(CREAM),track=22)
    y=470
    for t,k in (('Double any first two cards,',1),('also after a split.',0),('Split to 4 hands,',1),('aces once, one card each.',0),('Late surrender.',1)):
        words(c,t,'YoungSerif-Regular',100,w/2,y,P(INK)); y+=132 if k else 208
        if not k: c.save(); c.translate(w/2,y-130); 
        if not k: c.scale(24,24); c.drawPath(diamond(),P(RED)); c.restore()
    save(s,'sign')
def days(n=78):
    w,h=1100,1180; s=surf(w,h,0xfffcf5e2); c=s.getCanvas(); c.drawRect(skia.Rect(0,0,w,420),P(0xffbf2a22)); words(c,'UNTIL THE EVENING','FjallaOne-Regular',130,w/2,372,P(0xfffff3d6),track=10)
    words(c,str(n),'Bevan-Regular',540,w/2,870,P(INK)); words(c,'days','Gloock-Regular',235,w/2,1085,P(0xffbf2a22))
    save(s,'days')
def cover():
    w,h=1300,1840; s=surf(w,h,0xffa8231f); c=s.getCanvas(); g=0xffe8b647
    for o,k in ((70,16),(104,5),(128,5)): c.drawRoundRect(skia.Rect(o,o,w-o,h-o),24,24,P(g,k))
    words(c,'The','Elsie-Black',250,w/2,460,P(g)); words(c,'Book','Elsie-Black',400,w/2,800,P(g))
    c.save(); c.translate(w/2,1250); 
    for i in range(48):
        a=i/48*2*math.pi; r0,r1=300,(352 if i%2 else 330); c.drawLine(r0*math.cos(a),r0*math.sin(a),r1*math.cos(a),r1*math.sin(a),P(g,8))
    c.drawCircle(0,0,284,P(g,8)); c.save(); c.scale(190,205); c.drawPath(spade(),P(g)); c.restore(); c.restore()
    for tx in (0,1):
        for ty in (0,1):
            c.save(); c.translate(w*tx,h*ty); c.scale(1-2*tx,1-2*ty); leafscroll(c,250,250,84,-2.4,1,6,P(g,9),P(g)); c.restore()
    save(s,'cover')
CHIPS=dict(red=(0xffc42a22,0xfffbf1dc),blue=(0xff1d4f9f,0xfffbf1dc),green=(0xff1c7a48,0xfffbf1dc),black=(0xff24222a,0xfffbf1dc),violet=(0xff6b3c8f,0xfff6dfa0),yellow=(0xffeeb62c,0xff7a2320))
def chip(name):
    b,sp=CHIPS[name]; n=900; s=surf(n,n,b); c=s.getCanvas(); r=n/2; c.translate(r,r)
    for i in range(8):
        c.save(); c.rotate(i*45); q=skia.Path(); q.addArc(skia.Rect(-r-9,-r-9,r+9,r+9),-90-9,18); q.lineTo(0,0); q.close(); d=skia.Path(); d.addCircle(0,0,r*.70); c.clipPath(d,skia.ClipOp.kDifference,True); c.drawPath(q,P(sp)); 
        c.restore(); c.save(); c.rotate(i*45+22.5); c.translate(0,-r*.85); c.scale(r*.062,r*.075); c.drawPath(SUIT['shdc'[i%4]][0](),P(sp)); c.restore()
    c.drawCircle(0,0,r*.69,P(sp,9)); c.drawCircle(0,0,r*.60,P(0xfff8ecd0)); c.drawCircle(0,0,r*.60,P(sp if name!='yellow' else b,8)); c.drawCircle(0,0,r*.53,P(b,7))
    openbook(c,0,r*.10,r*.31,b,b,0xfffdf6e4); c.save(); c.translate(0,-r*.32); c.scale(r*.10,r*.11); c.drawPath(spade(),P(b)); c.restore(); save(s,'chip_'+name)
    e=surf(1600,64,b); c=e.getCanvas()
    for i in range(8): x=i*200; c.drawRect(skia.Rect(x-40,0,x+40,64),P(sp)); 
    c.drawRect(skia.Rect(1560,0,1600,64),P(sp)); save(e,'edge_'+name)
if __name__=='__main__':
    number('10','s'); number('6','h'); king(); back(); sign(); days(); cover(); [chip(k) for k in CHIPS]; [plaque(w,i+3) for i,w in enumerate(MOVES)]
