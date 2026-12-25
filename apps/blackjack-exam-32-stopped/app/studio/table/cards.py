"""card(rank, suit, w): one playing card, flat, w pixels wide, RGBA, as a casino deck prints it: poker size 63.5 x 88.9 mm, large
index, pips clear of it. The courts are the true English pattern after Dmitry Fomin (Commons, CC0), set in this deck's inks.
card('back') the back, card('cut') the coloured cut card, blank.  python3 make/cards.py writes pieces/cards/*.png"""
import os, cv2
from base import *
W,H,R=63.5,88.9,3.5
RED,BLACK,BLUE,GOLD,PAPER='#c5161d','#15131a','#1c3b87','#f0b323','#fcf9f1'
CUT='#d8231f'
N={'S':'spades','H':'hearts','D':'diamonds','C':'clubs'}; K={'K':'king','Q':'queen','J':'jack'}
rgb=lambda h:np.array([int(h[i:i+2],16) for i in (1,3,5)],float)
_c={}
def _inks(k,s):
    """the printed sheet as numbers: 0 paper 1 black 2 red 3 blue 4 yellow"""
    if (k,s) not in _c:
        a=cv2.imread(f'{HERE}/ref/cards/{K[k]}_{N[s]}.png',cv2.IMREAD_UNCHANGED); a=cv2.resize(a,(1920,2880),interpolation=cv2.INTER_CUBIC)
        al=a[...,3:]/255.; q=a[...,2::-1]*al+255*(1-al)
        pal=np.array([[255,255,255],[0,0,0],[255,85,85],[80,80,176],[255,255,85]],float)
        _c[k,s]=np.argmin(((q[...,None,:]-pal)**2).sum(-1),-1).astype(np.uint8)
    return _c[k,s]
_p={}
def pip_mask(s):
    """the suit sign itself, cut out of the king of that suit"""
    if s not in _p:
        l=_inks('K',s)[190:760,300:680]; m=(l==(2 if s in 'HD' else 1)).astype(np.uint8); n,lab,st,_=cv2.connectedComponentsWithStats(m)
        mid=[(np.hypot(st[i][0]+st[i][2]/2-180,st[i][1]+st[i][3]/2-280),i) for i in range(1,n) if st[i][4]>20000]; i=min(mid)[1]
        x,y,w,h,_=st[i]; m=(lab[y:y+h,x:x+w]==i).astype(np.uint8)*255; _p[s]=m
    return _p[s]
def pip(c,s,x,y,h,flip=False,col=None,sy=1.):
    m=pip_mask(s); a=np.zeros(m.shape+(4,),np.uint8); v=rgb(col or (RED if s in 'HD' else BLACK)); a[...,:3]=(v*(m[...,None]/255.)).astype(np.uint8); a[...,3]=m
    w=h*m.shape[1]/m.shape[0]*sy
    c.save(); c.translate(x,y); c.rotate(180 if flip else 0)
    c.drawImageRect(image(a),skia.Rect.MakeXYWH(-w/2,-h/2,w,h),skia.SamplingOptions(skia.FilterMode.kLinear,skia.MipmapMode.kLinear)); c.restore()
_im={}
def court(c,k,s,w):
    key=(k,s)
    if key not in _im:
        l=_inks(k,s).copy(); u=1920/360
        for _ in range(2):
            l[:int(137*u),:int(46.5*u)]=0; l=l[::-1,::-1]
        pal=np.array([rgb(PAPER),rgb(BLACK),rgb(RED),rgb(BLUE),rgb(GOLD)]).astype(np.uint8)
        q=pal[l]; a=np.dstack([q,np.full(l.shape,255,np.uint8)]); x0,x1,y0,y1=[int(v*u) for v in (28.6,331.4,28.6,511.4)]; _im[key]=a[y0:y1,x0:x1]
    a=_im[key]; fw=41.6; fh=fw*a.shape[0]/a.shape[1]*.985; r=skia.Rect.MakeXYWH(-fw/2,-fh/2,fw,fh)
    c.drawImageRect(image(a),r,skia.SamplingOptions(skia.FilterMode.kLinear,skia.MipmapMode.kLinear))
    for t in (0,180):   # the frame closed where the small index of the model stood
        c.save(); c.rotate(t); c.drawLine(-fw/2+.17,-fh/2+.1,-fw/2+.17,-fh/2+16,P(BLUE,1,.34)); c.drawLine(-fw/2,-fh/2+.17,-fw/2+6,-fh/2+.17,P(BLUE,1,.34)); c.restore()
Y=31.2
SPOT={1:[(0,0)],2:[(0,-Y),(0,Y)],3:[(0,-Y),(0,0),(0,Y)]}
X=12.4; two=lambda *ys:[(x,y) for y in ys for x in (-X,X)]
SPOT|={4:two(-Y,Y),5:two(-Y,Y)+[(0,0)],6:two(-Y,0,Y),7:two(-Y,0,Y)+[(0,-Y/2)],8:two(-Y,0,Y)+[(0,-Y/2),(0,Y/2)],9:two(-Y,-Y/3,Y/3,Y)+[(0,0)],10:two(-Y,-Y/3,Y/3,Y)+[(0,-Y*2/3),(0,Y*2/3)]}
def index(c,k,s):
    f=T('Besley',700,19.5,sx=.8); k={'T':'10'}.get(k,k); col=RED if s in 'HD' else BLACK
    for t in (0,180):
        c.save(); c.rotate(t); c.translate(-W/2+6.9,-H/2+17.2)
        if k=='10':
            f=T('Besley',700,19.5,sx=.62); text(c,'1',f,-2.75,0,P(col),'m'); text(c,'0',T('Besley',700,19.5,sx=.6),2.3,0,P(col),'m')
        else:
            q=width(k,f); 
            if q>10.4: f.setScaleX(.8*10.4/q)
            text(c,k,f,0,-(2.2 if k in 'QJ' else 0)*(k=='Q')*.6,P(col),'m')
        pip(c,s,0,8.6,10.2); c.restore()
def face(c,k,s):
    if k in K: court(c,k,s,0)
    elif k=='A' and s=='S':
        pip(c,s,0,0,45); pip(c,s,0,-.6,33,col=PAPER); pip(c,s,0,-.6,31.6); 
        for i in range(24):
            a=i*math.pi/12; c.drawCircle(4.6*math.cos(a)*1.02,-2.4+4.6*math.sin(a),.42,P(PAPER))
        c.drawCircle(0,-2.4,3.3,P(PAPER,1,.4)); pip(c,'D',0,-2.4,4.3,col=PAPER)
    else:
        n={'A':1,'T':10}.get(k) or int(k)
        for x,y in SPOT[n]: pip(c,s,x,y,21 if n==1 else 13.4 if n<9 else 12.9,flip=y>.1)
    index(c,k,s)
def back(c):
    x,y=W/2-4.4,H/2-4.4; r=skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-x,-y,x,y),1.6,1.6); c.save(); c.clipRRect(r,True); c.drawColor(C(BLUE)); g=(2*x)/16
    for i in range(-40,41):
        for d in (-1,1): c.drawLine(i*g-d*60,-60*1.18,i*g+d*60,60*1.18,P(PAPER,1,.62))
    for i in range(-20,21):
        for j in range(-24,25):
            if (i+j)%2==0: c.drawCircle(i*g/2,j*g*1.18/2,.36,P(PAPER))
    c.restore(); c.drawRRect(r,P(BLUE,1,1.1)); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-x+1.5,-y+1.5,x-1.5,y-1.5),1,1),P(PAPER,1,.7)); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-x+.9,-y+.9,x-.9,y-.9),1.2,1.2),P(BLUE,1,.7))
    c.drawCircle(0,0,11.4,P(PAPER)); c.drawCircle(0,0,10.6,P(BLUE)); c.drawCircle(0,0,9.7,P(PAPER,1,.4))
    for i in range(32):
        a=i*math.pi/16; c.drawLine(7.6*math.cos(a),7.6*math.sin(a),9.2*math.cos(a),9.2*math.sin(a),P(PAPER,1,.5))
    for i,s in enumerate('SHCD'):
        c.save(); c.rotate(i*90); pip(c,s,0,-4,5.4,col=PAPER); c.restore()
def card(k,s='',w=420,edge=True):
    ss=2; q=w*ss; h=int(round(w*H/W)); a,sf,c=canvas(q,h*ss); z=q/W; c.scale(z,z); c.translate(W/2,H/2)
    o=skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-W/2+.06,-H/2+.06,W-.12,H-.12),R,R); c.clipRRect(o,True); c.drawColor(C(CUT if k=='cut' else PAPER))
    if k=='back': back(c)
    elif k!='cut': face(c,k,s)
    if edge: c.drawRRect(o,P('#7a6a58' if k!='cut' else '#5c0a0a',.28,.5))
    sf.flushAndSubmit(); b=cv2.resize(a,(w,h),interpolation=cv2.INTER_AREA)
    return straight(b)
ALL=[r+s for s in 'SHDC' for r in 'A23456789TJQK']
if __name__=='__main__':
    d=HERE+'/pieces/cards'; os.makedirs(d,exist_ok=True)
    for n in ALL: cv2.imwrite(f'{d}/{n}.png',card(n[0],n[1])[...,[2,1,0,3]])
    for n in ('back','cut'): cv2.imwrite(f'{d}/{n}.png',card(n)[...,[2,1,0,3]])
    sh=np.full((4*200+50,13*140+20,3),(120,70,30),np.uint8)
    for i,n in enumerate(ALL):
        m=cv2.resize(cv2.imread(f'{d}/{n}.png',-1),(130,182),interpolation=cv2.INTER_AREA); y,x=20+(i//13)*200,10+(i%13)*140; A=m[...,3:]/255.; sh[y:y+182,x:x+130]=sh[y:y+182,x:x+130]*(1-A)+m[...,:3]*A
    cv2.imwrite(HERE+'/try/deck.png',sh)
    big=[cv2.imread(f'{d}/{n}.png',-1) for n in ('JD','TC','6S','AS','back')]; o=np.full((608,5*440+20,3),(120,70,30),np.uint8)
    for i,m in enumerate(big): A=m[...,3:]/255.; o[10:598,10+i*440:430+i*440]=o[10:598,10+i*440:430+i*440]*(1-A)+m[...,:3]*A
    cv2.imwrite(HERE+'/try/big.png',cv2.resize(o,None,fx=.8,fy=.8,interpolation=cv2.INTER_AREA))
