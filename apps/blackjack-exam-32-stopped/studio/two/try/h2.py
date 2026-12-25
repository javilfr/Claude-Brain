import sys; sys.path.insert(0,'/tmp/cards/two/make')
from things import *
import things as t, hand as H, numpy as np, views
t.reset(); E=Eye(1500,600,90,1500*4.4,1500); E.put(1)
c=flat.Cloth(-200,200,-90,90,px=5); t.cloth(c,c.make(lambda c:None))
for p,k in (('flat',dict(tip=3,at=(-110,64,40),turn=8)),('one',dict(tip=2,at=(-28,64,9),turn=14,pitch=8)),('hit',dict(tip=2,at=(70,50,.6),turn=30,pitch=13))): H.hand(p,k.pop('at'),sleeve={},**k)
views.light(1.0,0,0); shoot('/tmp/cards/two/try/h2.png',24); t.grade('/tmp/cards/two/try/h2.png')
