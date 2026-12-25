"""Which are worth it? the sea she wants to live by, dug into the beach along its true coast and filled by the tide. python3 all.py [phone|desk] [day|night] [px] [out/]"""
from ground import *
from layout import grow, FORM, WO
import json
J=lambda w:('Josefin Sans',w); FL=('#d9b288','#8fb3ae','#2f6f98','#fff0d4')
def crown(b,x,y,state,seed=5,r=18.5):
    """the six groups: what stands or lies there tells them apart"""
    q=random.Random(seed)
    if state=='worth':
        m=b.mask([[lobed(x,y,r,seed,7,.13,off=-1.5)]]); b.cover(m*.9,'leaf')
        b.groove([lobed(x,y,r,seed,7,.13),lobed(x,y,r,seed,7,.13,off=-3.0)],1.05,2.2); A,B,_=limbs(x,y,x,y,r-4,seed,6,deep=2); b.groove(A,1.25,2.4); b.groove(B,.8,1.6)
        P=[p[-1] for p in B][::1]
        for px_,py_ in P: b.tree([(px_,py_,3.0*q.uniform(.85,1.25),'lav')],.7,int(px_*7)%90)
        b.tree([(x,y,2.0,'lav')],.8,3)
        if b.night: b.lights.append((x,y,15,1.15))                             # before dawn a small light burns in each that is worth it
    elif state=='perhaps': b.groove([lobed(x,y,r*.86,seed,7,.14)],1.35,2.5); b.groove([oval(x,y,1.0,1.0)],1.3,2.2)
    elif state=='leave':                                                       # a sawn stump with a firm rim
        b.groove([oval(x,y,7.6,7.2)],1.9,3.0,berm=.55); R=np.hypot(b.X-x,(b.Y-y)*1.05); b.solid(np.where(R<4.4,2.2,0).astype(np.float32),'board')
        def f(S):
            c='#6b3f3c' if not b.night else '#14163a'; S.line(oval(x,y,4.3,4.1),1.1,c,closed=True); S.line(oval(x+.3,y,2.0,1.9),.8,c,closed=True)
        b.over.append(f)
    elif state in('sent','talks'):
        b.groove([lobed(x,y,r*.86,seed,7,.14)],1.35,2.5); hh=25 if state=='talks' else 22; d,k=(-b.sun[0],-b.sun[1]),1.0; b.shade(withy_shape(x,y,hh,seed,d,k),.3,.95); stick(b,x,y,hh,seed,state=='talks')
    elif state=='over':                                                        # the sea has been in it: wet sand, a broken ring, foam that stayed
        R=np.hypot(b.X-x,b.Y-y)+1.4*b.n(9,31); b.cover(smooth(r*.93,r*.80,R)*.85,'wet'); b.g-=.7*smooth(r*.92,r*.78,R)
        for a0,a1 in ((14,122),(150,236),(262,342)): b.groove([lobed(x,y,r*.84,seed,7,.10,a0,a1)],2.3,2.2,berm=.3)
        def f(S):
            c='#fffaf0' if not b.night else '#b9c4e6'; q=random.Random(4); L=[]
            for a,d in ((150,.30),(205,.42),(262,.36),(20,.40),(85,.30)):
                cx,cy=x+math.cos(math.radians(a))*r*d,y+math.sin(math.radians(a))*r*d; w=q.uniform(2.6,4.4); L.append((oval(cx,cy,w,w*.72,turn=q.uniform(0,90)),q.uniform(1.0,1.6),c))
            L.append(([(x-r*.62,y+r*.15),(x-r*.40,y+r*.52),(x,y+r*.62),(x+r*.42,y+r*.45)],2.0,c,.8)); L.append(([(x-r*.05,y-r*.60),(x+r*.36,y-r*.48),(x+r*.58,y-r*.12)],1.7,c,.7)); 
            for l in L: S.line(l[0],l[1],l[2],closed=len(l)==3,**({'end':l[3]} if len(l)>3 else {}))
        b.over.append(f)
RAMP['lav']=['#4a1f6a','#8a2f8f','#c84a9c','#ea86b8','#ffd0dc']; RAMP['leaf']=['#28527a','#4f8a6c','#9cbc58','#cfd970','#f2efa6']
def stick(b,x,y,h,seed,flag):
    def f(S):
        n=b.night; e=(x+h*.22,y-h*.92); r=random.Random(seed); c='#f3e6d6' if not n else '#d9d4e0'; w='#7a3a3a' if not n else '#4a3a58'
        S.line([(x,y),e],3.0,'#3a2740' if not n else '#14163a',end=1.6); S.line([(x,y),e],1.9,c,end=.9)
        for i in range(4): u=.12+i*.17; S.line([(x+h*.22*u-.9,y-h*.92*u),(x+h*.22*u+.5,y-h*.92*u-.3)],.7,'#2a2342')
        for i in range(9): u=.5+i*.055; sd=(-1)**i; p=(x+h*.22*u,y-h*.92*u); S.line([p,(p[0]+sd*h*.16,p[1]-h*.13),(p[0]+sd*h*.21,p[1]-h*.29)],.8,w,end=.4)
        if flag:
            p=(x+h*.10,y-h*.46); q=[p,(p[0]+6,p[1]-3.5),(p[0]+12,p[1]+.5),(p[0]+19,p[1]-3)]; S.area(ribbon(np.float32(curve(q,6)),4.6,2.6),'#cf3a2c' if not n else '#e0644a',edge=.7,rough=.03); S.line([(a,c_-1.1) for a,c_ in q],.8,'#f39a7a' if not n else '#f7a080')
    b.over.append(f)
def scene(form='phone',px=1,night=False,crowns=True,words=True):
    desk=form=='desk'; w,h=FORM[form]['w'],FORM[form]['h']; P,sd,riv,la,hi=grow(form); lamp=(1008,704) if desk else (364,764)
    ex=0 if desk else 400; b=Ground(w,h+ex,px,seed=7,night=night,lamp=(*lamp,34,250 if desk else 120) if night else None,tan=.42,period=400,base=h)
    def z(a): a=cv2.resize(a,(b.W,h*b.k),interpolation=cv2.INTER_CUBIC) if a.shape!=(h*b.k,b.W) else a; return np.pad(a,((0,ex*b.k),(0,0)),mode='edge')
    d,riv,la,hi=z(sd),z(riv),z(la),z(hi)
    if desk: c=26*b.k; d[:,:c]=cv2.GaussianBlur(np.repeat(d[:,c:c+1],8,1),(0,0),9*b.k)[:,:1]*np.linspace(1,0,c)[None]+d[:,c:c+1]*np.linspace(0,1,c)[None]; riv[:,:c]=0; la[:,:c]=la[:,c:c+1]
    for x,y,ax,ay in P.values():                                                # each crown stands dry
        R=np.hypot(b.X-x,b.Y-y)-(22 if not desk else 24)+1.6*b.n(16,81); d=np.minimum(d,R+0)
    ed=None
    if not desk: d=np.minimum(d,(818+7*np.sin(b.X/38)+6*b.n(50,85))-b.Y)                        # and here
    d=np.minimum(d,(b.Y-(146+5*np.sin(b.X/47)+5*b.n(60,82))) if not desk else ((985+22*np.sin(b.Y/90)+10*b.n(90,82))-b.X))      # here she stopped digging
    d=cv2.GaussianBlur(d+.5*b.n(9,83),(0,0),.45*b.k); wat=np.maximum(d,la-1.); b.film=FL; b.far=60; b.surf=1.
    dig=smooth(0,14,-((146+5*np.sin(b.X/47)+5*b.n(60,82))-b.Y)) if not desk else smooth(0,18,(985+22*np.sin(b.Y/90)+10*b.n(90,82))-b.X)
    land_end=smooth(842,790,b.Y) if not desk else 1; dig=dig*land_end; rv=cv2.GaussianBlur(riv,(0,0),.35*b.k)*(d<0)*dig; near=np.min([np.hypot(b.X-x,b.Y-y) for x,y,_,_ in P.values()],0); rv*=smooth(20,24,near)
    b.d=np.maximum(wat,(rv-.42)*3.); b.cover(np.ones((b.H,b.W)),'sand')
    wet=smooth(-9,-1,d+2.5*b.n(14,84)); b.cover(wet*.85,'wet')
    land=smooth(0,7,-d)*dig; b.g+=-5.5*smooth(-3.2,3.0,d)+1.0*np.exp(-((d+4.6)/2.0)**2)-1.6*np.clip(rv*1.5,0,1)
    m=smooth(120,1500,hi)*land*smooth(19,26,near); b.g+=m*(7+2.2*b.n(12,86)+.8*b.n(5,87)); b.g+=.22*b.n(3.2,88)*land
    b.cover(np.clip(m*1.1-.45,0,.42),'snow')
    for j,(x,y,ax,ay) in P.items():                                             # led off its town: a raked line to the true spot
        D=math.hypot(x-ax,y-ay)
        if D>25: u=((ax-x)/D,(ay-y)/D); s0=20; b.groove([[(x+u[0]*s0,y+u[1]*s0),(ax,ay)]],1.0,2.0); b.groove([oval(ax,ay,1.2,1.2)],1.5,2.6)
    if not desk:
        F_=smooth(812,840,b.Y); b.F=F_; b.g=b.g*(1-F_)+F_*(.45*np.sin(((b.Y-h)/400*44*2*np.pi)+2.2*b.wrap(60,1)+1.2*b.wrap(20,2))*np.clip(.30+.5*b.wrap(70,3),0,.8)+.22*b.wrap(5,4)); b.covers.append((F_,'sand')); b.pale=F_*.16; b.words_on=True; b.dim=(772,819); b.dimall=True
    lantern(b,*lamp)
    if desk:
        b.tan=.66; nora(b,(1062,806),(-.9,-.42),1.05); b.tan=.42; tracks(b,[(1430,700),(1330,745),(1240,772),(1140,800)]); 
        GE=((300,330,96,-28,.0),(352,300,90,-34,.7),(372,368,92,-25,-.6)); F=((rule,(1128,858,-12,1.2)),(flask,(984,872,-28,1.1)))
    else: GE=((88,268,70,-34,.0),(128,236,66,-40,.8)); F=((rule,(296,792,-14,1.25)),(flask,(120,792,-24,1.1))); tracks(b,[(150,822),(190,812),(236,806),(262,808)])
    b.words=[]
    if crowns:
        st=lambda j:{'worth':'worth','perhaps':'perhaps','leave':'leave'}.get(WO[j]['group']) or STATE[j]
        for i,(j,(x,y,ax,ay)) in enumerate(P.items()): crown(b,x,y,st(j),5,18.5*(1.08 if desk else 1))
    for g in GE: not night and b.shade(goose(*g),1.0,.62)
    for f,a in F: f(b,None,*a)
    CI='#3d2350' if not night else '#ffe3a8'; t,l=('Ten are worth it','A withy marks what is on its way.')
    if words:
        if desk: b.carve(t,J(700),50,1040,214,align='left',d=3.2)
        else: b.carve(t,J(700),43,195,92,d=3.2)
    S=b.print_(); lantern_top(S,*lamp,night)
    for f,a in F: f(b,Dim(S,b,a[0],a[1]) if night else S,*a)
    if words:
        if desk: S.words(t,J(700),50,1040,214,CI); S.words(l,J(600),19,1040,246,CI)
        else: S.words(t,J(700),43,195,92,CI,'middle'); S.words(l,J(600),17,195,120,CI,'middle')
    S.touched=np.abs(S.C-b.c0).max(-1); return b,S,P
class Dim:
    """by night a thing takes the light of its place"""
    def __init__(d,S,b,x,y): d.S=S; d.I=float(b.I[int(min(b.h-1,y)*b.k),int(min(b.w-1,x)*b.k)])
    def c(d,c): return dusky(np.dstack([rgb(c).reshape(1,1,3),np.ones((1,1,1))]).astype(np.float32),d.I)[0,0,:3]
    def area(d,sh,c,**k): k.pop('edge_colour',0); d.S.area(sh,d.c(c),**k)
    def line(d,p,w,c,**k): d.S.line(p,w,d.c(c),**k)
    def strokes(d,L): d.S.strokes([(q[0],q[1],d.c(q[2]),*q[3:]) for q in L])
_JB=json.load(open('TRIALS/looks/exam-34-jobs-studio-1-1798149787/user/jobs/data/jobs.json'))['jobs']
STATE={j:{'applied':'sent','interview':'talks','rejected':'over','missed':'over'}.get(q['state'],'perhaps') for j,q in zip(WO,_JB)}
STATES=('worth','perhaps','leave','sent','talks','over')
def cut(state,px=3,night=False,w=60,at=(30,33),r=18.5):
    """one crown on clear ground, w x w points"""
    out=[]
    for full in (1,0):
        b=Ground(w,w,px,seed=7,night=night,tan=.42); b.cover(np.ones((b.H,b.W)),'sand')
        if full: crown(b,*at,state,5,r); o=b.over
        c=b.paint_(); out.append(c if b.k==px else cv2.resize(c,(w*px,w*px),interpolation=cv2.INTER_AREA))
    q=lifted(*out,soft=.02); q[...,3]*=np.clip(1+.16*noise(w*px,w*px,.8*px,5),0,1.1)*smooth(w/2,w/2-4,np.hypot(*(np.mgrid[0:w*px,0:w*px]/px-w/2)))       # painted, then a little tooth; nothing at the rim
    q[...,3]=np.clip(q[...,3],0,1)
    if not o: return q
    b.night=night; z=crayon.Sheet(w,w,px=px,seed=3,inks=INKN if night else INKG,light=(1,-.1)).piece(lambda t:[f(t) for f in o],w,w); A=z[...,3:]+q[...,3:]*(1-z[...,3:])
    return np.dstack([(z[...,:3]*z[...,3:]+q[...,:3]*q[...,3:]*(1-z[...,3:]))/np.maximum(A,1e-3),A]).astype(np.float32)
def chosen(px,night,w=60,at=(30,33)):
    """a warm ring laid round the one that is touched"""
    def f(t):
        q=lobed(*at,24.4,5,7,.10); t.line(q,8 if night else 5.5,'#ffd06a' if night else '#ffe9b0',closed=True); t.line(q,3.0,'#fff0b8' if night else '#f5a623',closed=True)
        if not night: t.line(lobed(at[0]-1.6,at[1]+.8,25.4,5,7,.10),1.2,'#7a4a3c',closed=True)
    return crayon.Sheet(w,w,px=px,seed=3,inks=INKN if night else INKG,light=(1,-.1)).piece(f,w,w)
def full(piece,w,h,px,x,y,at=(30,33)):
    q=np.uint8(np.clip(piece,0,1)*255+.5); c=np.zeros((h*px,w*px,4),np.uint8); a,b_=int(round((x-at[0])*px)),int(round((y-at[1])*px)); c[b_:b_+q.shape[0],a:a+q.shape[1]]=q; return c
def spots(to='/tmp/nora/views/all/spots.json'):
    R={}
    for form in FORM:
        P,*_=grow(form); R[form]={}; Q=np.float64([v[:2] for v in P.values()])
        for j,(x,y,ax,ay) in P.items():                                         # the side with most room for a word
            best=[]
            for sd,(dx,dy) in dict(r=(1,0),l=(-1,0),b=(0,1),t=(0,-1)).items():
                c=np.float64([x+dx*50,y+dy*30]); free=min(60,np.abs((Q-c)/[1.6,1.]).max(1)[np.abs(Q-[x,y]).sum(1)>1].min()); lim=(form=='phone' and ((dx>0 and x>300) or (dx<0 and x<92))); best.append((free-(99 if lim else 0),sd))
            R[form][j]=[x,y,max(best)[1]]
    os.makedirs(os.path.dirname(to),exist_ok=True); json.dump(R,open(to,'w'),indent=1); return R
def everything(out,forms=('phone','desk'),nights=(False,True),pxs=dict(phone=3,desk=2),parts=('whole','ground','pieces')):
    sv=lambda a,p:(os.makedirs(os.path.dirname(p),exist_ok=True),Image.fromarray(a).save(p,compress_level=4)); spots(out+'/spots.json'); fact={}
    for form in forms:
        w,h=FORM[form]['w'],FORM[form]['h']; px=pxs[form]
        for ni in nights:
            sf='-night' if ni else ''
            for part in [p for p in parts if p!='pieces']:
                b,S,P=scene(form,px,ni,part=='whole',part=='whole'); im=S.pull(); c=b.plain; k_=.5 if ni else .3; im=np.where((S.touched<.02)[...,None],im*(1-k_)+c*k_,im)
                if form=='phone': F=cv2.resize(b.F,(im.shape[1],im.shape[0]),interpolation=cv2.INTER_AREA)[...,None]; im=im*(1-.6*F)+cv2.GaussianBlur(im,(0,0),1.6*px)*.6*F
                im=np.uint8(np.clip(im,0,1)*255+.5); H=h*px; sv(im[:H],f'{out}/{"ground/" if part=="ground" else ""}{form}{sf}.png')
                if form=='phone' and part=='ground':
                    n=24*px; ft=im[H:H+400*px].copy(); a=np.linspace(0,1,n)[:,None,None]; ft[-n:]=np.uint8(ft[-n:]*(1-a)+im[H-n:H]*a); Image.fromarray(ft).save(f'{out}/foot{sf}.webp',quality=84,method=6); Image.fromarray(ft).save(f'{out}/foot{sf}.png'); fact['foot'+sf]='#%02x%02x%02x'%tuple(int(v) for v in np.median(ft.reshape(-1,3),0))
            if 'pieces' in parts:
                for st in STATES+('chosen',):
                    r=18.5*(1.08 if form=='desk' else 1); q=chosen(px,ni) if st=='chosen' else cut(st,px,ni,r=r); x,y=w/2 if form=='phone' else 470,h/2; sv(full(q,w,h,px,x,y),f'{out}/pieces/{form}{sf}/{"chosen.on" if st=="chosen" else "crown."+st}.png')
                    if form=='phone': sv(np.uint8(np.clip(q,0,1)*255+.5),f'{out}/small/{st}{sf}.png')
    if fact: json.dump(fact,open(out+'/foot.json','w'))
    json.dump({'keep':{'phone':[50,760],'desk':[60,820]},'crown':{'says':'one saved job','over':1,'first':None,'centre':{'phone':[195,422],'desk':[470,450]},'copies':'spots.json'},'chosen':{'says':'the one that is touched','over':2,'first':None,'centre':{'phone':[195,422],'desk':[470,450]}},
      'words':{'title':{'phone':[24,54,342,46],'desk':[1040,170,350,56],'font':'Josefin Sans','weight':700,'size':43,'colour':'#3d2350','night':'#ffe3a8','align':'center'},'line':{'phone':[24,104,342,22],'desk':[1040,230,350,24],'font':'Josefin Sans','weight':600,'size':17,'colour':'#3d2350','night':'#ffe3a8','align':'center'}}},open(out+'/pieces/pieces.json','w'),indent=1)
if __name__=='__main__':
    a=sys.argv[1:]; px=[int(x) for x in a if x.isdigit()]; out=([x for x in a if '/' in x] or ['/tmp/nora/views/all'])[0]
    everything(out,[x for x in a if x in FORM] or list(FORM),[True] if 'night' in a else [False] if 'day' in a else [False,True],dict(phone=px[0],desk=px[0]) if px else dict(phone=3,desk=2),[x for x in a if x in('whole','ground','pieces')] or ('whole','ground','pieces'))
