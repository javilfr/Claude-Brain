import sys; sys.path.insert(0,'/tmp/nora/above/make')
from marsh import *
night=len(sys.argv)>1
s=Sheet(390,400,px=3,seed=4,cloth='#8f9148',light=SUN,night=night)
if night: s.lamp(150,70,120,'#ffb45a',1.)
s.area(box(-5,-5,400,410),tones(C['meadow'],46),LIE,'long',1.05,8.5)
s.shadow(nora_shadow(84,92,.88)[0],0,1.1,.5,SHADE); nora(s,84,92,88)
nora(s,300,110,150)
for i,p in enumerate(('graze','up','asleep','preen','quarrel','graze')): goose(s,30+i*62,190,-130+17*i,31,p,(-1)**i*(.2+.15*i),i)
for i,p in enumerate(('graze','up','asleep','preen')): goose(s,55+i*92,250,-130+37*i,44,p,(-1)**i*(.2+.2*i),i+7)
for i,(b,F) in enumerate(((.1,1),(.45,.66),(-.35,.85),(.3,.8),(-.1,.95))): goose_fly(s,45+i*72,318,-170+4*i,58,b,(10,4),i,fold=F)
wader(s,35,385,1.1,pose='stand'); wader(s,95,385,1.1,pose='probe'); wader(s,150,385,1.1,pose='rest',flip=True); wader(s,200,385,1.2,'curlew','probe')
pegs(s,300,392,4,1); pegs(s,345,392,0); flag(s,362,392); lantern(s,130,60)
s.save('/tmp/nora/above/tries/t1.png')
