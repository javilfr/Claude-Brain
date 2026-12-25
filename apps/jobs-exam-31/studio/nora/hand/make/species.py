from model import *
s=Model(700,330,px=3,ground='#cdb183')
C=dict(yarrow='#d99a1c',lavender='#8f6aa8',lichen='#b9c39a',reed='#9a6858',cotton='#fbf3e2',heather='#c4577a',thistle='#5f86a0')
for i,k in enumerate(KINDS):
    sprig(s,k,50+i*98,130,90,C[k],seed=i+3); sprig(s,k,40+i*98,215,55,C[k],seed=i+30); sprig(s,k,80+i*98,220,55,'#d9c39a',seed=i+60,full=.7)
    sprig(s,k,60+i*98,260,42,'#cdb38a',seed=i+90,flat=70)
for i in range(5): dowel(s,30+i*13,310,22,'#d9552b' if i==0 else None)
pin(s,120,310,16,'#d9552b'); 
for i in range(3): goose(s,170+i*60,310,44,i)
for i in range(3): goose(s,370+i*30,310,20,i,i==1)
s.save('/tmp/nora-try/species.png')
