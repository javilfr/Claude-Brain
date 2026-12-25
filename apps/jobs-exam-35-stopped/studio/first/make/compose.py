"""The whole picture out of its parts.
python3 compose.py phone|desk[-night] <px> whole <out.png>
python3 compose.py phone|desk[-night] <px> ground
python3 compose.py phone|desk[-night] <px> pieces [names …]
python3 compose.py places            pieces.json and places.json"""
import sys,os; sys.path.insert(0,'/tmp/nora/first/make')
import scene; from scene import *
from world import lay
form=sys.argv[1]; base=form.split('-')[0]; night=form.endswith('night'); use(base)
for k in('PLACE','WEEKS','EDGE','NORA','SCREEN','HINGE','LEGS','MAP'): globals()[k]=getattr(scene,k)
D=base=='desk'; J=jobs(); Z=NORA['h']/350; NX=NORA['x']; NY=NORA['y']
at=lambda x,y:(NX+(x-297)*Z,NY+(y-422)*Z)            # a spot told as it lies in the phone's picture, from her knee
PX,_=at(162,0); PK=Kd(NY); PH=1.33; RX,_=at(173.5,0)
TRAY=(990,842,226) if D else (88,601,138); FL=(712,640,97) if D else (179,503,72); CUP=(757,650,30) if D else (187,510,20)
def ground_(s):
    sky(s); 
    if D: skein(s,560,150)
    elif not night: skein(s,20,150)
    land(s); ribe(s,V.gx,V.hz+1,1.0 if D else .8)
    if D: [willow(s,x,y,h,i) for i,(x,y,h) in enumerate(((36,274,46),(92,268,36),(170,264,28),(640,266,34),(700,270,42)))]
    else: willow(s,14,V.hz+26,34,2); willow(s,38,V.hz+21,26,5)
    water(s,V.h+2)
    if D:
        dyke(s,820,V.hz+8,V.hz+66); train(s,1010,V.hz+7,150); bank(s); willow(s,1300,330,120,3); willow(s,1398,346,150,8); willow(s,1190,300,70,9); heron(s,1088,300,40)
        tufts(s,2,[(x,V.hz+36+x*.03,.8) for x in range(-2,240,7)],24)
    else: dyke(s,250,V.hz+12,V.hz+52); train(s,300,V.hz+11,92); tufts(s,2,[(x,V.hz+30+x*.12,.6) for x in range(-2,46,6)],22)
def piles(s):
    for i,q in reversed(list(enumerate(spots()))): job(s,*q,J[i+1]['st'],seed=60+i)
def post_(s,over=True):            # the pile of the job that comes first, its lantern, her rule and her hands
    y=fy(PK)-PH*PK; stake(s,PX,fy(PK),PK,PH,.15,0,41); pool(s,PX,y+6,46*Z); lantern(s,PX,y,42*Z)
    a,b=at(162,231.6); s.line([(a-15*Z,b+.4),(a+15*Z,b-.4)],2.2*Z,CREAM); s.line([(a-4*Z,b),(a+6*Z,b)],2.6*Z,RED); rule(s,RX,at(0,208)[1],fy(PK)+2,6.5*Z)
def hands(s): fist(s,*at(173.5,266),Z); writing(s,*at(169,231),Z)
def reasons(s,which=(1,1,1)):
    for f,(x,y),w in zip((reason_water,reason_home,reason_pay),((151,254),(158,322),(158,374)),which):
        if w: f(s,*at(x,y),Z)
def deck(s):
    stage(s)
    if D: cleat(s,560,868,1.0); trail(s,.10,336,560); boot(s,1330,1010); boot(s,1238,930,True)
    else: cleat(s,92,782,1.0); trail(s,.115,262,408); boot(s,322,842,k=.80); boot(s,252,872,True,k=.80)
def she(s):
    P=nora(s); cast(s,[q['outline'] for q in P],NY,strength=.35 if night else .62); her(s,[q for q in P if q['name']!='hand'])
def worth(s): x,y,w=TRAY; tray(s,x,y,w); s.words('Worth it',(FONT,900),w*.142,x+w*.42,y-w*.05,NAVY,'center')
def map_(s): sheet_map(s)
def weeks_(s): weeks(s); a=on(week_grid()[0],.5,.195); s.words('Four weeks',(FONT,900),20 if D else 13.4,a[0],a[1],CREAM,'center')
def rings(s): c=cells(); [ring(s,*c[i]) for i in days()]
def days(): 
    import datetime as T; d=[(T.date.fromisoformat(j['deadline'])-T.date.fromisoformat(TODAY)).days for j in J if j['st'] in('worth','talking')]; return sorted({k for k in d if 0<k<28})
def name(s): s.words("Nora’s Next Job",(FONT,900),70 if D else 44,88 if D else 20,100 if D else 84,'#fff6e0')
LINE=(90,134,27) if D else (21,110,19)
def lamps(s):                      # after dark: the lantern's light on her, on the planks, and broken in the water
    if not night: return
    x,y=at(172,205); s.lamp(x,y,120*Z,strength=.62); x,y=at(215,430); s.lamp(x,y,110*Z,strength=.4,squash=.4)
def gleam(s):
    if not night: return
    r=random.Random(8); L=[]
    for i in range(130): v=r.random(); y=lerp(V.hz+40*Z,fy(PK)+170*Z,v); w=(6+26*v)*Z*r.uniform(.4,1); x=PX-14*Z+r.gauss(0,7+15*v)*Z; L.append(([(x-w/2,y),(x+w/2,y+.5)],r.uniform(.7,2.2)*Z,r.choice((GOLD,'#ffb347','#fff0b8')),.3))
    s.strokes(L,glow=True); s.lamp(PX-14*Z,fy(PK)-30*Z,80*Z,strength=.35)
def base_(s,living=True):
    ground_(s)
    if living: piles(s)
    gleam(s); post_(s); 
    if D or 1: deck(s)
    she(s); lamps(s); flask(s,*FL); cup(s,*CUP); hands(s)
TASKS=(('letter',1,'Lübeck',('the letter',)),('sketch',2,'Hamburg',('a schoolyard,','drawn')),('talk',3,'Bergen',('the call,','Tuesday 10:00')))
def whole(s,tasks=TASKS):
    base_(s); reasons(s); map_(s); weeks_(s); worth(s); today(s,*cells()[0]); rings(s)
    for k,p,c,rows in sorted(tasks,key=lambda q:q[1]%3 if q[1]<3 and q[1]!=1 else 9 if q[1]==1 else 5):
        KIND[k](s,p)
        if k=='letter': stamp(s,p); 
        if c=='Lübeck' and k=='letter': lay_gate(s,p)
        if c=='Bergen' and k=='talk': lay_bergen(s,p)
        told(s,k,p,c,*rows)
    more(s)
    name(s); s.words('Lübeck closes on Sunday. That one first.',(FONT,700),LINE[2],LINE[0],LINE[1],'#fff6e0')
def more(s):
    W=word_places()
    for n,t in(('best-1','Marsk'),('best-2','Blau Grün Partner'),('best-3','City of Vejle'),('map','Map')): (x,y,w),q=W[n]; s.words(t,(FONT,900),q['size'],x,y+q['size']*TOP,q['colour'])
def new(px,seed=7): return Sheet(V.w,V.h,px=px,seed=seed,night=night,inks=None if night else INKS,light=(-1,-.35))

# ------------------------------------------------------------ what lives, each by itself
def alone(draw,px,seed):            # as Sheet.piece, but only the part where something lies is printed: ten times faster
    t=new(px,seed); draw(t); on_=(t.A>.004)|(t.C.max(-1)>.02); ys,xs=np.where(on_.any(1))[0],np.where(on_.any(0))[0]; m=8
    y0,y1,x0,x1=max(0,ys[0]-m),min(t.H,ys[-1]+m),max(0,xs[0]-m),min(t.W,xs[-1]+m); t.C=t.C[y0:y1,x0:x1].copy(); t.A=t.A[y0:y1,x0:x1].copy(); t.H,t.W=t.A.shape
    im=t.pull(); ink=np.clip((1-(im/rgb(t.paper)).min(-1))*1.02,0,1); a=np.maximum(t.A,ink*(t.C.max(-1)>.02)); back_=(im-rgb(t.paper)*(1-a[...,None]))/np.maximum(a[...,None],1e-3)
    return np.dstack([np.clip(np.where(t.A[...,None]>.98,im,back_),0,1),a]).astype(np.float32),int(x0),int(y0)
def tidy(t): t.C*=(t.A>.02)[...,None] if t.C.ndim==3 else 1
def post_piece(t): post_(t); lamps(t); tidy(t); hands(t)
def under_deck(a,px):              # the foot of the post stands behind the jetty
    Y,X=np.mgrid[0:a.shape[0],0:a.shape[1]].astype(np.float32); Y/=px; X/=px; a[...,3]*=~((Y>EDGE['end'])&(X>edge_x(Y)-1.5)); return a
JOBAT=(720,560,100) if D else (195,420,74)         # where the one stake `job` is drawn: x, foot, K
def pieces():
    P={}
    for p in(1,2,3):
        for k in KIND: P[f'{k}-{p}.today']=(lambda t,k=k,p=p:(KIND[k](t,p),stamp(t,p) if k=='letter' else None))
        P[f'luebeck-{p}.rest']=lambda t,p=p:lay_gate(t,p); P[f'bergen-{p}.rest']=lambda t,p=p:lay_bergen(t,p)
    for st in HIGH: 
        P[f'job.{st}']=lambda t,st=st:job(t,*JOBAT,st,seed=64); P[f'job.{st}.2']=lambda t,st=st:job(t,*JOBAT,st,seed=77)
    P.update({'piles.today':piles,'post.rest':post_piece,'reason-water.rest':lambda t:reasons(t,(1,0,0)),'reason-home.rest':lambda t:reasons(t,(0,1,0)),'reason-pay.rest':lambda t:reasons(t,(0,0,1)),
        'worth.rest':worth,'weeks.rest':weeks_,'map.rest':map_,'today.rest':lambda t:today(t,*cells()[0]),'ring.rest':lambda t:ring(t,*cells()[10]),'rings.today':rings,'name.rest':name})
    return P
SAYS={'piles':'the 33 other jobs as piles in the water, the better the taller','job':'one job, a pile in the water','post':'the job that comes first today, under her rule, a lantern on it','reason-water':'a sprig of reed: water, coast or wetlands','reason-home':'a house key: days at home',
 'reason-pay':'a coin: the pay is enough','worth':'Worth it: her tray of survey pegs, all 34 weighed','weeks':'Four weeks: the planner','map':'the map: where all 34 are','today':'today','ring':'something closes on this day','rings':'the days on which something closes','name':'Nora\u2019s Next Job'}
KSAYS=dict(letter='a letter to finish',sketch='a drawing to finish',talk='a talk by video',message='a line to somebody')
NTH={1:'first',2:'second',3:'third'}
def notes():
    N={'keep':{'phone':[36,736],'desk':[33,872]}}; over={2:10,3:12,1:14}; now={('letter',1),('sketch',2),('talk',3)}
    lv=dict(map=4,piles=1,job=2,post=3,weeks=4,today=6,ring=5,rings=5,worth=7,name=8)
    for k,v in SAYS.items(): N[k]={'says':v,'over':lv.get(k,4),'first':None if k in('job','ring') else 'today' if k in('piles','rings') else 'rest'}
    for p in(1,2,3):
        for k in KIND: N[f'{k}-{p}']={'says':f'{KSAYS[k]}, the {NTH[p]} thing today','over':over[p],'first':'today' if (k,p) in now else None}
        N[f'luebeck-{p}']={'says':'a stamp with the Holsten Gate','over':over[p]+1,'first':'rest' if p==1 else None}; N[f'bergen-{p}']={'says':'the wooden gables of Bergen on the screen','over':over[p]+1,'first':'rest' if p==3 else None}
    return N
def word_places():                 # x, upper edge, width; the first line of a word stands 0.96 of its size under the upper edge at line height 1.2
    top=lambda x,y,size,w:[round(x,1),round(y-size*TOP,1),round(w,1)]; o={'line':(top(*LINE,560 if D else 350),dict(weight=700,size=LINE[2],colour='#fff6e0',night='#fff6e0',lines=1 if D else 2))}
    for p in(1,2,3):
        for k in KIND:
            q=PLACE[p]; x,y,w=spot_of(k,p); c=city_size(k,p); o[f'city-{k}-{p}']=(top(x,y,c,w),dict(weight=900,size=c,colour=NAVY,night=NAVY,lines=1)); o[f'say-{k}-{p}']=(top(x,y+q['line']*(1.02 if k=='talk' and p>1 else 1.08)+1,q['line'],w),dict(weight=700,size=q['line'],colour='#5a2f36',night='#4a2430',lines=2))
    for i,(a,b,c,d) in enumerate(signs(*TRAY)): z=22 if D else 14.6; o[f'best-{i+1}']=(top(a+(13 if D else 8),b+d*.5+z*.31,z,c-(30 if D else 18)),dict(weight=900,size=z,colour=NAVY,night=NAVY,lines=1))
    z=24 if D else 15.5; Q=rect(MAP['xl'],MAP['xr'],MAP['y1'],MAP['y0'],MAP['t']); a=on(Q,.07,.42); o['map']=(top(a[0],a[1],z,z*2.3),dict(weight=900,size=z,colour='#fff6e0',night='#fff6e0',lines=1))
    return o
TOP=.95
def tell():                        # for places.json
    w=[x for x in spots()]; q,f=week_grid(); a,b=cell_size()
    return {'jobs':[dict(x=round(PX,1),y=round(fy(PK),1),K=round(PK,1),post=True)]+[dict(x=round(x,1),y=round(y,1),K=round(k,1),size=round(k/JOBAT[2],3)) for x,y,k in w],
      'job':dict(foot=JOBAT[:2],K=JOBAT[2]),'days':cells(),'day_size':[round(2*a,1),round(2*b,1)],'today':cells()[0],
      'reasons':{n:[round(v,1) for v in at(*xy)] for n,xy in zip(('water','home','pay'),((151,254),(158,322),(158,374)))}}
if __name__=='__main__' and len(sys.argv)>3:
    px=float(sys.argv[2]); what=sys.argv[3]
    if what=='whole':
        s=new(px); whole(s,json.loads(sys.argv[5]) if len(sys.argv)>5 else TASKS); s.save(sys.argv[4])
    if what=='join':                # the whole picture is the ground, today's pieces and today's words
        from PIL import Image
        im=Image.open(OUT+f'ground/{form}.png').convert('RGBA'); N=notes(); W=[]
        def words(t):
            t.words('Lübeck closes on Sunday. That one first.',(FONT,700),LINE[2],LINE[0],LINE[1],'#fff6e0')
            more(t)
            for k,p,c,rows in TASKS: told(t,k,p,c,*rows)
        for n in sorted((n for n in N if n!='keep' and N[n]['first']),key=lambda n:N[n]['over']): im.alpha_composite(Image.open(OUT+f"pieces/{form}/{n}.{N[n]['first']}.png"))
        a,x,y=alone(words,px,5); lay('/tmp/nora/words-'+form+'.png',a,x/px,y/px,V.w,V.h,px); im.alpha_composite(Image.open('/tmp/nora/words-'+form+'.png')); im.convert('RGB').save(OUT+form+'.png')
    if what=='ground':
        os.makedirs(OUT+'ground',exist_ok=True); s=new(px); base_(s,False) if False else None
        ground_(s); gleam(s); deck(s); she(s); lamps(s); flask(s,*FL); cup(s,*CUP); s.save(OUT+f'ground/{form}.png')
    if what=='pieces':
        P=pieces(); want=[n for n in P if not sys.argv[4:] or n in sys.argv[4:] or n.split('.')[0] in sys.argv[4:]]
        for i,n in enumerate(want):
            a,x,y=alone(P[n],px,7+i)
            if n.startswith('post'): b=np.zeros((round(V.h*px),round(V.w*px),4),np.float32); b[y:y+a.shape[0],x:x+a.shape[1]]=a; a,x,y=under_deck(b,px),0,0
            lay(OUT+f'pieces/{form}/{n}.png',a,x/px,y/px,V.w,V.h,px)
        print(form,len(want),'pieces')
if __name__=='__main__' and 'tell' in sys.argv: json.dump({'notes':notes(),'words':word_places(),'places':tell()},open(OUT+f'make/{form}.told.json','w'),ensure_ascii=False)
