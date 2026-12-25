"""Every picture of the app, out of phone.py and plants.py:   python3 all.py <folder> home|pages|try [name ...]
home: ground/, pieces/ and the whole for phone, desk and the night of both (then LOOK/scene.py makes the app's files).
pages: <slug>.<state>[-night].jpg, each plant at its own spot of the same terrace. A new plant: one function in plants.py, its place in AT and ORDER, its camera in CAMERA."""
import json, os
for k in ('OMP','OPENBLAS','NUMBA'): os.environ[k+'_NUM_THREADS']='1'
from concurrent.futures import ProcessPoolExecutor
from PIL import Image, ImageDraw
from phone import *
OUT=sys.argv[1]; G=globals()
AT['new']=(112,250,0); PLANTS=[k for k in ORDER if k!='can']+['monstera']
def new(v,st,at,seed=0):
    "just potted: clay and fresh shoots, for one that has no drawing of its own"
    dry=st=='thirsty'; f=v.at(at); m=v.m; v.throw([SH(13,24)[0],ov(0,34,12,10,3)],at); z=v.pot(at,PROF(13,24),dry,saucer=15)
    if dry: bottle(v,(at[0]-26,at[1]-22,at[2]),.8)
    for a,l,c in ((-62,17,'#4f9a4a'),(58,18,'#3f8a4c'),(-24,25,'#7cbf57'),(20,28,'#5cab50'),(2,20,'#a4d468')):
        t=rad(a*(1.5 if dry else 1)); q=curve([(0,23),(l*.5*math.sin(t),23+l*.6*max(.1,math.cos(t))),(l*math.sin(t),23+l*math.cos(t)*(.5 if dry else 1))]); v.s.area(f(ribbon(q,2.2,7)),c,gaps=0); v.s.line(f(q),.8*m,'#e0f0a8')
HOMEEYE=eye()
DESKEYE=lambda: Eye((250,0,165),(250-math.sin(rad(28))*300,math.cos(rad(28))*300,165),2*math.degrees(math.atan(720/388)),sun=(-157,23),w=1440,mid=(985,345))
CAN={'':(164,126,0),'aloe':(164,126,0),'lemon':(66,168,0),'bougainvillea':(112,262,0),'strelitzia':(84,236,0),'passion':(112,262,0),'geranium':(48,150,0),'lavender':(46,196,0),'monstera':(204,286,16),'new':(66,206,0)}
MAN=HOMEEYE.on(134,722); SHEARS=HOMEEYE.on(338,778,16); BIRD=HOMEEYE.on(236,768,16)
def lamps(s,e):
    if s.night: q=e.p([(225,318,120),(210,240,20),(120,280,150)]); k=e.size((225,318,100)); s.lamp(*q[0],150*k,power=.9).lamp(*q[1],120*k,power=.8).lamp(*q[2],110*k,power=.45)
def one(s,e,k,st): 
    for mode in ('shade','body'): G[k](View(s,e,mode),st,AT[k],0)
def base(s,e,mon=None,things=True):
    lamps(s,e); v=View(s,e); ground(v,mon); tap(v,(1,166,24))
    if things:
        if not s.night: man(v,*e.p([MAN])[0])
        shears(v,SHEARS)
        if not s.night: sparrow(v,BIRD,13)
def door(im,e,px):
    x0,x1,zd=DOOR; m=Image.new('L',im.size,0); ImageDraw.Draw(m).polygon([tuple(map(float,q*px)) for q in e.p([(x0+2,WALL_Y,16),(x1-2,WALL_Y,16),(x1-2,WALL_Y,zd-2),(x0+2,WALL_Y,zd-2)])],fill=255)
    a=np.minimum(np.asarray(im)[...,3],np.asarray(m)); q=np.array(im); q[...,3]=a; return Image.fromarray(q)
FORMS={'phone':(390,844,3),'desk':(1440,900,2)}
def form(f):
    n=f.split('-')[0]; w,h,px=FORMS[n]; px=PX or px; return w,h,px,HOMEEYE if n=='phone' else DESKEYE(),f.endswith('night')
def home_ground(f):
    w,h,px,e,night=form(f); s=Sheet(w,h,px=px,seed=2,night=night); base(s,e); os.makedirs(f'{OUT}/ground',exist_ok=True); s.save(f'{OUT}/ground/{f}.png')
def home_piece(a):
    f,name,st=a; w,h,px,e,night=form(f); s=Sheet(40,40,px=px,seed=2,night=night)
    def d(t):
        lamps(t,e)
        if name.startswith('can'): 
            for mode in ('shade','body'): can(View(t,e,mode),'',CAN[name[4:]])
        else: one(t,e,name,st)
    im=s.piece(d,w,h,shadow=None)
    if name=='monstera': im=door(im,e,px)
    os.makedirs(f'{OUT}/pieces/{f}',exist_ok=True); im.save(f'{OUT}/pieces/{f}/{name}.{st}.png')
def home():
    fs=[f+n for f in FORMS for n in ('','-night')]; jobs=[(f,k,st) for f in fs for k in PLANTS+['new'] for st in (['fine'] if k=='caper' else ['fine','thirsty'])]+[(f,'can'+('-'+k if k else ''),'stands') for f in fs for k in CAN]
    return fs,jobs
SAYS={}
def finish():
    over={k:2+i for i,k in enumerate(['monstera','bougainvillea','passion','caper','can-bougainvillea','can-passion','strelitzia','new','can-strelitzia','lavender','geranium','can-lavender','can-new','lemon','can-monstera','can-lemon','can-geranium','can','can-aloe','aloe'])}
    J={'keep':{'phone':[30,700],'desk':[40,830]},'words':{}}
    for k in PLANTS+['new']: J[k]={'says':k,'over':over[k],'first':'fine' if k!='new' else None}
    for k in CAN: n='can'+('-'+k if k else ''); J[n]={'says':'the watering can','over':over[n],'first':None if k else 'stands'}
    json.dump(J,open(f'{OUT}/pieces/pieces.json','w'))
    for f in ('phone','desk','phone-night','desk-night'):
        a=Image.open(f'{OUT}/ground/{f}.png').convert('RGBA')
        for k in sorted(PLANTS+['can'],key=over.get): a.alpha_composite(Image.open(f'{OUT}/pieces/{f}/{k}.{"stands" if k=="can" else "fine"}.png'))
        a.convert('RGB').save(f'{OUT}/{f}.png')
# ---- the page of one plant: the eye goes to it, level, so that walls stay upright.  H: what is seen of it in cm, d: how far, a: towards the west, z: the eye above its foot, x: where it stands
CAMERA={'bougainvillea':(350,430,8,150,250),'strelitzia':(185,250,42,110,310),'geranium':(92,150,50,34,300),'lavender':(88,150,48,34,370),'caper':(120,190,66,62,300),'passion':(235,300,-8,120,300),'monstera':(262,330,-6,130,330),'lemon':(212,300,14,120,310),'aloe':(98,165,22,66,385),'new':(84,150,30,56,340)}
def page(a):
    k,st,night=a; H,d,az,z,x=CAMERA[k]; at=np.float64(AT[k]); m=560/H; t=rad(az); D=np.array([-math.sin(t),math.cos(t),0]); w,h,px=600,750,PX or 2
    e=Eye(at-D*d+(0,0,z),at+D*50+(0,0,z),2*math.degrees(math.atan(300/(m*d))),sun=(-157,23),w=600,mid=(x,(520 if k=='caper' else 600 if k in ('geranium','lavender') else 630 if k in ('aloe','strelitzia','new') else 690)-m*z)); s=Sheet(w,h,px=px,seed=4,night=night)
    base(s,e,lambda:one(s,e,'monstera',st if k=='monstera' else 'fine'),things=False)
    far=[q for q in ORDER if q not in('can',) and (q==k or (np.float64(AT[q])-e.at)@e.fwd>d+dict(monstera=-80,bougainvillea=-45,geranium=8,lavender=8).get(k,-20)) and not (q=='strelitzia' and k in ('caper','lavender','geranium'))]; far.sort(key=lambda q:-(np.float64(AT[q])-e.at)@e.fwd)
    if k=='new': far.append(k)
    for q in far: one(s,e,q,st if q==k else 'fine')
    os.makedirs(f'{OUT}/pages',exist_ok=True); s.save(f'{OUT}/pages/{k}.{st}{"-night" if night else ""}.png')
def bit(a):
    what,night=a; n='-night' if night else ''; R=np.random.default_rng(6); os.makedirs(f'{OUT}/bits',exist_ok=True)
    if what=='wall':                                  # the plaster his words stand on
        s=Sheet(600,1100,px=1.5,seed=8,night=night); s.area(box(-20,-20,640,1140),'#fbf1df',size=20,gaps=0,tones=2,along=3); m=150
        s.dabs(np.c_[R.uniform(0,600,m),R.uniform(0,1100,m)],R.uniform(30,90,m),R.uniform(8,18,m),np.array([rgb(('#fff8ea','#f8ecd8','#f6ebe2','#fdf0d8')[i%4]) for i in range(m)]),R.uniform(-9,9,m)); s.save(f'{OUT}/bits/wall{n}.png')
    else:                                             # seven by three tiles of the floor, dry or just watered
        s=Sheet(420,180,px=2,seed=9,night=night); s.area(box(-20,-20,460,220),'#8f3f2d',size=14,gaps=0); W_=what=='wet'
        for i in range(21): x,y=i%7*60,i//7*60; s.area(np.array(box(x+2,y+2,56,56,3))+R.uniform(-1,1,2),('#7a2f2c','#6f2a2f','#84362f')[i%3] if W_ else ('#ec9a62','#f0a56c','#e8925a','#f2ae78')[i*5%4],size=13,gaps=.0,tones=2,along=float(R.uniform(-14,14)))
        s.save(f'{OUT}/bits/{what}{n}.png')
PX=0
if __name__=='__main__':
    what=sys.argv[2]; PX=float(os.environ.get('PX',0)); names=sys.argv[3:]
    with ProcessPoolExecutor(4) as ex:
        if what=='home':
            fs,jobs=home(); jobs=[j for j in jobs if not names or j[1] in names]; list(ex.map(home_ground,fs)); list(ex.map(home_piece,jobs)); finish()
        if what=='pages':
            list(ex.map(page,[(k,st,n) for k in (names or PLANTS+['new']) for st in (['fine'] if k=='caper' else ['fine','thirsty']) for n in (False,True)]))
        if what=='bits': list(ex.map(bit,[(k,n) for k in ('wall','dry','wet') for n in (False,True)]))
        if what=='try':
            list(ex.map(page,[(k,'thirsty' if i%2 else 'fine',False) for i,k in enumerate(PLANTS+['new'])])); list(ex.map(home_ground,['desk','desk-night','phone-night']))
