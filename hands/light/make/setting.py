"""setting.py: where everything stands in this one picture (Wast Water, late October, towards evening, looking up the lake to Yewbarrow, Great Gable and Lingmell; the Screes on the right)."""
import math,os,numpy as np
W=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','work/')
EXPOSURE=.78;SUN=5.2;HAZE=(.42,.53,.66);SKY_TINT=(1.0,1.0,1.02)
SUN_FROM=(math.sin(math.radians(-130))*math.cos(math.radians(23)),math.cos(math.radians(-130))*math.cos(math.radians(23)),math.sin(math.radians(23)))
r=np.random.default_rng(8)
CARDS=[dict(png='wood.png',x=-26,y=255,z=0,h=16,haze=.10,tint=(1.02,.97,.9)),
 dict(png='larch3.png',x=-24,y=84,z=1.2,h=10.5,sat=.85,tint=(.95,.85,.8)),
 dict(png='birch.png',x=-17,y=82,z=1.2,h=11.5,sat=.9),
 dict(png='larch2.png',x=-20.5,y=79,z=1.,h=12.5,sat=.9,gain=1.1),
 dict(png='pine.png',x=-13.2,y=77,z=1.2,h=15.5,gain=1.35),
 dict(png='larch1.png',x=-9.3,y=80,z=1.,h=11.5,sat=.9),
 dict(png='p_pine2.png',x=-16.6,y=74,z=.6,h=8,gain=1.15,flip=True),
 dict(png='birch.png',x=-4.6,y=76,z=1.,h=9.2,sat=.95,flip=True),
 dict(png='p_oakred.png',x=-.9,y=74,z=.7,h=6.0,sat=.92,tint=(.70,1.45,.55)),
 dict(png='p_boat.png',x=-4.4,y=65.2,z=-.06,h=5.0,gain=1.15),
 dict(png='p_person.png',x=1.42,y=11.6,z=.045,h=1.62,gain=1.05),
 dict(png='p_bird.png',x=-.12,y=4.9,z=-.008,h=.165,gain=.92)]
REEDS=[(-1.02-.13*(y-3.4)-abs(r.normal())*.28+.05*r.normal(),y,-.2,r.uniform(1.25,1.75)*(.72+.08*y)) for y in r.uniform(3.5,5.2,30)]
Y1,Y2,Y3=(.55,.33,.045),(.42,.17,.035),(.30,.10,.03)
CFG={'phone':dict(near_fell=True,size=(1170,2532),eye=.60,f=.90,horizon=.36,focus=2.2,fstop=16,cards=CARDS,reeds=REEDS,pebbles=W+'peb.npz',slab=W+'slab.npz',slab_at=(0,1.06,.128),slab_rot=(math.radians(11),0,math.radians(1.2)),
 three=[(-.140,.126,.057,.052,.0150,.35,501,2),(.008,.134,.061,.051,.0120,-.25,502,3),(.146,.120,.056,.052,.0145,.6,503,2)],
 rings=[(.35,11.3,.62,.13,.0030),(-1.05,11.0,.55,.13,.0028),(-2.2,10.8,.42,.12,.0024),(-.12,4.9,.62,.11,.0007)],
 slab_leaves=[(.196,.052,.030,2.2,Y1,1)],land=W+'land.npz',flying=(.80,11.45,.80),leaves=[(-.30,2.5,.04,.4,Y1,2),(.25,1.9,.035,1.9,Y2,3),(-.5,3.1,.045,2.6,Y1,4),(-.22,1.42,.036,-.8,Y1,5),(.33,1.36,.034,.7,Y3,6),(.1,3.3,.045,1.0,Y2,7)])}

# the wide picture: the same shore from the same place through a wider lens, everything set out anew
D=[dict(c) for c in CARDS]
for c in D:
    if 60<c['y']<100:c['x']-=15.5 if 'boat' not in c['png'] else 15.
    if c['png']=='wood.png':c['x']=-95;c['y']=270;c['h']=21
D+=[dict(png='larch1.png',x=-39,y=80,z=1.2,h=13,sat=.85,flip=True),dict(png='pine.png',x=-44,y=76,z=1.2,h=14,gain=1.3,flip=True),dict(png='birch.png',x=-49,y=79,z=1.2,h=11,sat=.85),dict(png='larch3.png',x=-52,y=86,z=1.2,h=12,sat=.8,tint=(.95,.85,.8),flip=True),dict(png='p_pine2.png',x=-36,y=74,z=.7,h=8.5,gain=1.1),
 dict(png='larch2.png',x=-57,y=74,z=1.,h=13,sat=.9),dict(png='wood.png',x=-30,y=300,z=0,h=15,haze=.16,tint=(1.,.95,.9),flip=True)]
for c in D:
    if c['png']=='p_person.png':c['x']=3.15;c['y']=11.4;c['h']=1.7
    if c['png']=='p_bird.png':c['x']=-.35;c['y']=5.3;c['h']=.19
RD=[(-2.55-.55*(y-3.4)-abs(r.normal())*.42+.1*r.normal(),y,-.2,r.uniform(1.2,1.75)*(.72+.08*y)) for y in r.uniform(3.5,5.6,46)]
P=CFG['phone'];CFG['desk']=dict(P,size=(2880,1800),f=.95,horizon=.37,cards=D,reeds=RD,pebbles=W+'dpeb.npz',slab=W+'dslab.npz',land=W+'dland.npz',slab_at=(-.30,1.06,.128),bank_shift=-15.5,near_fell=True,flying=(2.5,11.2,.80),
 rings=[(1.9,11.2,.62,.13,.0022),(.3,10.9,.50,.12,.0020),(-1.0,10.6,.34,.10,.0018),(-.35,5.3,.62,.11,.0007)],
 leaves=[(-.9,2.6,.04,.4,Y1,2),(.55,1.55,.036,1.9,Y2,3),(1.0,2.9,.045,2.6,Y1,4),(-.78,1.5,.036,-.8,Y1,5),(.16,1.3,.034,.7,Y3,6),(.75,1.75,.04,1.0,Y1,7),(-1.3,3.4,.045,1.5,Y2,8)])
DEVELOP=1.06          # exposure of the finished picture; EXPOSURE only ties the photographs' own light to the scene's
