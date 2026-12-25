import sys; sys.path.insert(0,'WORK/wt-studio/kits/look/hands')
from world import *; import numpy as np, cv2
from people import figure, join
S='WORK/lab4/'
def canvas(c): m=np.zeros((844*2,390*2,3),np.uint8); m[:]=c; return m
def fill(m,o,c): cv2.fillPoly(m,[np.round(np.asarray(o)*2*16).astype(np.int32)],c,cv2.LINE_AA,4)
def line(m,o,c,w=1): cv2.polylines(m,[np.round(np.asarray(o)*2*16).astype(np.int32)],True,c,w,cv2.LINE_AA,4)
# a card table in centimetres
e=Eye(at=(0,-28,62),look=(0,14,0),wide=33,sun=(-70,28))
m=canvas((60,110,40))
card=[(-3.15,-4.4),(3.15,-4.4),(3.15,4.4),(-3.15,4.4)]
for at,t in (((-6,30),6),((2,31),-4),((-4,4),8),((1.4,5.2),-7)):
    fill(m,e.shadow([(*q,0.35) for q in Eye._turn(card,at,t)]),(35,70,20)); o=e.flat(card,at,t,.12); fill(m,o[0],(170,170,175)); fill(m,o[-1],(245,250,252))
for i,(x,y,k) in enumerate(((9,12,5),(12.5,17,2),(-13,-4,1))):
    c=e.turned([(1.95,0),(1.95,.33*k)],(x,y)); fill(m,e.shadow(c),(35,70,20)); fill(m,c.body,(40,30,150)); fill(m,c.top,(70,60,210))
    for r in c.rings([.33*j for j in range(1,k)]): line(m,r,(30,20,110))
g=e.turned([(3.2,0),(3.4,1),(3.9,9)],(11,-6)); fill(m,e.shadow(g),(35,70,20)); fill(m,g.body,(190,210,215)); fill(m,g.top,(120,170,215)); print('glass lit from the left',g.left)
for o,l in e.box((-12,20),9,13,3,20): fill(m,o,tuple(int(v*l) for v in (190,120,60)))
# a terrace in metres, a person and a pot
f=Eye(at=(0,-6,2.4),look=(0,1.5,.6),wide=38,sun=(-55,20)); n=canvas((120,160,205))
hz=[(-4,0),(4,0),(4,6),(-4,6)]; fill(n,f.flat(hz,(0,0))[0],(90,130,200))
for x in range(-4,5): line(n,f.p([(x,0),(x,6)]),(70,105,170))
for y in range(0,7): line(n,f.p([(-4,y),(4,y)]),(70,105,170))
spot=f.p([(-.5,1.2)])[0]; h=1.72*f.size((-.5,1.2,0)); P=figure('water',x=float(spot[0]),y=float(spot[1]),h=h,clothes={'shirt':'#d7c23a','jeans':'#3a5a8a'})
allp=join([p['outline'] for p in P],1.); fill(n,f.cast(allp,spot),(60,85,130))
pot=f.turned([(.14,0),(.17,.05),(.22,.34),(.24,.34),(.24,.40)],(.45,1.0)); fill(n,f.shadow(pot),(60,85,130)); fill(n,pot.body,(60,95,190)); fill(n,pot.top,(30,45,70))
for p in P: fill(n,p['outline'],tuple(int(255*v) for v in rgb(p['colour'])[::-1]))
far=f.p([(2,5)])[0]; q=figure('stand',x=float(far[0]),y=float(far[1]),h=1.75*f.size((2,5,0))); a=join([p['outline'] for p in q],1.); fill(n,f.cast(a,far),(60,85,130))
for p in q: fill(n,p['outline'],tuple(int(255*v) for v in rgb(p['colour'])[::-1]))
cv2.imwrite(S+'eye.png',np.hstack([m,np.full((844*2,20,3),255,np.uint8),n]))
x,y=100.,500.; print('back and forth',np.round(e.p([e.on(x,y)])[0],3), 'a card there is',round(6.3*e.size((0,5,0))),'points wide, the dealer\'s',round(6.3*e.size((0,30,0))))
try: f.on(195,-3000)
except ValueError as v: print('ok:',v)
