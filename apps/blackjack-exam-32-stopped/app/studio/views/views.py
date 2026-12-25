"""What the three other views share: the way back, the pocket card, pencils, changing words, and how a piece is taken out of the lit room."""
import sys, os, json, re, math, time; sys.path.insert(0,'/tmp/cards/two/make')
from things import *
from base import *
import things as t, flat, cards, hand as HAND
from world import noise
ROOT='/tmp/cards/two'; APP='TRIALS/looks/exam-32-cards-studio-1-1798143635/user/cards'
CREAM,GOLD=flat.CREAM,flat.GOLDINK
def facts():
    """CHART and the ten odds as the app has them, read, never typed"""
    s=open(APP+'/js/strategy.js').read(); b=re.search(r'CHART = \{(.*?)\};',s,re.S)[1]; ch=dict(re.findall(r"(\w+): '([HSDPRT]{10})'",b)); ups=json.loads(re.search(r'UPS = (\[.*?\])',s)[1]); assert len(ch)==28
    return ch,ups,{int(k):round(v*100) for k,v in json.load(open(APP+'/data/odds.json'))['bust'].items()}
CH,UPS,BUST=facts()
ROWS=[('Hard','no ace, or an ace that has to count 1',['h%d'%i for i in range(17,7,-1)]),('Soft','an ace that still counts 11',['s%d'%i for i in range(20,12,-1)]),('Pairs','two alike',['p1']+['p%d'%i for i in range(10,1,-1)])]
def label(r):
    k,n=r[0],int(r[1:]); return {'h17':'17+','h8':'8 or less','p1':'A,A'}.get(r) or (str(n) if k=='h' else 'A,%d'%(n-11) if k=='s' else '%d,%d'%(n,n))
INK={'H':'#c83f2e','S':'#f7d774','D':'#3571b3','P':'#74bd8c','R':'#9468b0'}; INK['T']=INK['D']; DARK='#1a2142'
try: INK|={{'hit':'H','stand':'S','double':'D','split':'P','surrender':'R'}.get(k.lower(),k):(v if isinstance(v,str) else v.get('colour') or v.get('ink') or list(v.values())[0]) for k,v in json.load(open('/tmp/cards/one/place.json'))['inks'].items()}; INK['T']=INK['D']
except (KeyError,OSError): print('no inks yet')
def inkon(h): r,g,b=[int(h[i:i+2],16)/255 for i in (1,3,5)]; return '#14152b' if .3*r+.59*g+.11*b>.56 else '#fffaf0'
SAY={'H':'H','S':'S','D':'D','T':'Ds','P':'P','R':'Rh'}
def cell(c,q,x,y,w,h,z,gap=.6):
    r=skia.Rect.MakeXYWH(x+gap,y+gap,w-2*gap,h-2*gap); rr=skia.RRect.MakeRectXY(r,1.3,1.3); c.save(); c.clipRRect(rr,True); c.drawRect(r,P(INK[q]))
    if q in 'TR': c.drawPath(poly([(r.right(),r.top()+r.height()*.25),(r.right(),r.bottom()),(r.right()-r.height()*.75,r.bottom())]),P(INK['S' if q=='T' else 'H']))
    c.restore(); c.drawRRect(rr,P('#5a3a20',.28,.35)); f=T('Besley',800,z); text(c,SAY[q],f,x+w/2,y+h/2+z*.355,P(inkon(INK[q])),'m')
def pocket(w,h,L,px):
    """the printed card in points; L: x0 label's right end .. ; returns the picture and every square's place on the card"""
    a,sf,c=canvas(int(w*px),int(h*px),'#fbf5e6'); c.scale(px,px); out={}; I=P(DARK); x0,cw,rh,z=L['x0'],L['cw'],L['rh'],L['z']
    if L.get('title'): text(c,'BASIC STRATEGY',T('Besley',900,L['title']),L['tx'],L['ty'],I,'l',.6); text(c,'six decks, dealer stands on 17, late surrender',T('Besley',500,L['sub'],it=True),w-L['tx'],L['ty'],I,'r')
    y=L['y']; f=T('Besley',900,z*1.12)
    for j,u in enumerate(UPS): text(c,'A' if u==1 else str(u),f,x0+cw*(j+.5),y+L['head']-rh*.22,I,'m')
    text(c,'dealer',T('Besley',600,L['small'],it=True),x0-5,y+L['head']-rh*.24,I,'r'); y+=L['head']
    for n,(name,what,rs) in enumerate(ROWS):
        ft=T('Besley',800,L['small']*1.08); by=y+L['gap']-L['gap']*.27; text(c,name,ft,x0+1,by,I); text(c,what,T('Besley',500,L['small'],it=True),x0+1+width(name,ft)+5,by,P(DARK,.85)); y+=L['gap']
        for r in rs:
            text(c,label(r),T('Besley',800,z*(1 if len(label(r))<6 else .70)),x0-5,y+rh/2+z*.355,I,'r')
            for j,u in enumerate(UPS): cell(c,CH[r][j],x0+j*cw,y,cw,rh,z); out['%s:%d'%(r,u)]=[x0+j*cw,y,cw,rh]
            y+=rh
    L['end']=y; ks=L['key']; f,fi=T('Besley',800,ks),T('Besley',500,ks)
    lines=[[('H','hit'),('S','stand'),('P','split')],[('D','double, else hit'),('T','double, else stand'),('R','surrender, else hit')]]
    if L.get('one'): lines=[lines[0]+lines[1]]
    for i,l in enumerate(lines):
        yy=y+L['keyy']+i*ks*1.42; sq=ks*1.75; W_=sum(sq+3+width(s,fi) for q,s in l)+L['ksp']*(len(l)-1); x=(w-W_)/2 if not L.get('kx') else L['kx']
        for q,s in l: cell(c,q,x,yy-ks*.95,sq,ks*1.25,ks*.86,.2); text(c,s,fi,x+sq+3,yy,I); x+=sq+3+width(s,fi)+L['ksp']
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(3.5,3.5,w-3.5,h-3.5),5,5),P(DARK,.6,.7)); sf.flushAndSubmit()
    q=a[...,:3].astype(np.float32); g=noise(q.shape[0],q.shape[1],px*.7,3,2)[...,None]; b=noise(q.shape[0],q.shape[1],px*60,4,2)[...,None]; return np.clip(q*(1+.012*g+.018*b),0,255).astype(np.uint8),out
class Words:
    """draws in points on the cloth: sizes are what the screen shows"""
    def __init__(s,E): s.E=E
    def __call__(s,c,w,size,x,y,weight=600,col=CREAM,al='l',track=0,it=False,a=1.):
        X,V=s.E.at(x,y); X1,_=s.E.at(x+1,y); k=X1-X; text(c,w,T('Besley',weight,size*k,it=it),X,-V,P(col,a),al,track*k)
def wrap(s,f,w):
    o=[]; l=''
    for q in s.split():
        if l and width(l+' '+q,f)>w: o.append(l); l=q
        else: l=(l+' '+q).strip()
    return o+[l]
def back(E,x=56,y=28,w=100,h=43,turn=1.2,z=0,ink='#34323c'):
    """the way back: one more of the table's plaques, charcoal, its letters cut in; x,y its middle in points"""
    s=1/(E.at(x+1,y)[0]-E.at(x,y)[0]); k=47/(w/s); px=24; w1,h1=47,47*h/w; W,H=int(w1*px),int(h1*px); base_=np.clip(flat.pearl(H,W,ink,21),0,255).astype(np.uint8); im=np.ascontiguousarray(np.dstack([base_,np.full((H,W),255,np.uint8)])); sf=skia.Surface(im,colorType=skia.kRGBA_8888_ColorType); a,sa,ca=canvas(W,H); u=w1/100; I=P('#fdf3da'); f=T('Besley',800,12.6*u)
    for c in (sf.getCanvas(),ca):
        c.save(); c.scale(px,px); e=1.75; c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(e,e,w1-e,h1-e),2.2,2.2),P('#fdf3da',1,.42)); text(c,'Back to',f,29*u,h1/2-2.2*u,I); text(c,'the table',f,29*u,h1/2+11.8*u,I)
        p=skia.Path(); p.moveTo(23*u,h1/2+.2*u); p.lineTo(12.5*u,h1/2+.2*u); c.drawPath(p,P('#fdf3da',1,2.1*u,cap=True)); c.drawPath(poly([(9.6*u,h1/2+.2*u),(16*u,h1/2-4.6*u),(16*u,h1/2+5*u)]),I); c.restore()
    sf.flushAndSubmit(); sa.flushAndSubmit(); cut=a[...,3].astype(np.float32)/255
    m=t.mat('plaqueBack',tex=t.img('plaqueBack',im[...,:3].copy()),rough=.42,spec=.4,coat=.18,bump=(t.img('plaqueBackh',1-cut*.85,True),.35)); b=tablet(m,t.mat('plaqueBacks',ink,rough=.4,coat=.2),w1,h1,*E.at(x,y),turn,1/k); b[0]['plaque']=1; return b
def ivory(h,w,seed):
    u,v=noise(h,w,h*.9,seed,2),noise(h,w,h*.8,seed+1,2); q=.5+.5*np.sin(1.6*u+1.8*v+np.linspace(0,4,w)[None]); q=.35+.4*q+.2*noise(h,w,(h*.5,h*.05),seed+3,2)
    A,B=np.array([232,225,210],np.float32),np.array([255,250,240],np.float32); return np.clip(A+(B-A)*np.clip(q,0,1)[...,None],0,255).astype(np.uint8)
def tablet(m,s,w,h,x,y,turn,scale=1.,T_=4.2,z=0):
    """the colleague's plaque: cast, bevelled"""
    o=rounded(w,h,3.6); N=len(o); ins=lambda d:[(px_*(1-2*d/w),py*(1-2*d/h)) for px_,py in o]
    V=[(a,b,T_) for a,b in ins(1.5)]+[(a,b,T_-.06) for a,b in ins(1.38)]+[(a,b,T_-1.2) for a,b in ins(.14)]+[(a,b,T_-1.5) for a,b in o]+[(a,b,.6) for a,b in o]+[(a,b,0) for a,b in ins(.6)]
    F=[tuple(range(N))]+[(j*N+i,(j+1)*N+i,(j+1)*N+(i+1)%N,j*N+(i+1)%N) for j in range(5) for i in range(N)]; uv=[[(V[q][0]/w+.5,V[q][1]/h+.5) for q in f] for f in F]
    b=t.body('plaqueBack',V,F,[m,s],uv,[0]+[1]*5*N,smooth=True,at=(x,y,z),turn=turn); b.data.polygons[0].use_smooth=False; b.scale=(scale,)*3; return [b]
def pencil(x,v,turn,length=92,colour='#7d1f2b',lead='#2b2a30',z=0,r=3.6,ends=1):
    """a short pencil, six-sided, its cone cut by the sharpener; it lies on one flat side, point at -x"""
    N=216; xs=[0,.6]+[1.2+i*.14 for i in range(160)]+[length-.5,length]; V=[];F=[];wh=[]; tan=math.tan(math.radians(11.2))
    for i,q in enumerate(xs):
        for a in range(N):
            th=2*math.pi*a/N; d=(th%(math.pi/3))-math.pi/6; hexr=min(r*math.cos(math.pi/6)/math.cos(d),r*.975); R_=min(hexr,.28+q*tan) if q<length-.3 else hexr*.93; V.append((q,R_*math.sin(th),R_*math.cos(th)+r*math.cos(math.pi/6)))
    for i in range(len(xs)-1):
        for a in range(N):
            F.append((i*N+a,i*N+(a+1)%N,(i+1)*N+(a+1)%N,(i+1)*N+a)); th=2*math.pi*(a+.5)/N; d=(th%(math.pi/3))-math.pi/6; q=(xs[i]+xs[i+1])/2; k=.28+q*tan; wh.append(0 if k>=min(r*math.cos(math.pi/6)/math.cos(d),r*.975) else 2 if k<1.15 else 1)
    F+=[tuple(range(N))[::-1],tuple((len(xs)-1)*N+a for a in range(N))]; wh+=[2,1]
    ms=[t.mat('lacquer'+colour,colour,rough=.22,coat=.7),t.mat('cedar','#c99a68',rough=.75,noise=(.6,.05)),t.mat('lead'+lead,lead,rough=.45)]
    o=t.body('pencil',V,F,ms,None,wh,at=(x,v,z),turn=turn); return [o]
def decal(name,s,size,x,v,z,col=CREAM,weight=800,a=1.,turn=0):
    """a word printed on something that is not cloth: only its ink is there; x,v its left end on the base line, mm"""
    px=18; f=T('Besley',weight,size); w=width(s,f)+2; h=size*1.3; ar,sf,c=canvas(int(w*px),int(h*px)); c.scale(px,px); text(c,s,f,1,h*.77,P(col)); sf.flushAndSubmit(); ar=straight(ar); ar[...,:3]=[int(col[i:i+2],16) for i in (1,3,5)]
    n='decal'+name+s; i=t.img(n,ar); m=t.mat(n,tex=i,rough=.6)
    if not any(q.type=='BSDF_TRANSPARENT' for q in m.node_tree.nodes):
        nt=m.node_tree; tx=[q for q in nt.nodes if q.type=='TEX_IMAGE'][0]; nt.links.new(tx.outputs['Alpha'],nt.nodes['Principled BSDF'].inputs['Alpha'])
    ob=t.body(n,[(-1,-h*.23,0),(w-1,-h*.23,0),(w-1,h*.77,0),(-1,h*.77,0)],[(0,1,2,3)],m,[[(0,0),(1,0),(1,1),(0,1)]],at=(x,v,z),turn=turn); ob.visible_shadow=False; return [ob]
def light(k=1.,x=0,v=0,far=1.,warm=1.):
    """the lamp up on the left, the cool room behind, as over the first picture; k: how large this view is against it"""
    t.lamp(x-40*k,v+92*k,300*k*far,110*k,110*k,5900*k*k*far*far*warm,colour=(1,.79,.53),aim=(x,v+12*k),spread=150); t.lamp(x+60*k,v-700*k,700*k,600*k,400*k,640*k*k,colour=(.74,.83,1),aim=(x,v)); t.air('#7f7a86',.6)
REG={}
def reg(name,state,obs): REG.setdefault(name,{})[state]=obs; return obs
PREV={'ten':'The strategy card','signals':'The dealer’s ten cards'}; NEXT={'card':'The dealer’s ten cards','ten':'Say it with your hand'}
flat.CHIP|={901:('#c02a30','#f3ead8','#22408c'),902:('#efe6d2','#efe6d2','#b0452f'),903:('#17694a','#f3e6c6','#e07b28')}
_c0=flat.chip
def _plain(v,n=1024):
    if v<900: return _c0(v,n)
    a,sf,c=canvas(n,n+n//8,flat.CHIP[v][0]); sf.flushAndSubmit(); q=a[...,:3].astype(np.float32); g=noise(n+n//8,n,5,v,2)[...,None]; b=noise(n+n//8,n,60,v+1,2)[...,None]; return np.clip(q*(1+.07*g+.07*b),0,255).astype(np.uint8)
flat.chip=_plain
