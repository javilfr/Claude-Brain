"""one job's page: the true ground of a town. python3 town.py <town> [phone|desk] [px] [night] [out folder]; the towns themselves: towns.py"""
from ground import *
import json
from towns import TOWNS, FILM
J=lambda w:('Josefin Sans',w)
SKIP={'tunnel'}
def fetch(lat,lon,mpp,w,h,at):
    c=merc(lat,lon); u=40075016.68*math.cos(math.radians(lat))/mpp; box_=((c[0]-at[0]/u),(c[1]-at[1]/u),c[0]+(w-at[0])/u,c[1]+(h-at[1])/u); n,T=tiles(14,*box_); L={}
    for t,d in T:
        for k,v in d.items():
            for g,kd,rs in v: L.setdefault(k,[]).append((g,kd,[(np.float32)(((q+[t[0],t[1]])/n-c)*u+at) for q in rs]))
    return L,lambda la,lo:tuple(((np.float64(merc(la,lo))-c)*u+at).tolist())
ROAD=dict(motorway=15,trunk=13,primary=11,secondary=9.5,tertiary=8,minor=6,service=3.6,busway=6,pedestrian=5,track=3,path=2.2)
def town(name,form='phone',px=1):
    T=TOWNS[name]; desk=form=='desk'; w,h=(1440,900) if desk else (390,844); ex=400; night=False
    mpp=T['mpp']*(.62 if desk else 1); at=(440,515) if desk else (195,172)
    b=Ground(w,h+ex,px,seed=zlib.crc32(name.encode())%50+3,tan=.75,period=ex,base=h); b.words_on=True; b.win=(910,902) if desk else (390,380); b.dim=None if desk else (345,415)
    L,P=fetch(T['lat'],T['lon'],mpp,900 if desk else w,902 if desk else 372,at); m=lambda k: k/mpp; b.P,b.mpp,b.L,b.T,b.desk,b.name=P,mpp,L,T,desk,name
    A=lambda layer,*cl: [rs for g,k,rs in L.get(layer,[]) if k==3 and (not cl or g.get('class') in cl or g.get('subclass') in cl)]
    N=lambda layer,*cl: [rs for g,k,rs in L.get(layer,[]) if k==2 and g.get('brunnel') not in SKIP and (g.get('class') in cl or g.get('subclass') in cl)]
    G=T.get('land',{}); base=G.get('base','pave'); one=np.ones((b.H,b.W),np.float32); b.cover(one,base)
    b.cover(b.mask(A('landcover','farmland')),G.get('field','field')); b.cover(b.mask(A('landcover','grass')),G.get('grass','mead')); b.cover(b.mask(A('landcover','wetland')),G.get('marsh','marsh')); b.cover(b.mask(A('landcover','sand')),'dune'); b.cover(b.mask(A('landcover','rock')),'rock')
    pk=b.mask(A('landcover','park','garden','golf_course','recreation_ground','village_green','allotments')+A('landuse','cemetery','zoo','playground')); b.cover(pk,G.get('park','park'))
    wood=b.mask(A('landcover','wood')); b.cover(wood,G.get('wood','park')); pitch=b.mask(A('landuse','pitch','track')); b.cover(pitch,G.get('pitch','mead'))
    # water: areas, and the thin ones as lines
    wat=b.mask([rs for g,k,rs in L.get('water',[]) if k==3 and g.get('brunnel')!='tunnel' and g.get('class')!='swimming_pool'])
    if T.get('extra_water'): wat=np.maximum(wat,b.mask([[np.float32([P(*q) for q in r])] for r in T['extra_water']]))
    for cl,wd in (('river',9),('canal',8),('stream',3.2),('ditch',2.4),('drain',2.4)): wat=np.maximum(wat,b.mask(N('waterway',cl),max(1.1 if cl in('stream','ditch','drain') else 1.6,m(wd)*T.get('ditch',1.))))
    if T.get('water'): T['water'](b)
    b.d=cv2.GaussianBlur(b.sd(wat),(0,0),.4*b.k); wmask=b.d>0; b.wat=wmask; b.film=T.get('film',FILM['river']); b.surf=T.get('surf',.8); b.far=T.get('far',45.)
    depth=T.get('bank',1.6); b.g-=depth*smooth(-1.2,.8,b.d)
    # roads, squares, rails
    for cl in ('path','track','service','pedestrian','minor','busway','tertiary','secondary','primary','trunk','motorway'):
        rs=[r for g,k,r in L.get('transportation',[]) if k==2 and g.get('class')==cl and g.get('brunnel') not in ('tunnel','bridge')]
        if rs: q=b.mask(rs,max(.9 if cl in ('path','track') else 1.3,m(ROAD[cl]*1.15)))*(~wmask); b.cover(q*(.75 if cl in('path','track') else 1),G.get('road','dune' if base!='snow' else 'quay')); b.g-=.35*q
    b.cover(b.mask([r for g,k,r in L.get('transportation',[]) if k==3 and g.get('class') in ('pedestrian','minor','service','path')])*(~wmask),G.get('square','quay'))
    rails=[r for g,k,r in L.get('transportation',[]) if k==2 and g.get('class') in ('rail','transit') and g.get('brunnel')!='tunnel']
    if rails: q=b.mask(rails,max(.9,m(3.0))); b.cover(q*(~wmask),'rail'); b.rails=rails
    pier=b.mask([r for g,k,r in L.get('transportation',[]) if k==3 and g.get('class')=='pier'])+b.mask([r for g,k,r in L.get('transportation',[]) if k==2 and g.get('class')=='pier'],max(1.2,m(3)))
    b.solid(np.where((pier>.5)&wmask,2.0,0).astype(np.float32),'wood')
    # bridges: a deck over the water with its shade
    for r_,wk in ((rails,7),([r for g,k,r in L.get('transportation',[]) if k==2 and g.get('class') in ROAD and g.get('brunnel')=='bridge'],0)):
        for r in r_:
            cl=[g.get('class') for g,k,q in L['transportation'] if q is r][0]; q=b.mask([r],max(1.8,m((ROAD.get(cl,7))*1.25)))
            b.solid(np.where((q>.5)&(b.d>-3),2.4,0).astype(np.float32),'roofe' if cl not in('rail','transit') else 'stone')
    B=[]; cl_=T.get('clear'); away=lambda r: not cl_ or np.hypot(*(r.mean(0)-P(*cl_[:2])))>cl_[2]/mpp
    for g,k,rs in L.get('building',[]):
        if k!=3: continue
        for r in rs:
            if len(r)>2 and away(r) and cv2.contourArea(np.float32(r),True)*T.get('wind',1)>0: -9<r[:,0].min()<w and r[:,1].min()<h and B.append((r,float(g.get('render_height') or 8)))
    if B: b.houses(B,mpp,T.get('roofs',('roofa','roofb','roofd')),T.get('lift',.8)*(1 if mpp<5 else 1.25),least=2.2 if mpp<6 else 1.3,big=T.get('big','roofc'))
    st=T.get('tree',3.4 if mpp>6 else 4.4 if mpp>2.5 else 5.4); free=(b.o<=0)&(~wmask); b.houses_done=1; b.trees((wood>.5)&free,st*1.55,st,T.get('woods',('oak','oak','bush')),1); T.get('parktrees',1) and b.trees((pk>.5)&(pitch<.5)&free,st*3.4,st*.95,T.get('parks',('oak','bush')),2)
    b.trees((~wmask)&free&(b.Y<h)&(b.d<-3)&(b.d>-6)&(pk+wood<.5)&(b.mask(A('landcover','grass','wetland','farmland'))<.5),st*4.0,st*.8,('oak','bush'),3,free=.2) if T.get('quaytrees',True) else None
    if T.get('marks'): T['marks'](b,P)
    if rails: train(b,rails)
    for gx,gy,n in getattr(b,'geese_at',[]): flock(b,gx*(860 if desk else 390),gy*340 if not desk else 190+gy*620,int(n*(2 if desk else 1)))
    for la,lo,l,tn in T.get('ships',()): x,y=P(la,lo); ship(b,x,y,l/mpp,tn)
    if hasattr(b,'disc'):
        for x,y,r in b.disc: q=np.hypot(b.X-x,b.Y-y)<r; b.o[q]=0; b.m[q]=''; b.d[q]=np.maximum(2.5,(r-np.hypot(b.X-x,b.Y-y)[q]))
    if T.get('hill'): b.hill=relief(T,P,b,mpp)*T['hill']/mpp
    q=random.Random(5); step=30 if not desk else 38; last=[]
    for g,k,rs in L.get('transportation',[]):
        if k!=2 or g.get('class') not in ('primary','secondary','tertiary','minor','pedestrian','trunk'): continue
        for r in rs:
            for x,y in r[::2]:
                if 0<x<w and 0<y<h and all((x-a)**2+(y-c)**2>step**2 for a,c in last): last.append((x,y)); b.lights.append((x,y,9.5,.66*q.uniform(.6,1.15)))
    if desk: edge=[(-60,196),(90,186),(210,200),(330,176),(450,150),(560,160),(690,140),(800,150),(858,215),(872,330),(858,450),(874,570),(850,690),(800,770),(690,806),(560,828),(420,822),(280,842),(140,836),(-60,848)] if T['foot']!='quay' else [(-60,188),(250,188),(250,176),(330,176),(330,164),(868,164),(868,520),(856,520),(856,600),(868,600),(868,826),(420,826),(420,838),(-60,838)]
    else: edge=[(-40,-60),(430,-60),(430,338),(372,334),(310,341),(240,352),(170,356),(100,352),(40,343),(-40,340)] if T['foot']!='quay' else [(-40,-60),(430,-60),(430,336),(292,336),(292,342),(284,342),(284,348),(-40,348)]
    if T['foot']!='quay': edge=edge+[edge[0]]; 
    b.foot(T['foot'],edge); f=b.f; b.lights=[q for q in b.lights if f[int(min(b.H-1,max(0,q[1]*b.k))),int(min(b.W-1,max(0,q[0]*b.k)))]<-4]; grass(b,T,b.e); return b,(w,h,ex)
LAMP=dict(phone=(346,358),desk=(752,90))
def at_night(b,form): b.night=True; x,y=LAMP[form]; b.lamp=(x,y,34,46 if form=='phone' else 70); b.over.append(lambda S:lantern_top(S,x,y,True,18))
def ship(b,x,y,l,turn):
    w=l*.17; q=turned([(-.5*l,-.42*w),(-.42*l,-.5*w),(.32*l,-.5*w),(.5*l,0),(.32*l,.5*w),(-.42*l,.5*w),(-.5*l,.42*w)],x,y,turn); b.block(q,3.4,'roofb',0)
    for i in range(3): c=-.22*l+i*.19*l; b.slab(turned([(c,-.36*w),(c+.15*l,-.36*w),(c+.15*l,.36*w),(c,.36*w)],x,y,turn),5,('roofc','roofd','copp')[i])
    b.slab(turned([(-.44*l,-.4*w),(-.30*l,-.4*w),(-.30*l,.4*w),(-.44*l,.4*w)],x,y,turn),8,'sail')
def relief(T,P,b,mpp):
    import io
    z=13; n=2**z; c=merc(T['lat'],T['lon']); u=40075016.68*math.cos(math.radians(T['lat']))/mpp; o=P(T['lat'],T['lon']); hh=min(b.h,900)
    x0,y0,x1,y1=(int(v*n) for v in (c[0]-o[0]/u,c[1]-o[1]/u,c[0]+(b.w-o[0])/u,c[1]+(hh-o[1])/u)); big=np.zeros(((y1-y0+1)*256,(x1-x0+1)*256),np.float32)
    for x in range(x0,x1+1):
        for y in range(y0,y1+1): q=np.asarray(Image.open(io.BytesIO(M.get(M.HEIGHTS.format(z=z,x=x,y=y),f'h/{z}-{x}-{y}.png'))).convert('RGB')).astype(np.float32); big[(y-y0)*256:(y-y0+1)*256,(x-x0)*256:(x-x0+1)*256]=q[...,0]*256+q[...,1]+q[...,2]/256-32768
    big=cv2.GaussianBlur(big,(0,0),1.3); X=((b.X-o[0])/u+c[0])*n-x0; Y=((b.Y-o[1])/u+c[1])*n-y0; return cv2.GaussianBlur(cv2.remap(big,np.float32(X*256),np.float32(Y*256),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE),(0,0),1.2*b.k)
def train(b,rails):
    """she has no car: one train or tram on its own rails"""
    best=None
    for rs in rails:
        for r in rs:
            p=np.float32(spaced(r,2.)); ok=(p[:,0]>14)&(p[:,0]<(b.w-14 if not b.desk else 840))&(p[:,1]>(40 if not b.desk else 215))&(p[:,1]<(320 if not b.desk else 780)); p=p[ok]
            if len(p)>20 and (best is None or len(p)>len(best)) and np.hypot(*np.diff(p,axis=0).T).max()<6: best=p
    if best is None: return
    L=min(len(best)-1,48); i=(len(best)-L)//2; p=best[i:i+L]; n=max(2,L//11); wd=max(3.0,4.2/b.mpp*1.2)
    for j in range(n):
        q=p[int(j*L/n):int((j+1)*L/n)]
        if len(q)>2: q=q[:-1]; b.block(ribbon([q[0],q[len(q)//2],q[-1]],wd),4.2,'tram',.5)
def flock(b,x,y,n):
    """barnacle geese at rest on the winter meadow, heads into the wind"""
    q=random.Random(int(x)); done=0
    for _ in range(n*20):
        a,c=x+q.gauss(0,26 if not b.desk else 48),y+q.gauss(0,17 if not b.desk else 34); u,v=int(a*b.k),int(c*b.k)
        if done>=n or not(0<=u<b.W and 0<=v<b.H) : continue
        if b.o[v,u]>0 or b.d[v,u]>-3: continue
        t=math.radians(200+q.uniform(-25,25)); r=q.uniform(1.0,1.35); b.tree([(a,c,r*1.15,'rail'),(a+1.0*r*math.cos(t),c+1.0*r*math.sin(t),r*.95,'rail'),(a+2.1*r*math.cos(t),c+2.1*r*math.sin(t),r*.6,'sail')],.9); done+=1
def grass(b,T,edge):
    """what grows or lies along the edge of the still ground"""
    kind=T['foot']; q=random.Random(9); e=np.float32(spaced(edge,3.0)); e=e[(e[:,1]>-9)&(e[:,1]<b.h)&(e[:,0]>-9)&(e[:,0]<b.w)]; 
    if kind=='quay':
        for i in range(12,len(e)-1,60 if not b.desk else 90):
            x,y=e[i]; t=e[i+1]-e[i]; t/=np.hypot(*t); n=np.float32([-t[1],t[0]]); c=np.float32([x,y])+n*8.5; c=c if b.f[int(np.clip(c[1],0,b.h-1)*b.k),int(np.clip(c[0],0,b.w-1)*b.k)]>0 else np.float32([x,y])-n*8.5
            if 10<c[0]<b.w-10 and 0<c[1]<b.h: b.cone(c[0],c[1],3.6,5.5,'iron',base=4.5)
        return
    cols=dict(marsh=('#b98a3a','#8a7a3a','#d9b45a','#6f7a45'),sand=('#8fa05a','#5f8060','#c9b060'),meadow=('#5f8a50','#88a85a','#3f7058'),snow=('#8a6a4a','#b08a5a'))[kind]; dens=dict(marsh=.85,sand=.42,meadow=.6,snow=.22)[kind]; St=[]; Sh=[]
    nz=[math.sin(i*.13)+math.sin(i*.041+1) for i in range(len(e))]
    for i,(x,y) in enumerate(e):
        if q.random()>dens*(1 if nz[i]>.1 else .35): continue
        for _ in range(q.randint(4,8)):
            a=math.radians(q.uniform(-150,-30)); l=q.uniform(5,12); x0,y0=x+q.gauss(0,2.4),y+q.gauss(0,2.6); St.append(([(x0,y0),(x0+l*.5*math.cos(a),y0+l*.5*math.sin(a)),(x0+l*math.cos(a+.25),y0+l*math.sin(a+.25)*.9)],q.uniform(.8,1.3),q.choice(cols),.3)); Sh.append(ribbon([(x0,y0),(x0-l*1.1*b.sun[0],y0-l*1.1*b.sun[1])],.9,.3))
    if 0: St=[(p,w,crayon.mix(rgb(c),rgb('#1c2350'),.70),e_) for p,w,c,e_ in St]
    Sh and b.shade(Sh,.25,.5)
    b.over.append(lambda S:S.strokes(St if not b.night else [(p,w,crayon.mix(rgb(c),rgb('#141a40'),.74),e_) for p,w,c,e_ in St]))
INK,CREAM='#241d33','#f6e7c6'
def lum(c): c=np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4); return c@np.float32([.2126,.7152,.0722])
def write(name,out,forms=('phone','desk'),nights=(False,True),pxs=None):
    """webp of the picture and of its foot; -> the plain colour of the foot and the worst contrast on it"""
    os.makedirs(out,exist_ok=True); R={}
    for form in forms:
        t0=time.time(); px=(pxs or dict(phone=3,desk=2))[form]; b,(w,h,ex)=town(name,form,px)
        for ni in nights:
            if ni: at_night(b,form)
            c=b.paint_(); c=c if b.k==px else cv2.resize(c,(b.w*px,b.h*px),interpolation=cv2.INTER_AREA)
            S=crayon.Sheet(b.w,b.h,px=px,seed=3,inks=INKN if ni else INKG,light=(1,-.1)); S.area(box(0,0,b.w,b.h),c,along=6,mark=.8,length=7,rough=.05)
            S0=S.C.sum(-1)
            for f in b.over: f(S)
            S0=np.abs(S.C.sum(-1)-S0)                                             # where something was drawn by hand afterwards
            im=np.clip(S.pull(),0,1); k_=.64 if ni else .48; im[:]=im*(1-k_)+k_*np.where(S0[...,None]>.02,im,c) ; F=cv2.resize(smooth(6,14,b.f),(b.w*px,b.h*px),interpolation=cv2.INTER_AREA)[...,None]     # the still ground is printed lighter: words stand on it
            soft=cv2.GaussianBlur(im,(0,0),1.6*px); im=im*(1-.62*F)+soft*.62*F
            if ni: b.over.pop() if False else None
            im=np.uint8(im*255+.5); H=h*px; n=24*px; pic=im[:H]; ft=im[H:H+ex*px].copy(); a=np.linspace(0,1,n)[:,None,None]; ft[-n:]=np.uint8(ft[-n:]*(1-a)+im[H-n:H]*a)
            sfx='-night' if ni else ''; q=QUAL[form]; Image.fromarray(pic).save(f'{out}/{form}{sfx}.webp',quality=q,method=6); Image.fromarray(ft).save(f'{out}/foot-{form}{sfx}.webp',quality=78,method=6)
            still=np.concatenate([(im[int(372*px):] if form=='phone' else im[:,900*px:]).reshape(-1,im.shape[1] if form=='phone' else (b.w-900)*px,3)]); y=cv2.blur(np.float32(still)/255,(px,px)); y=lum(y); 
            if form=='phone' and ni: y=y[:,:300*px]
            worst=(np.percentile(y,1)+.05)/(lum(rgb(INK))+.05) if not ni else (lum(rgb(CREAM))+.05)/(np.percentile(y,99)+.05); R[form+sfx]=dict(foot='#%02x%02x%02x'%tuple(int(v) for v in np.median(ft.reshape(-1,3),0)),contrast=round(float(worst),1),kb=[os.path.getsize(f'{out}/{k}{sfx}.webp')//1024 for k in (form,'foot-'+form)])
        print(name,form,R.get(form),R.get(form+'-night'),round(time.time()-t0),'s',flush=True)
    return R
QUAL=dict(phone=68,desk=66)
if __name__=='__main__':
    a=sys.argv[1:]; px=[int(x) for x in a if x.isdigit()]; forms=[x for x in a if x in('phone','desk')] or ['phone','desk']; nights=[False] if 'day' in a else [False,True]; out=([x for x in a if '/' in x] or ['/tmp/nora/views/town'])[0]
    for n in ([x for x in a if x in TOWNS] or list(TOWNS)):
        f=f'{out}/{n}/facts.json'; R=json.load(open(f)) if os.path.exists(f) else {}; R.update(write(n,out+'/'+n,forms,nights,dict(phone=px[0],desk=px[0]) if px else None)); json.dump(R,open(f,'w'))
