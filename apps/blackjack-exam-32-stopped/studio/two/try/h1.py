import sys; sys.path.insert(0,'/tmp/cards/two/make')
from things import *
import things as t, hand as H, numpy as np
t.reset(); E=Eye(1500,520,90,1500,1500*1.0/1.35); E.put(1)
c=flat.Cloth(-600,600,-220,220,px=2); cloth(c,c.make(lambda c:None))
v,tp,G=H.posed(H.POSE['flat']); print('tip',tp[3],v.min(0),v.max(0),H.base()['head']['lowerarm01.R'])
for i,(p,k) in enumerate((('hit',dict(tip=2,at=(0,60,1),pitch=26)),('flat',dict(tip=3,at=(0,110,45),pitch=0)),('one',dict(tip=2,at=(0,110,8),pitch=6)),('two',dict(tip=3,at=(0,110,8),pitch=6)),('draw',dict(tip=2,at=(0,60,1),pitch=30)))):
    a=k.pop('at'); H.hand(p,(-440+i*220+a[0],a[1],a[2]),turn=14,sleeve={},**k)
lamp(-300,330,470,170,130,14000,aim=(0,50)); lamp(300,-200,700,500,500,1500,colour=(.72,.82,1),aim=(0,0)); air('#8d7a6c',.95)
shoot('/tmp/cards/two/try/h1.png',32)
