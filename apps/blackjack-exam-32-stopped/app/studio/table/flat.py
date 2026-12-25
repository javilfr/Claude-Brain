"""Everything that is printed or moulded and drawn flat, in millimetres: the cloth, chips, plaques, chart, letters. Arrays 0..255."""
import os, cv2
from base import *
from cards import card, pip, RED, BLACK, PAPER
CREAM,GOLDINK='#fbf0d6','#ffca4e'
BLUECLOTH='#164790'
INKS={'hit':'#1f8a5b','stand':'#c23a2e','double':'#e6a62a','split':'#2a78c8','surrender':'#84509a'}
def fibres(h,w,seed,px):
    """the skin of speed cloth: a fine weave, short fibres lying every way, none stronger than the others; about -1..1"""
    r=np.random.default_rng(seed); out=np.zeros((h,w),np.float32)
    for ang,am in ((8,1),(98,.9),(52,.7),(-37,.7)):
        n=r.normal(size=(h,w)).astype(np.float32); L=int(px*1.1)|1; k=np.zeros((L,L),np.float32); q=math.radians(ang); cv2.line(k,(int(round(L/2-L/2*math.cos(q))),int(round(L/2+L/2*math.sin(q)))),(int(round(L/2+L/2*math.cos(q))),int(round(L/2-L/2*math.sin(q)))),1,1)
        q=cv2.filter2D(n,-1,k/k.sum()); out+=am*q/q.std()
    return out/out.std()
class Cloth:
    """printing(draw) is called with a skia canvas in table millimetres, y towards the player"""
    def __init__(s,x0,x1,v0,v1,px=8,seed=5): s.x0,s.x1,s.v0,s.v1,s.px,s.seed=x0,x1,v0,v1,px,seed; s.w,s.h=int((x1-x0)*px),int((v1-v0)*px)
    def make(s,printing,wear=(),colour=BLUECLOTH,slides=(),centre=None):
        h,w=s.h,s.w; a,sf,c=canvas(w,h); c.scale(s.px,s.px); c.translate(-s.x0,s.v1); printing(c); sf.flushAndSubmit(); ink=straight(a).astype(np.float32); al=ink[...,3]/255
        F=fibres(h,w,s.seed,s.px); big=noise(h,w,s.px*38,s.seed+1,3); mid=noise(h,w,s.px*.9,s.seed+2,3)
        yy,xx=np.mgrid[0:h,0:w].astype(np.float32); X=xx/s.px+s.x0; V=s.v1-yy/s.px; W=np.zeros((h,w),np.float32)
        for x,v,rx,ry,t,am in wear:
            co,si=math.cos(math.radians(t)),math.sin(math.radians(t)); dx,dy=X-x,V-v; q=((dx*co+dy*si)/rx)**2+((-dx*si+dy*co)/ry)**2; W=np.maximum(W,am*np.exp(-q*1.4)*(1+.15*mid))
        # the nap: brushed along the arcs by years of cards and sleeves, broad soft strokes; and the faint paths on which cards slide
        cx,cv=centre or (0,s.v1); ra=np.hypot(X-cx,V-cv); an=np.arctan2(X-cx,cv-V)*ra.mean(); ns=noise(700,700,(4,40),s.seed+7,3); nb=noise(700,700,(34,120),s.seed+8,2)
        gx=((an-an.min())/(np.ptp(an)+1)*699).astype(np.float32); gy=((ra-ra.min())/(np.ptp(ra)+1)*699).astype(np.float32); nap=cv2.remap((.55*ns+.8*nb).astype(np.float32),gx,gy,cv2.INTER_CUBIC)
        b2,sf2,c2=canvas(w//4,h//4); c2.scale(s.px/4,s.px/4); c2.translate(-s.x0,s.v1); rr=np.random.default_rng(s.seed)
        for (x0_,v0_),(xm,vm),(x1_,v1_),wd,n_,al_ in slides:
            for _ in range(n_):
                j=lambda q:q+rr.normal(0,wd*.16); p=skia.Path(); p.moveTo(j(x0_),-j(v0_)); p.quadTo(j(xm),-j(vm),j(x1_),-j(v1_)); c2.drawPath(p,P('#ffffff',al_*rr.uniform(.4,1),wd*rr.uniform(.12,.6),blur=wd*.10,cap=True))
        sf2.flushAndSubmit(); sl=cv2.resize(b2[...,3].astype(np.float32)/255,(w,h),interpolation=cv2.INTER_CUBIC)*(1+.25*F*.6)
        base=np.array([int(colour[i:i+2],16) for i in (1,3,5)],np.float32); 
        col=base*(1+.05*F[...,None]*np.array([1.3,1.,.8])+.045*big[...,None]+.042*nap[...,None])+sl[...,None]*np.array([70,72,58])+W[...,None]*np.array([34,34,26])
        al=al*np.clip(1-.10*np.maximum(0,F-.5)-.05-W*np.clip(.5+.16*mid+.42*F,0,1)*.85-.16*np.clip(mid*1.4-.9,0,1),0,1)
        out=col*(1-al[...,None])+ink[...,:3]*(1+.035*F[...,None])*al[...,None]; s.height=(F*.5+al*.6).astype(np.float32); return np.clip(out,0,255).astype(np.uint8)
CHIP={5:('#b51f2a','#f3ead8','#22408c'),25:('#12704a','#f3e6c6','#e07b28'),100:('#1c1b22','#efe4cc','#c79a3c'),1:('#ddd6c8','#2a62a8','#b0452f')}
def chip(v,n=1024):
    """top of a moulded clay chip (n x n) and under it its edge unrolled (n x n/8)"""
    a,sf,c=canvas(n,n+n//8); A,B,D=CHIP[v]; z=n/39.; c.save(); c.scale(z,z); c.translate(19.5,19.5); c.drawRect(skia.Rect.MakeLTRB(-20,-20,20,20),P(A)); r=30
    spots={5:[(k*60,((-9,9,B),)) for k in range(6)],25:[(k*90,((-15,-7,B),(-7,7,D),(7,15,B))) for k in range(4)],100:[(k*45,((-6,-1.5,B),(1.5,6,D if k%2 else B))) for k in range(8)],1:[(k*90,((-14,-3,B),(3,14,D))) for k in range(4)]}[v]
    for m,g in spots:
        for q0,q1,co in g:
            p=skia.Path(); p.moveTo(0,0); p.arcTo(skia.Rect.MakeLTRB(-r,-r,r,r),m+q0,q1-q0,False); p.close(); c.drawPath(p,P(co))
    c.drawCircle(0,0,14.3,P(A)); 
    for i in range(24):   # the mould's ring of small diamonds
        c.save(); c.rotate(i*15); c.translate(0,-13.2); c.drawPath(poly([(0,-.75),(.55,0),(0,.75),(-.55,0)]),P('#000000' if v!=100 else '#ffffff',.22)); c.restore()
    c.drawCircle(0,0,11.9,P('#000000',.35)); c.drawCircle(0,0,11.6,P('#f6efdc'))
    c.drawCircle(0,0,10.7,P(A,1,.55)); c.drawCircle(0,0,9.9,P(D,.9,.25))
    for i in range(60): c.save(); c.rotate(i*6); c.drawLine(0,-9.7,0,-9.0,P(A,.8,.28)); c.restore()
    f=T('Besley',800,10.5 if v<100 else 7.8); text(c,str(v),f,0,3.7 if v<100 else 2.75,P('#1d1a24'),'m',-.2)
    c.drawLine(-5.2,5.6,5.2,5.6,P(A,1,.4)); c.restore()
    c.save(); c.translate(0,n); c.drawRect(skia.Rect.MakeWH(n,n/8),P(A))
    for m,g in spots:
        for q0,q1,co in g:
            for t in (-360,0,360): c.drawRect(skia.Rect.MakeLTRB((m+q0+t)/360*n,0,(m+q1+t)/360*n,n/8),P(co))
    c.restore(); sf.flushAndSubmit(); q=a[...,:3].astype(np.float32); g=noise(n+n//8,n,5,v,2)[...,None]; b=noise(n+n//8,n,60,v+1,2)[...,None]; return np.clip(q*(1+.05*g+.05*b)+4*g,0,255).astype(np.uint8)
def pearl(h,w,ink,seed,depth=.16):
    """cast celluloid with a little pearl in it: one colour, slow silky clouds, no pattern"""
    u,v=noise(h,w,h*1.3,seed,2),noise(h,w,h*1.1,seed+1,2); q=np.sin(2.2*u+2.6*v+np.linspace(0,2.4,w)[None]+np.linspace(0,1.1,h)[:,None]); q=q*.7+.3*noise(h,w,(h*.16,h*.5),seed+2,2)
    A=np.array([int(ink[i:i+2],16) for i in (1,3,5)],np.float32); return A*.86*(1+depth*q[...,None])+10*np.clip(q,0,1)[...,None]
def plaque(word,w,h,ink,seed,size,px=22,letter='#fdf3da',groove=False,sx=.92,tr=.35):
    """a heavy casino plaque w x h mm: (colour, height) with its engraved and filled word"""
    W,H=int(w*px),int(h*px); im=np.dstack([np.clip(pearl(H,W,ink,seed),0,255).astype(np.uint8),np.full((H,W),255,np.uint8)]); im=np.ascontiguousarray(im); sf=skia.Surface(im,colorType=skia.kRGBA_8888_ColorType); a,sa,ca=canvas(W,H)
    for c in (sf.getCanvas(),ca):
        c.save(); c.scale(px,px); e=2.7
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(e,e,w-e,h-e),2.4,2.4),P(letter,1,.62)); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(e+1.15,e+1.15,w-e-1.15,h-e-1.15),1.6,1.6),P(letter,.9,.24))
        text(c,word,T('Besley',900 if size>9 else 800,size,sx=sx),w/2,h/2+size*.36,P(letter),'m',tr)
        if groove: c.drawLine(w/2,e,w/2,e+2.6,P(letter,1,.5)); c.drawLine(w/2,h-e,w/2,h-e-2.6,P(letter,1,.5))
        c.restore()
    sa.flushAndSubmit(); cut=a[...,3].astype(np.float32)/255; r=np.random.default_rng(seed+5); c=sf.getCanvas(); scr,ss,cs=canvas(W,H)
    for i in range(int(w*h/14)):   # small scratches of use
        x,y,t,l=r.uniform(0,W),r.uniform(0,H),r.normal(.3,.8),r.uniform(1,8)*px*r.uniform(.3,1); q=skia.Path(); q.moveTo(x,y); q.quadTo(x+l*.5*math.cos(t),y+l*.5*math.sin(t)+r.normal(0,4),x+l*math.cos(t),y+l*math.sin(t)); c.drawPath(q,P('#ffffff',float(r.uniform(.04,.17)),float(r.uniform(.8,1.8)))); cs.drawPath(q,P('#ffffff',.5,1.4))
    sf.flushAndSubmit(); ss.flushAndSubmit(); o=im[...,:3].astype(np.float32); g=cv2.GaussianBlur(cut,(0,0),px*.12); o*=(1-.30*np.clip(g-cut,0,1))[...,None]*(1-.16*np.roll(cut,(-3,-3),(0,1))*(1-cut))[...,None]
    return np.clip(o,0,255).astype(np.uint8),(1-cut*.85-scr[...,3].astype(np.float32)/255*.08).astype(np.float32)
H_=dict(zip('17 16 15 14 13 12 11 10 9 8'.split(),('SSSSSSSSSS','SSSSSHHRRR','SSSSSHHHRH','SSSSSHHHHH','SSSSSHHHHH','HHSSSHHHHH','DDDDDDDDDH','DDDDDDDDHH','HDDDDHHHHH','HHHHHHHHHH')))
S_=dict(zip('A9 A8 A7 A6 A5 A4 A3 A2'.split(),('SSSSSSSSSS','SSSSSSSSSS','SDDDDSSHHH','HDDDDHHHHH','HHDDDHHHHH','HHDDDHHHHH','HHHDDHHHHH','HHHDDHHHHH')))
P_=dict(zip('A 10 9 8 7 6 5 4 3 2'.split(),('PPPPPPPPPP','SSSSSSSSSS','PPPPPSPPSS','PPPPPPPPPP','PPPPPPHHHH','PPPPPHHHHH','DDDDDDDDHH','HHHPPHHHHH','PPPPPPHHHH','PPPPPPHHHH')))
LET={'H':'hit','S':'stand','D':'double','P':'split','R':'surrender'}
CW,CH,CARDW,CARDH=2.2,3.02,82.,48.5
BLOCKS=[('HARD',H_,6.6),('SOFT',S_,32.6),('PAIRS',P_,58.4)]; TOP=13.6
def chart(n=0,px=26,seed=3,count=False):
    """the pocket card, laminated, 82 x 48.5 mm: three blocks of ten dealer's cards; n squares inked in"""
    w,h=CARDW,CARDH; W,H=int(w*px),int(h*px); a,sf,c=canvas(W,H,'#e9e4d4'); c.scale(px,px); ink='#1a2142'
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(1.3,1.3,w-1.3,h-1.3),1.6,1.6),P('#fdf8ea'))
    if count: text(c,'41 of 280 by heart',T('Besley',700,4.5,it=True),3.4,7.0,P('#a3301f'),'l',0)
    text(c,'SIX DECKS',T('Besley',800,1.85),w-3.2,4.4,P(ink),'r',.18); text(c,'DEALER STANDS ON 17',T('Besley',800,1.85),w-3.2,6.6,P(ink),'r',.1)
    c.drawLine(3.2,8.6,w-3.2,8.6,P(ink,.8,.22)); rng=np.random.default_rng(seed); sit=set(rng.permutation(280)[:n]); k=0
    for name,tab,x0 in BLOCKS:
        text(c,name,T('Besley',800,1.9),x0,11.0,P(ink),'l',.25)
        for j,t in enumerate('2 3 4 5 6 7 8 9 10 A'.split()): text(c,t,T('Besley',800,1.7,sx=.8 if t=='10' else 1),x0+CW*(j+.5),TOP-.45,P(ink),'m')
        for i,(t,row) in enumerate(tab.items()):
            text(c,t+('+' if t=='17' else '\u2212' if t=='8' and name=='HARD' else ''),T('Besley',800,1.9,sx=.84),x0-.5,TOP+i*CH+2.2,P(ink),'r')
            for j in range(10):
                r=skia.Rect.MakeXYWH(x0+j*CW+.07,TOP+i*CH+.07,CW-.14,CH-.14)
                if k in sit: c.drawRect(r,P(INKS[LET[row[j]]]))
                c.drawRect(r,P(ink,.55,.13)); k+=1
    text(c,'LATE SURRENDER',T('Besley',800,1.7),32.6,TOP+8*CH+3.1,P(ink),'l',.12); text(c,'DOUBLE AFTER SPLIT',T('Besley',800,1.7),32.6,TOP+8*CH+5.2,P(ink),'l',.02)
    sf.flushAndSubmit(); q=a[...,:3].astype(np.float32); yy,xx=np.mgrid[0:H,0:W]; dx=np.minimum(xx,W-1-xx)/px; dy=np.minimum(yy,H-1-yy)/px; cor=np.exp(-np.hypot(dx,dy)/2.6); n1=noise(H,W,px*.8,seed,3); q=q*(1-.16*np.clip(cor*2+.5*n1*cor*2,0,1))[...,None]+np.array([18,16,12])*0; edge=np.exp(-np.minimum(dx,dy)/.5)*np.clip(n1,0,1); q=q*(1-.12*edge[...,None])
    r=np.random.default_rng(seed)
    o=np.ascontiguousarray(np.dstack([np.clip(q,0,255).astype(np.uint8),np.full((H,W),255,np.uint8)])); s2=skia.Surface(o,colorType=skia.kRGBA_8888_ColorType); c=s2.getCanvas()
    for i in range(26): x,y,t,l=r.uniform(0,W),r.uniform(0,H),r.uniform(-.6,.6),r.uniform(3,16)*px*.5; c.drawLine(x,y,x+l*math.cos(t),y+l*math.sin(t),P('#ffffff',float(r.uniform(.1,.3)),1.4))
    s2.flushAndSubmit(); return o[...,:3].copy()
def cutcard(W,H,px=12,seed=4):
    """the red plastic cut card of the house, used for years, blank"""
    h,w=int(H*px),int(W*px); base=np.array([206,38,32],np.float32); q=np.ones((h,w,3),np.float32)*base; q*=(1+.014*noise(h,w,px*14,seed,3)+.018*noise(h,w,px*.5,seed+1,2))[...,None]
    o=np.ascontiguousarray(np.dstack([np.clip(q,0,255).astype(np.uint8),np.full((h,w),255,np.uint8)])); s=skia.Surface(o,colorType=skia.kRGBA_8888_ColorType); c=s.getCanvas(); r=np.random.default_rng(seed)
    for i in range(90):
        x,y,t,l=r.uniform(0,w),r.uniform(0,h),r.normal(.2,.7),r.uniform(1,14)*px*r.uniform(.3,1); p=skia.Path(); p.moveTo(x,y); p.quadTo(x+l*.5*math.cos(t),y+l*.5*math.sin(t)+r.normal(0,6),x+l*math.cos(t),y+l*math.sin(t)); c.drawPath(p,P('#ffd9c8',float(r.uniform(.03,.11)),float(r.uniform(.8,1.6))))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(.35*px,.35*px,w-.7*px,h-.7*px),3.2*px,3.2*px),P('#ffb09a',.35,.35*px)); s.flushAndSubmit(); return o[...,:3].copy()
def words(draw,w,h,px=22,seed=2,worn=.12):
    """print by itself on clear ground, w x h mm, 0,0 its middle"""
    W,H=int(w*px),int(h*px); a,sf,c=canvas(W,H); c.scale(px,px); c.translate(w/2,h/2); draw(c); sf.flushAndSubmit(); a=straight(a); a[...,3]=(a[...,3]*(1-worn*np.clip(.5+noise(H,W,px*.35,seed,3),0,1))).astype(np.uint8); return a
