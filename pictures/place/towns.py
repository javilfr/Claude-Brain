"""the towns: where (lat, lon of the middle of the frame), how near (mpp, metres for one point on the phone), what land, water, roofs, still ground, and what only this one has.
A new town is one line in TOWNS and, if one wants, a function that sets its marks (tower, hall, ... at true coordinates)."""
import math, numpy as np, random
FILM=dict(river=('#a9b99a','#5f9aa8','#2b5f94','#e9ecd8'),tide=('#c7b08c','#8fa9a6','#3f7498','#fff0d0'),sea=('#c9c8a0','#5fb0b0','#1f5d8c','#fff6e2'),fjord=('#7fa8a4','#2f7698','#173f74','#e4eee6'),canal=('#9aa884','#4f8a84','#2c6476','#eef0d4'),lake=('#9cc0a4','#4a9aa4','#23608c','#f2f0da'),pit=('#a8dcc4','#4ab8b4','#1f7f9c','#f4fbe8'))
def tower(b,P,la,lo,r,h,ramp='copp',sides=4,d=0,turn=math.pi/4):
    x,y=P(la,lo); r=max(r/b.mpp*1.25,2.0); h=min(58,max(16,h/b.mpp*1.15))
    for s in ((-1,1) if d else (0,)): b.cone(x,y+s*max(r*1.05,d/b.mpp),r,h,ramp,sides,turn)
def ribe(b,P):
    tower(b,P,55.32815,8.76120,9,52,'roofb'); x,y=P(55.33012,8.76135); b.cone(x,y,3.0,36,'sail',0,base=30); b.cone(x,y,1.5,40,'tram',0,base=37); b.geese_at=[(.22,.30,34),(.72,.12,22),(.10,.75,22)]
def aarhus(b,P):
    x,y=P(56.16372,10.22475); k=1/b.mpp; q=[(x-62*k,y+46*k),(x+66*k,y+46*k),(x+30*k,y-66*k)]; b.block(q,2.6,'wood',0)      # the harbour bath, a wooden triangle with its round pool
    b.disc=[(x+6*k,y+6*k,27*k),(x-26*k,y+30*k,9*k)]; tower(b,P,56.15685,10.21020,7,96,'copp')
def oslo(b,P):
    x,y=P(59.90752,10.75268); k=1/b.mpp; b.block([(x-60*k,y+62*k),(x+46*k,y+80*k),(x+58*k,y-30*k),(x-30*k,y-52*k)],3,'snow',.3); b.block([(x-14*k,y+18*k),(x+30*k,y+18*k),(x+30*k,y-26*k),(x-14*k,y-26*k)],9,'roofe',.4)
def hamburg(b,P):
    x,y=P(53.54129,9.98421); k=1/b.mpp; b.block([(x-58*k,y+16*k),(x+52*k,y+44*k),(x+52*k,y-20*k),(x-50*k,y-10*k)],22,'sail',.9); tower(b,P,53.54839,9.97877,9,132,'copp',8); tower(b,P,53.54757,9.99057,7,147,'copp')
def rotterdam(b,P):                                                          # the Maeslant barrier closed: two white bows, long arms, a ball on each bank; as wide as the waterway really is
    from world import ribbon
    m=np.float64(P(51.95510,4.16390)); n=np.float64([.643,-.766]); at=lambda q:b.d[int(np.clip(q[1],0,b.h-1)*b.k),int(np.clip(q[0],0,b.w-1)*b.k)]; e=[]
    for s_ in (-1,1):
        t=0
        while t<200 and at(m+n*s_*t)>0: t+=.5
        e.append(m+n*s_*t)
    m=(e[0]+e[1])/2; R=246/b.mpp
    for s_ in (-1,1):
        c=m+n*s_*(R+1.0); a=math.atan2(*(-n*s_)[::-1]); t=np.linspace(a-.42,a+.42,26); arc=lambda r:np.stack([c[0]+r*np.cos(t),c[1]+r*np.sin(t)],1); p=arc(R); q=arc(R*.93)
        for i in (0,25): b.block(ribbon([q[i],c],2.2),6,'sail',.4); b.block(ribbon([q[12],c+(q[i]-c)*.45],1.3),6,'sail',.3)
        b.block(ribbon([c+(q[0]-c)*.45,c+(q[25]-c)*.45],1.3),6,'sail',.3); b.block(ribbon(q,1.6),7,'sail',.3); b.block(ribbon(p,3.6),7.5,'sail',.5)
        for i in range(1,25,3): b.block(ribbon([p[i],q[i]],.9),7,'sail',.2)
        b.cone(*c,3.2,5,'iron')
def luebeck(b,P):
    x,y=P(53.86622,10.67972)
    for d in (-1,1): b.cone(x-.8,y+d*4.2,4.0,24,'roofc',0,base=10)
    b.block([(x-3,y-3),(x+3,y-3),(x+3,y+3),(x-3,y+3)],10,'roofa',.8)
    tower(b,P,53.86777,10.68440,9,124,d=9); tower(b,P,53.86060,10.68540,9,114,d=9); tower(b,P,53.86595,10.68330,7,108); tower(b,P,53.87085,10.69010,7,112)
def copenhagen(b,P):
    x,y=P(55.66852,12.57751); from world import ribbon; b.boat_bath=(x,y)
    b.slab([(x-13,y-9),(x+7,y-13),(x+13,y+8),(x-7,y+13)],2.4,'wood'); b.disc=[(x-4,y-3,3.6),(x+4,y-5,2.4),(x+3,y+4,3.4),(x-3,y+7,1.8),(x+8,y+3,1.6)]
    tower(b,P,55.67291,12.59425,8,90,'roofd',8); tower(b,P,55.67620,12.58040,9,106); tower(b,P,55.67490,12.58560,7,56); tower(b,P,55.6776,12.5698,9,105)
def malmoe(b,P): tower(b,P,55.60695,13.0026,8,105)
def berlin(b,P): pass
def utrecht(b,P): tower(b,P,52.09065,5.12131,10,112,'roofe',4)
def esbjerg(b,P):
    x,y=P(55.46447,8.44995); b.cone(x,y,3.4,20,'roofb',0,base=12); b.geese_at=[(.12,.62,26)]
def bremen(b,P):
    tower(b,P,53.07549,8.80840,9,92,d=13); x,y=P(53.08017,8.80691); b.cone(x,y,4.6,16,'roofd',8)
    for i in range(4):
        a=math.radians(28+90*i); c,s=math.cos(a),math.sin(a); b.slab([(x+3*c,y+3*s),(x+12*c,y+12*s),(x+12*c-3*s,y+12*s+3*c),(x+3*c-3*s,y+3*s+3*c)],16.5,'sail')
def ghent(b,P): b.geese_at=[(.40,.35,40),(.62,.62,30),(.25,.70,20)]
def hannover(b,P): tower(b,P,52.36722,9.73735,22,97,'copp',8)
def odense(b,P): tower(b,P,55.39520,10.38860,8,60)
def edinburgh(b,P): tower(b,P,55.95236,-3.19326,12,61,'rock',4); tower(b,P,55.94948,-3.19087,8,49,'rock',8); tower(b,P,55.95155,-3.21610,8,82,'rock',4,d=11)
def leipzig(b,P): x,y=P(51.25496,12.32418); b.cone(x,y,2.4,26,'iron',4)
def nijmegen(b,P): tower(b,P,51.84805,5.86475,8,65,'roofc')
def aalborg(b,P): tower(b,P,57.0479,9.9189,7,63)
def potsdam(b,P): tower(b,P,52.39629,13.06095,22,77,'copp',0); tower(b,P,52.40210,13.03090,5,40,'roofd',0)
def nidaros(b,P): tower(b,P,63.42693,10.39691,11,98,'copp',4); tower(b,P,63.42693,10.39600,6,45,'copp',4,d=12)
def antwerp(b,P): tower(b,P,51.22035,4.40085,10,123,'roofe',4); x,y=P(51.22894,4.40473); b.block([(x-7,y-7),(x+7,y-7),(x+7,y+7),(x-7,y+7)],20,'roofb',.6)
def vejle(b,P):                                                              # the five white waves of Boelgen
    x,y=P(55.70951,9.55644)
    for i in range(5):
        c=np.float32([x+(i-2)*9.5,y+(i-2)*3.0]); m=np.maximum(0,1-(((b.X-c[0])/5.0)**2)); w=(np.abs(b.X-c[0])<4.6)&(np.abs(b.Y-c[1]-0)<7); b.solid(np.where(w,5+12*np.sqrt(m),0).astype(np.float32),'sail')
    tower(b,P,55.70738,9.53430,7,50)
def warnow(b,P): x,y=P(54.18141,12.08582); b.cone(x,y,3.4,30,'sail',0,base=18); b.cone(x,y,1.8,33,'copp',0,base=28)
def amsterdam(b,P): tower(b,P,52.37455,4.88360,8,85,'copp'); tower(b,P,52.37434,4.89810,7,67,'copp'); tower(b,P,52.37005,4.90090,6,68,'copp')
def eindhoven(b,P): tower(b,P,51.43686,5.47880,7,73,'copp',d=14)
def berlin_(b,P): pass
R=('roofa','roofb','roofd'); NL=('roofa','brown','brown','roofc'); 
TOWNS=dict(
 aarhus=dict(title='Aarhus',lat=56.1597,lon=10.2170,mpp=3.7,foot='sand',film=FILM['sea'],marks=aarhus,roofs=('roofa','roofb','roofe','roofc'),big='roofe',surf=1.),
 oslo=dict(title='Oslo',lat=59.9110,lon=10.7560,mpp=3.9,foot='quay',film=FILM['fjord'],marks=oslo,roofs=('roofd','roofc','copp','roofe'),big='roofe',land=dict(base='gran'),hill=.5),
 hamburg=dict(title='Hamburg',lat=53.5450,lon=9.9890,mpp=4.0,foot='quay',film=FILM['tide'],marks=hamburg,roofs=('brown','copp','roofb','roofc'),big='copp'),
 rotterdam=dict(title='Rotterdam',clear=(51.9551,4.1639,420),lat=51.9550,lon=4.1640,mpp=3.8,foot='sand',film=FILM['tide'],marks=rotterdam,far=90,roofs=NL,big='roofe',land=dict(base='mead'),surf=1.),
 luebeck=dict(title='Lübeck',lat=53.8665,lon=10.6872,mpp=5.6,foot='meadow',film=FILM['river'],marks=luebeck,roofs=('roofa','roofa','roofb','roofa'),big='roofa'),
 copenhagen=dict(title='Copenhagen',lat=55.6730,lon=12.5870,mpp=5.0,foot='quay',film=FILM['sea'],marks=copenhagen,roofs=('roofa','slate','roofb','copp','slate','roofd'),big='slate'),
 malmoe=dict(title='Malmö',lat=55.6045,lon=12.9960,mpp=5.0,foot='meadow',film=FILM['canal'],marks=malmoe,roofs=('roofd','roofb','copp'),big='roofd',woods=('oak','bush','gold')),
 berlin=dict(title='Berlin',lat=52.4745,lon=13.4010,mpp=8.2,foot='meadow',film=FILM['canal'],parktrees=0,roofs=('roofb','roofd','brown'),big='roofe',land=dict(grass='straw',park='straw',road='gran')),
 utrecht=dict(title='Utrecht',lat=52.0905,lon=5.1180,mpp=5.6,foot='quay',film=FILM['canal'],marks=utrecht,roofs=('brown','roofb','brown','roofa'),big='roofc',ditch=1.6),
 esbjerg=dict(title='Esbjerg',lat=55.4610,lon=8.4320,mpp=10,foot='sand',film=FILM['tide'],marks=esbjerg,far=70,roofs=('roofb','roofa','roofe'),big='roofe',land=dict(grass='dune',wood='marsh'),surf=1.2),
 bremen=dict(title='Bremen',lat=53.0768,lon=8.8060,mpp=4.0,foot='meadow',film=FILM['tide'],marks=bremen,roofs=('roofa','roofb','roofc','roofd'),big='roofe'),
 ghent=dict(title='Ghent',lat=51.0635,lon=3.6800,mpp=5.2,foot='meadow',film=FILM['canal'],marks=ghent,roofs=('roofb','brown','roofd'),big='roofc',ditch=2.0,land=dict(field='mead',grass='wetg',marsh='marsh')),
 hannover=dict(title='Hannover',lat=52.3570,lon=9.7430,mpp=8.6,foot='meadow',film=FILM['lake'],marks=hannover,roofs=R,big='roofe'),
 odense=dict(title='Odense',lat=55.3890,lon=10.3820,mpp=4.8,foot='marsh',film=FILM['river'],marks=odense,roofs=('roofa','roofd','roofb'),big='roofd',ditch=1.8),
 edinburgh=dict(title='Edinburgh',lat=55.9518,lon=-3.2040,mpp=4.6,foot='quay',film=FILM['canal'],marks=edinburgh,roofs=('slate','stone_','slate','stone_'),big='stone_',land=dict(base='gran',square='rock'),hill=1.1,ditch=1.7),
 gothenburg=dict(title='Gothenburg',lat=57.6900,lon=11.9480,mpp=6.8,foot='meadow',film=FILM['lake'],roofs=('roofd','roofb','copp'),big='roofd',woods=('pine','oak','pine'),land=dict(base='gran'),hill=.5,ditch=1.8),
 leipzig=dict(title='Leipzig',lat=51.2690,lon=12.3400,mpp=15.5,foot='sand',film=FILM['pit'],marks=leipzig,far=60,roofs=R,big='roofe',land=dict(grass='mead',field='field'),woods=('bush','oak','bush')),
 nijmegen=dict(title='Nijmegen',lat=51.8530,lon=5.8600,mpp=7.4,foot='marsh',film=FILM['river'],marks=nijmegen,roofs=NL,big='roofe',far=50),
 aalborg=dict(title='Aalborg',lat=57.0510,lon=9.9240,mpp=5.6,foot='quay',film=FILM['fjord'],marks=aalborg,roofs=('roofd','roofa','roofe'),big='roofe',ditch=2.),
 potsdam=dict(title='Potsdam',lat=52.4090,lon=13.0700,mpp=12.2,foot='meadow',film=FILM['lake'],marks=potsdam,far=36,roofs=('roofd','roofb'),big='roofd',land=dict(grass='straw')),
 kiel=dict(title='Kiel',lat=54.3665,lon=10.1480,mpp=6.0,foot='sand',film=FILM['sea'],far=70,roofs=('roofa','roofb','roofe'),big='roofe',ships=((54.36640,10.1410,150,0),(54.3655,10.1620,170,-18))),
 ribe=dict(title='Ribe',lat=55.3298,lon=8.7588,mpp=3.0,foot='marsh',film=FILM['tide'],marks=ribe,ditch=1.5,roofs=('roofa','roofb','roofa','roofd'),big='roofb',land=dict(grass='wetg',field='marsh',marsh='marsh')),
 eindhoven=dict(title='Eindhoven',lat=51.4405,lon=5.4835,mpp=3.7,foot='meadow',film=FILM['canal'],marks=eindhoven,roofs=('brown','roofe','roofc'),big='roofe',ditch=2.2),
 trondheim=dict(title='Trondheim',lat=63.4300,lon=10.3990,mpp=5.0,foot='snow',film=FILM['fjord'],marks=nidaros,roofs=('rsnow','rsnow','roofb','roofd'),big='rsnow',land=dict(base='snow',grass='snow',park='snow',wood='snow',field='snow',road='quay',square='snow',pitch='snow',marsh='snow'),woods=('pine','pine','oak'),parks=('pine','oak'),hill=.7),
 antwerp=dict(title='Antwerp',lat=51.2215,lon=4.3980,mpp=5.0,foot='quay',film=FILM['tide'],marks=antwerp,far=60,roofs=('roofb','roofc','roofa','brown'),big='roofc'),
 bergen=dict(title='Bergen',lat=60.3945,lon=5.3270,mpp=5.6,foot='quay',film=FILM['fjord'],roofs=('roofe','roofa','roofd','roofe'),big='roofc',land=dict(base='gran',grass='moss',wood='moss'),woods=('pine','pine','bush'),hill=1.6),
 apeldoorn=dict(title='Apeldoorn',lat=52.2352,lon=5.9450,mpp=4.0,foot='meadow',film=FILM['canal'],roofs=NL,big='roofc',ditch=2.4,woods=('oak','gold','pine','oak'),land=dict(wood='heath')),
 vejle=dict(title='Vejle',lat=55.7075,lon=9.5500,mpp=6.0,foot='marsh',film=FILM['fjord'],marks=vejle,roofs=('roofa','roofd','roofb'),big='roofe',hill=1.3,ditch=1.6),
 rostock=dict(title='Rostock',lat=54.1795,lon=12.0880,mpp=5.4,foot='sand',film=FILM['sea'],marks=warnow,far=95,surf=1.3,roofs=('roofa','roofb','roofd'),big='roofe',land=dict(grass='dune'),ships=((54.1790,12.0945,160,80),)),
 amsterdam=dict(title='Amsterdam',lat=52.3725,lon=4.8925,mpp=6.8,foot='quay',film=FILM['canal'],marks=amsterdam,roofs=('brown','brown','roofb','slate'),big='roofc',ditch=1.),
)
