"""Nora's Next Job, the marsh at Ribe, 24 December, 8:20: every kind of thing is a function here.
One eye, 1.36 m over the water (it is high) and 1.1 m over the planks, looking level; the horizon is at V.hz. K = points for one metre at a spot:
water there lies at V.hz+1.36*K, a plank at V.hz+1.1*K, and that spot is V.f/K metres away. The glow stands at V.gx."""
import sys,json,math,random
LOOK='TRIALS/looks/exam-35-jobs-studio-1-1798149788/user/Claude-Brain/kits/look'
sys.path[:0]=[LOOK+'/hands']
import numpy as np
from crayon import Sheet,box,oval,tone,curve
from people import figure,pose,A,G,join
from world import ribbon,mix,rgb,noise
OUT='/tmp/nora/first/'; DATA='TRIALS/looks/exam-35-jobs-studio-1-1798149788/user/jobs/data/'
class V: w,h,hz,cx,f,gx,vx=390,844,196,195,536,74,350
EYE=1.36; DECK=.26; TODAY='2026-12-24'
INKS=['#f8bf47','#dc5733','#8cc6de','#23568f','#c0a898','#1c2342']
WOOD='#7a5140'; DARK='#2b2a44'; CREAM='#fdf3da'; NAVY='#1f2d55'; FROST='#e6eef2'; RED='#c93f2a'; GOLD='#ffc94f'
FONT='Overlock'
fy=lambda K,z=0:V.hz+(EYE-z)*K
Kd=lambda y:(y-V.hz)/(EYE-DECK)          # K of a plank at this y
def back_x(x,y1,y0): return V.cx+(x-V.cx)*Kd(y0)/Kd(y1)   # a line that runs away from us over the planks
def lerp(a,b,t):return a+(b-a)*t

# ------------------------------------------------------------ jobs
LEGS=[(138,10,76,64),(20,137,47,40),(132,12,31,26),(24,124,20,13)]
RATE={'EUR/year':1,'EUR/month':12.6,'DKK/month':12*.134,'NOK/year':.086,'SEK/month':12*.09,'GBP/year':1.17}
def jobs():
    J=json.load(open(DATA+'jobs.json')); J=J if isinstance(J,list) else J['jobs']
    for j in J:
        top=j['pay_to']*RATE[j['pay_in']]; a=j['asks']
        if j['state'] in('rejected','missed') or j['deadline']<TODAY: st='over'
        elif j['state']=='applied': st='sent'
        elif j['state']=='interview': st='talking'
        else: st='worth' if top>=52000 and 'home' in j['work'] and not any(w in a for w in('Dutch','Norwegian','Swedish','chartered')) else 'perhaps'
        j['st']=st
    first=['Lübeck','Hamburg','Bergen']; F=[next(j for j in J if j['city']==c and j['st']!='sent') for c in first]
    R=[j for j in J if not any(j is f for f in F)]; R.sort(key=lambda j:(j['st']=='over',j['deadline']))
    return F+R
def spots():                       # the 33 piles behind the first one, nearest first: x, foot, K; four lines, air between
    out=[]
    for n,(a,b,K0,K1) in zip((8,8,9,8),LEGS):
        for i in range(n): t=i/(n-1); K=lerp(K0,K1,t); out.append((lerp(a,b,t),fy(K),K))
    return out
# ------------------------------------------------------------ sky, town, marsh, water
def glow(x,y):                     # colour of the sky; the sun is still under the land, behind the town
    u=V.hz/206; a=np.clip(1-np.hypot((x-V.gx)/(300*u),(y-V.hz)/(120*u)),0,1); v=np.clip(y/V.hz,0,1)
    c=mix(mix('#1d4b8c','#4f9ccb',np.clip(v*1.45,0,1)),'#fbd08a',np.clip((v-.6)*2.1,0,1))
    return mix(c,'#f8733a',np.clip(a*1.2-.1,0,.92)*np.clip((v-.35)*1.7,0,1))
def nightglow(x,y):                # stars above, the last green of the west gone, a thin paler band where the land ends
    v=np.clip(y/V.hz,0,1); return mix(mix('#3f6fb4','#6aa0d6',np.clip(v*1.2,0,1)),'#b9d3e6',np.clip((v-.72)*2.2,0,.8))
def sky(s):
    if s.night:
        s.area(box(0,0,s.w,V.hz+4),nightglow,along=-9,mark=1.5,length=34,rough=0); r=random.Random(5)
        for i in range(int(s.w*V.hz/900)): x,y,q=r.uniform(0,s.w),V.hz*.86*r.random()**1.1,r.random()**5; clear=any(a<x<b and c<y<d for a,b,c,d in STILL); s.area(oval(x,y,.45+.9*q),'#fff3cf',glow=True) if not clear else None
        for x,y,w,h in((V.gx+150,V.hz*.80,260,6),(V.gx-20,V.hz*.90,220,5),(V.w*.8,V.hz*.7,200,5)): s.area(ribbon([(x-w/2,y),(x,y-2),(x+w/2,y+1)],.5,.5,h),'#4a6a9c',rough=.3,soft=2)
        return
    s.area(box(0,0,s.w,V.hz+4),glow,along=-9,mark=1.5,length=34,rough=.05)
    r=random.Random(4)
    u=V.hz/206; g=V.gx
    for x,y,w,h,c in((g+a*u,b*u,w*u,h*u,c) for a,b,w,h,c in((172,178,250,9,'#f0693f'),(250,150,190,6,'#f79a62'),(20,186,210,5,'#ffc15e'),(-20,163,150,5,'#f0a08a'),(230,192,230,4,'#f9a04a'),(60,34,240,9,'#3a70a8'),(290,22,200,8,'#3f78ae'),(90,150,130,3,'#d9583f'))):
        n=9; up=[(x+w*(i/n-.5),y-h*math.sin(math.pi*i/n)**.7*r.uniform(.5,1)) for i in range(n+1)]; dn=[(x+w*(i/n-.5),y+h*.45*math.sin(math.pi*i/n)*r.uniform(.3,1)) for i in range(n,-1,-1)]
        s.area(curve(up,5).tolist()+curve(dn,5).tolist() if hasattr(curve(up,5),'tolist') else up+dn,c,along=-3,rough=.3,soft=2.2,strength=.85)
STILL=[(14,376,40,142)]            # where words stand: no star there
def skein(s,x,y):                  # geese going out from their roost
    for i,(a,b) in enumerate(((0,0),(11,5),(22,9),(34,15),(46,19),(-10,7),(-19,14),(58,26))):
        w=4.6-i*.12; u=(.9,-.3,.6,1,-.5,.4,1,.2)[i]
        s.line([(x+a-w,y+b-w*.5*u),(x+a-w*.35,y+b-w*.35*u-.6),(x+a,y+b)],1.2,DARK,end=1.6); s.line([(x+a,y+b),(x+a+w*.5,y+b-w*.4*u-.5),(x+a+w,y+b-w*.35*u)],1.6,DARK,end=.7)
def poly(s,pts,x,y,k,c,**q): s.area([(x+u*k,y-v*k) for u,v in pts],c,**q)
def ribe(s,x,y,k):                 # cathedral as from the marsh: slate needle, copper roofs, the square brick tower, the spired one behind
    P=lambda p,c,**q:poly(s,p,x,y,k,c,**q)
    r=random.Random(3)
    P([(-46,0),(-46,16),(-37,29),(-28,16),(-28,0)],'#d9ab7c'); P([(-37,29),(-28,16),(-24,16),(-32,29)],'#6fb095'); P([(-31,29),(8,29),(8,13),(-24,13)],'#3f8272')
    P([(-24,0),(8,0),(8,14),(-24,14)],'#8a4a3c'); P([(-28.5,28),(-25.8,56),(-23,28)],'#26304c')
    P([(28,0),(28,40),(41,40),(41,0)],'#c08a68'); P([(26.5,39),(34,66),(42.5,39)],'#7a5a5c'); P([(34.5,65),(42.5,39),(37,39)],'#d98a55')
    P([(24,0),(24,28),(38,34),(50,16),(50,0)],'#d9a578'); P([(24,18),(31,33),(40,33),(29,14)],'#5d9f88')
    P([(6,0),(6,69),(27,69),(27,0)],'#8f3f33'); P([(18,0),(18,69),(27.5,69),(27.5,0)],'#e87a42'); P([(5,68),(28,68),(28,71),(5,71)],'#3d2c3e')
    for a,b in((9,46),(13,46),(20.5,46),(24,46),(11,28),(22,28)): P([(a,b),(a+2.2,b),(a+2.2,b+9),(a+1.1,b+11),(a,b+9)],DARK)
    P([(16,71),(16.7,80),(17.3,71)],DARK)
    hx=-150
    while hx<112:                  # low roofs, no two alike; some kitchens are lit
        w=r.uniform(11,20); h=r.uniform(6,10); g=r.random(); c=r.choice(('#c2502f','#a83f2c','#d96a3c','#8f3a30','#b5482f'))
        if g<.36: P([(hx,0),(hx,h),(hx+w*.35,h+w*.42),(hx+w*.7,h),(hx+w*.7,0)],r.choice(('#efd9b4','#d9774a','#e9b765','#c65b3c'))); P([(hx+w*.35,h+w*.42),(hx+w*.7,h),(hx+w*.95,h),(hx+w*.6,h+w*.42)],c)
        else: P([(hx,0),(hx,h*.7),(hx+w,h*.7),(hx+w,0)],r.choice(('#e6c79c','#b45a3e','#d9a06c'))); P([(hx-1,h*.65),(hx+2,h*1.45),(hx+w-1,h*1.45),(hx+w+1,h*.65)],c)
        for a in(.18,.45): 
            if r.random()<.6: P([(hx+w*a,1.8),(hx+w*a+2.3,1.8),(hx+w*a+2.3,4.6),(hx+w*a,4.6)],GOLD if (lamp:=r.random()<.62) else '#33405e',glow=s.night and lamp)
        if r.random()<.5: P([(hx+w*.6,h*1.4),(hx+w*.6+1.6,h*1.4),(hx+w*.6+1.6,h*1.4+4),(hx+w*.6,h*1.4+4)],'#7a3a34')
        if r.random()<.42: s.tree('bare',x+(hx+w*1.0)*k,y+1,r.uniform(15,24)*k)
        hx+=w*r.uniform(.78,1.0)
def train(s,x,y,w):                # the regional train at the halt on the dyke, a lamp, a shelter
    for i in range(2):
        a=x+i*w*.5; b=a+w*.485
        s.area([(a+(3 if i==0 else 0),y-13),(b-(3 if i else 0),y-13),(b,y-6 if i else y-13),(b,y-1),(a,y-1),(a,y-6 if i==0 else y-13)],'#f1ead8',edge=.5)
        s.area(box(a+1,y-3.6,w*.48-2,1.8),'#2f86a8'); s.area(box(a+5,y-10.6,w*.485-10,4.6),'#27355c')
        for q in range(6): s.area(box(a+6+q*(w*.485-12)/6,y-10.2,(w*.485-12)/6-1.2,3.8),GOLD if q not in(2,) else '#ffe6a4',glow=s.night)
        for q in(.16,.8): s.area(oval(a+w*.485*q,y,1.9),DARK)
    s.line([(x+w+9,y+1),(x+w+9,y-18)],1.1,DARK); s.area(oval(x+w+9,y-18.5,2.3),'#ffe9a8')
    s.area([(x+w+14,y+1),(x+w+14,y-10),(x+w+30,y-12),(x+w+30,y+1)],'#5a4a58'); s.area(box(x+w+17,y-7.5,9,5),GOLD,glow=s.night)
def land(s):                       # the far shore, the dyke with its steps on the right, pollard willows, a planted swale and a path staked out
    r=random.Random(9); y0=V.hz; W=V.w; k=V.hz/206
    s.area(box(0,y0-1,W,20*k),lambda x,y:mix('#a9713d','#7a4632',np.clip((y-y0)/18/k+.3*np.sin(x/31),0,1)),along=1,length=20)
    for i in range(int(34*W/390)):
        y=y0+r.uniform(1,17)*k; x=r.uniform(-10,W+10); w=r.uniform(20,60)*(.4+(y-y0)/12/k); s.area(ribbon([(x-w,y),(x,y-.7),(x+w,y+.3)],.4,.4,1+(y-y0)/6/k),r.choice(('#d9a04a','#7f8f42','#e9bf78','#8a4a34','#cfd9d6','#5f7f4a')),along=1)
def willow(s,x,y,h,seed=1):        # pollarded: a thick short trunk, a knobbed head, one winter's rods straight up, rust in the light
    r=random.Random(seed); w=h*.13; t=y-h*.42
    s.area([(x-w*.75,y),(x-w*.5,t),(x-w*.95,t-h*.07),(x-w*.3,t-h*.12),(x+w*.5,t-h*.1),(x+w*.95,t-h*.05),(x+w*.5,t),(x+w*.8,y)],'#3f2f42',along=85); s.line([(x-w*.6,y),(x-w*.45,t)],w*.35,'#e88a4a',end=w*.2)
    L=[]
    for i in range(30):
        a=r.uniform(-1.05,1.05); l=h*r.uniform(.42,.6)*(1-.22*abs(a)); u=x+w*.9*a
        L.append(([(u,t-h*.05),(u+l*.35*a,t-l*.55),(u+l*.62*a,t-l)],max(.6,h*.013),r.choice(('#c9552b','#e8893f','#8f3a2c','#f2a850','#5a3340')),.3))
    s.strokes(L)
def dyke(s,x0,top,foot):           # rises from x0 to the right edge; steps, a path of pegs and tape, the regional train behind its crown
    W=V.w; S=[(x0,foot),(x0+(W-x0)*.45,lerp(foot,top,.72)),(x0+(W-x0)*.7,top+2),(W+9,top)]
    s.area(S+[(W+9,foot+70),(x0-30,foot+22)],lambda x,y:mix(mix('#a9a65a','#4f6f5a',np.clip((y-top)/(foot-top+30)+.25*np.sin(x/9+y/6),0,1)),'#dfe9f0',np.clip(.40+.26*noise(*x.shape,(3*s.px,4*s.px),5,3),0,.6)),along=-18,rough=.2)
    r=random.Random(12); L=[]
    for i in range(420):
        x=r.uniform(x0-20,W); y0=np.interp(x,[p[0] for p in S],[p[1] for p in S]); y=lerp(y0+2,foot+60,r.random()); L.append(([(x,y),(x+1,y-3),(x+3,y-6)],.8,r.choice(('#c9c07a','#4f6a4f','#f0c88a',FROST,FROST,'#ffffff')),.3))
    s.strokes(L); s.line(S,1.4,'#ffc27a')
    a,b=x0+(W-x0)*.80,top+3; n=11
    for i in range(n):             # the steps she would have drawn: grey-gold slabs, each a little lower and a little broader
        u=i/(n-1); y=lerp(b,foot+34,u**1.35); w=lerp(8,30,u)+r.uniform(-1,1); h=lerp(1.6,5.2,u); x=a+7*math.sin(u*2.6)-u*17+r.uniform(-.6,.6)
        s.area([(x,y),(x+w,y+.4),(x+w+h*.4,y+h),(x-h*.4,y+h)],('#d8b893','#c9ab92','#e3c6a0')[i%3],edge=.3); s.area([(x-h*.4,y+h),(x+w+h*.4,y+h),(x+w+h*.4,y+h*1.45),(x-h*.4,y+h*1.45)],'#4d5a4c')
def water(s,y1):                   # turns over the sky and the town, and lies in long low swells
    k=V.hz/206; y0=V.hz+15*k; s.mirror(y0,y1,tint='#5f9fc6',still=.8,depth=.32,squash=min(1,(y0-3)/(y1-y0)))   # squash: the sky is not turned over twice
    r=random.Random(11); L=[]
    for i in range(int(620*V.w/390)):
        K=11+300*r.random()**1.6; y=fy(K)
        if not y0<y<y1: continue
        x=r.uniform(-10,V.w+10); w=K*r.uniform(.05,.26)+2; g=max(0,1-abs(x-V.gx)/(90+K*.4))*max(0,1-K/250)
        c=r.choice(('#ffc36a','#ff9a4f','#ffe2a6')) if r.random()<g*1.1 else r.choice(('#2f6da6','#1f4f8a','#8cc6de','#3f86b8','#c9e2ea'))
        L.append(([(x-w,y),(x-w*.3,y-K*.008),(x+w*.4,y+K*.004),(x+w,y)],K*r.uniform(.004,.011)+.45,c,.3))
    s.strokes(L)
def tufts(s,seed,pts,h,col=('#8a4f2c','#c98a42','#e9c47c','#a3682f')):   # frosted grass and reed on a bank
    r=random.Random(seed); L=[]
    for x,y,k in pts:
        for i in range(9):
            a=r.uniform(-.55,.4); l=h*k*r.uniform(.5,1); u=x+r.uniform(-6,6)*k
            L.append(([(u,y+r.uniform(-1,2)),(u+a*l*.3,y-l*.6),(u+a*l,y-l)],1.5*k+.3,r.choice(col+(FROST,)),.3))
    s.strokes(L)

# ------------------------------------------------------------ stakes
def ripple(s,x,y,w,K):
    for a,b,c in((1.6,.0,'#fff0cf'),(2.5,.035*K,'#bfe0ea')): s.line([(x-w*a,y+b),(x-w*.3,y+b+K*.012),(x+w*a,y+b)],max(.5,K*.011),c,end=.3)
def back(s,x,y,w,h,c=DARK,seed=1): # what stands in water is given back, broken by the ripple
    r=random.Random(seed); v=0
    while v<h:
        d=max(1.2,h*.05*(1+v/h)); k=1-.45*v/h; o=r.uniform(-.25,.25)*w*(.3+v/h)
        s.area([(x-w*.5*k+o,y+v),(x+w*.5*k+o,y+v),(x+w*.5*k+o,y+v+d*.86),(x-w*.5*k+o,y+v+d*.86)],c,rough=.2,strength=.8-.4*v/h,along=0); v+=d*1.12
def stake(s,x,y,K,high,wide=.13,lean=0,seed=1,broken=False,dry=False):
    """a round oak pile: x, y where it goes into the water, high in metres; lit from the right, wet below, frost on its head"""
    w=wide*K; h=high*K; r=random.Random(seed); X=lambda v:x+lean*K*v
    q=lambda u,v:(X(v/h)+u*w,y-v)
    top=[q(-.5,h),q(-.2,h+w*.16),q(.25,h+w*.12),q(.5,h-w*.03)] if not broken else [q(-.5,h*.82),q(-.25,h*1.04),q(-.05,h*.86),q(.18,h),q(.32,h*.7),q(.5,h*.76)]
    if not dry: back(s,x,y,w,min(h*.95,K*1.5),'#2a2f52',seed)
    s.area([q(-.52,0)]+top+[q(.52,0)],WOOD,along=88,edge=.5 if K>12 else 0)
    if K>9:
        s.area([q(-.5,0),q(-.48,h*.97 if not broken else h*.8),q(-.2,h*.98),q(-.18,0)],'#f59a55',along=88)
        s.area([q(.2,0),q(.2,h*.97 if not broken else h*.7),q(.48,h*.97 if not broken else h*.74),q(.5,0)],'#46324a',along=88)
        s.area([q(-.54,0),q(-.52,h*.16),q(.53,h*.16),q(.54,0)],'#38344e',along=88)                       # wet: as high as the last tide
        s.area([q(-.53,h*.15),q(0,h*.145),q(.53,h*.15),q(.53,h*.18),q(.2,h*.172),q(-.2,h*.186),q(-.53,h*.175)],'#6f7f4a',along=0)
    if K>60:
        for i in range(7): u=r.uniform(-.42,.42); v=r.uniform(.25,.8)*h; l=h*r.uniform(.08,.22); s.line([q(u,v),q(u+.04,v+l*.5),q(u,v+l)],.9,'#3a2836',end=.4)
    if not broken: s.area([q(-.52,h-w*.1),q(-.2,h+w*.2),q(.28,h+w*.17),q(.53,h-w*.12),q(.3,h-w*.02),q(-.2,h)],FROST,along=0)
    if not dry: ripple(s,x,y,w,K)
HIGH=dict(worth=1.24,perhaps=.68,sent=.86,talking=1.02,over=.3)
def job(s,x,y,K,state='worth',seed=1):
    """one of the 34; the better the job, the taller. sent: a mooring rope is tied to it; talking: a gull sits on it; over: broken off"""
    r=random.Random(seed); high=HIGH[state]*r.uniform(.94,1.06); w=max(2.6,.12*K)/K; stake(s,x,y,K,high,w,r.uniform(-.03,.03),seed,state=='over'); t=y-high*K; w*=K
    if state=='sent':
        for i in range(3): s.line([(x-w*.62,t+(.2+.045*i)*K),(x,t+(.225+.045*i)*K),(x+w*.62,t+(.2+.045*i)*K)],max(1,.034*K),('#f3dcae','#fff3d6','#d9b57c')[i])
        s.line([(x+w*.5,t+.25*K),(x+w*1.1,t+.4*K),(x+w*.9,t+.62*K)],max(.9,.028*K),'#f3dcae')
    if state=='talking': gull(s,x,t-.02*K,max(7,.42*K))
def gull(s,x,y,w):                 # black-headed gull in winter, looking to the light
    k=w/40; P=lambda p,c,**q:s.area(curve([(x+a*k,y-b*k) for a,b in p+p[:1]],4),c,**q)
    for a in(-2,3): s.line([(x+a*k,y),(x+a*k,y-6*k)],max(.6,1.3*k),'#d9482f')
    P([(-13,9),(-6,5),(6,5),(15,11),(24,13),(12,18),(-2,20),(-11,20)],'#ffffff',edge=.5); P([(-7,17),(4,19),(14,16),(26,14),(14,10),(0,10)],'#9fb4c9'); P([(16,15),(28,15),(24,12),(14,11.5)],DARK)
    P([(-17,21),(-12,27),(-6,24),(-6,17),(-13,15)],'#ffffff',edge=.4); P([(-16,21),(-24,19.5),(-16,18)],'#d9482f'); P([(-8,22),(-7,20),(-9,19.5)],DARK); s.area(oval(x-13*k,y-22.5*k,max(.35,.8*k)),DARK)
def lantern(s,x,y,h,lit=True):     # a storm lantern: foot at y
    w=h*.42; s.area(oval(x,y-h*.4,h*.95,h*.95),'#ffb13f',soft=h*.3,strength=.5,over=True) if lit else None
    s.line([(x-w*.6,y-h*.62),(x-w*.55,y-h*.98),(x,y-h*1.16),(x+w*.55,y-h*.98),(x+w*.6,y-h*.62)],1.3,DARK)
    for m in(-1,1): s.line([(x+m*w*.46,y-h*.16),(x+m*w*.63,y-h*.36),(x+m*w*.6,y-h*.62),(x+m*w*.3,y-h*.76)],max(1.6,h*.022),'#8a3428')      # the air tubes at its sides
    s.area([(x-w*.42,y-h*.2),(x-w*.52,y-h*.4),(x-w*.36,y-h*.66),(x+w*.36,y-h*.66),(x+w*.52,y-h*.4),(x+w*.42,y-h*.2)],GOLD if lit else '#9fb9c6',edge=.7)
    if lit: s.area(oval(x,y-h*.4,w*.3,h*.17),'#ffe58a',glow=True); s.area(curve([(x-w*.16,y-h*.24),(x-w*.17,y-h*.36),(x,y-h*.56),(x+w*.16,y-h*.36),(x+w*.14,y-h*.24),(x-w*.16,y-h*.24)],4),'#fff8df',glow=True)
    s.area([(x-w*.6,y),(x-w*.5,y-h*.2),(x+w*.5,y-h*.2),(x+w*.6,y)],'#b8402c',edge=.7); s.area([(x-w*.42,y-h*.66),(x-w*.2,y-h*.85),(x+w*.2,y-h*.85),(x+w*.42,y-h*.66)],'#b8402c',edge=.7); s.line([(x-w*.5,y-h*.05),(x-w*.42,y-h*.19)],1.4,'#ff9a5f')
    for a in(-.3,.3): s.line([(x+w*a,y-h*.2),(x+w*a*1.2,y-h*.42),(x+w*a*.9,y-h*.66)],.8,DARK)
# ------------------------------------------------------------ what a city lays on a board
def gate(s,x,y,k):                 # Luebeck, the Holsten Gate, field side: x middle, y foot, k points for a unit; 100 units wide
    P=lambda p,c,**q:poly(s,p,x,y,k,c,**q)
    P([(-20,0),(-20,58),(-14,58),(-14,68),(-9,68),(-9,77),(-4,77),(-4,84),(4,84),(4,77),(9,77),(9,68),(14,68),(14,58),(20,58),(20,0)],'#a5412c')
    for m in(-34,34):
        P([(m-17,0),(m+17,0),(m+17,55),(m-17,55)],'#b34a2f',along=88); P([(m+5,0),(m+17,0),(m+17,55),(m+7,55)],'#e07a46',along=88); P([(m-17,0),(m-10,0),(m-10,55),(m-17,55)],'#743043',along=88)
        P([(m-20,54),(m+20,54),(m+9,76),(m+1.2,112),(m-1.2,112),(m-9,76)],'#33405f',along=80); P([(m+6,54),(m+20,54),(m+9,76),(m+1.2,112),(m+3,76)],'#7387a5',along=80); P([(m-.6,111),(m,122),(m+.6,111)],DARK)
        for v in(20,38): P([(m-17,v),(m+17,v),(m+17,v+2),(m-17,v+2)],'#f0cf9c')
        for a in(-11,-1,8): P([(m+a,44),(m+a+3,44),(m+a+3,50),(m+a+1.5,52),(m+a,50)],DARK)
    P([(-20,20),(20,20),(20,22),(-20,22)],'#f0cf9c'); P([(-20,38),(20,38),(20,40),(-20,40)],'#f0cf9c')
    for b,n in((25,6),(43,6)):
        for i in range(n): a=-17+i*5.9; P([(a,b),(a+3.4,b),(a+3.4,b+7),(a+1.7,b+10),(a,b+7)],CREAM if i%2 else '#3a2a40')
    for a,b in((-11,59),(-1.5,59),(8,59),(-6,69),(3,69)): P([(a,b),(a+3.4,b),(a+3.4,b+6),(a+1.7,b+8),(a,b+6)],CREAM)
    P([(-9,0),(-9,9),(-5,15),(0,17),(5,15),(9,9),(9,0)],DARK); P([(-5,0),(-4,9),(0,12),(4,9),(5,0)],GOLD)
def bryggen(s,x,y,k,n=5):          # Bergen: gables shoulder to shoulder; x left, y foot, each 20 units wide
    r=random.Random(2)
    for i in range(n):
        c=('#c8402c','#eab14b','#f3e8d2','#a93428','#dd7a42','#c8402c')[i]; h=(30,28,31,33,29,30)[i]; u=i*20
        P=lambda p,c,**q:poly(s,[(a+u,b) for a,b in p],x,y,k,c,**q)
        P([(0,0),(0,h),(9.5,h+16),(19,h),(19,0)],c,along=0); P([(-1,h-1),(9.5,h+18.5),(20,h-1),(18,h-1),(9.5,h+14.5),(1,h-1)],'#5a463f')
        for b in(9,20):
            for a in(2.5,8,13.5): P([(a,b),(a+3.4,b),(a+3.4,b+6),(a,b+6)],'#f7ecd4' if i in(0,3) else '#33405f')
        P([(8,h+1),(11,h+1),(11,h+7),(8,h+7)],'#33405f')

# ------------------------------------------------------------ the four kinds, lying on the planks at three places
# near edge at y1 from x0 to x1, far edge at y0; t: a slight turn. words: left x and first baseline
PLACE={1:dict(xl=44,xr=284,y1=711,y0=602,t=-2.5,words=(76,648),city=27,line=17),
       2:dict(xl=220,xr=386,y1=500,y0=428,t=2,words=(221,449),city=18,line=15),
       3:dict(xl=230,xr=387,y1=592,y0=522,t=-2,words=(233,546),city=18,line=15)}
def ground(x,y): K=Kd(y); return (x-V.cx)/K,V.f/K                      # a spot of the picture -> metres on the planks, and back
def seen(X,D): K=V.f/D; return V.cx+X*K,V.hz+(EYE-DECK)*K
def rect(xl,xr,y1,y0,t=0,along=False): # what lies flat: near edge from xl to xr at y1, far edge at y0, turned by t degrees; along: it lies as the planks run
    (a,D1),(b,_)=ground(xl,y1),ground(xr,y1); D0=ground(0,y0)[1]; k=(V.vx-V.cx)/V.f*(D0-D1) if along else 0
    P=[(a+k,D0),(b+k,D0),(b,D1),(a,D1)]; cx=sum(p[0] for p in P)/4; cy=sum(p[1] for p in P)/4; c,s_=math.cos(math.radians(t)),math.sin(math.radians(t))
    return [seen(cx+(x-cx)*c-(y-cy)*s_,cy+(x-cx)*s_+(y-cy)*c) for x,y in P]
def sheet_on(p): q=PLACE[p]; return rect(q['xl'],q['xr'],q['y1'],q['y0'],q['t'])
def on(Q,u,v):                     # u to the right, v towards us, both 0..1, on such a sheet
    (a,b,c,d)=[np.array(k,float) for k in Q]; p=(a*(1-u)+b*u)*(1-v)+(d*(1-u)+c*u)*v; return float(p[0]),float(p[1])
SHADE='#2b3468'
def under(s,Q,d=4): s.area([(x+d*2.2,y+d*.75) for x,y in Q],SHADE,soft=1.6,strength=.68,over=True)   # long and blue, away from the glow
def stone(s,x,y,w): s.area(oval(x+w*.18,y+w*.08,w*.62,w*.3),SHADE,soft=1.5,strength=.6,over=True); s.stone('granite',x,y-w*.2,w*.5,w*.33,shadow=False)
def paper(s,Q,c='#fbf1da',thick=2.5):   # warm along its left edge, cooler to the right, frost on the far one
    x0,x1=min(q[0] for q in Q),max(q[0] for q in Q); s.area([(x,y+thick) for x,y in Q],'#a98a72',edge=.5)
    s.area(Q,lambda x,y:mix(mix('#ffd592',c,np.clip((x-x0)/(x1-x0)*4.5,0,1)),mix(c,'#c3cbe4',.55),np.clip((x-x0)/(x1-x0)*1.5-.55,0,1)),along=1,length=26,edge=.6)
    s.line([Q[3],Q[0]],2,'#ffb35c',smooth=False); s.line([Q[0],Q[1]],1.5,FROST,smooth=False)
def letter(s,p):                   # the letter she is writing, on the folder it goes into with her drawings; a stone holds it down
    Q=sheet_on(p); under(s,Q); paper(s,Q,'#2f6f66',4 if p==1 else 3); w=Q[2][0]-Q[3][0]
    s.line([on(Q,.03,.04),on(Q,.97,.04),on(Q,.97,.95),on(Q,.03,.95),on(Q,.03,.04)],.7,'#8fc0a8',smooth=False)
    L=[on(Q,.05,.06),on(Q,.95,.085),on(Q,.945,.93),on(Q,.045,.9)]; under(s,L,1.6); paper(s,L,'#fdf4de',1.2)
    for i in range(2 if p==1 else 0):   # what is written so far
        a=.80+.1*i; n=(.60,.33)[i]; r=random.Random(i); s.line([on(L,.10+n*k/40,a+.022*math.sin(k*1.9+r.random()*2)*(1 if k%7 else 0)) for k in range(41)],.9,'#5d6f9c')
    e=on(L,.46 if p==1 else .66,.915); pen(s,(e[0]+w*.21,e[1]+w*.045),e)
    stone(s,*on(Q,.985,.985),w*.12)
def pen(s,a,b):                    # a fountain pen, dark blue, its nib on the line
    d=np.array(b)-a; l=np.hypot(*d); d=d/l; n=np.array([-d[1],d[0]]); a=np.array(a,float); b=np.array(b,float); m=b-d*l*.17; f=lambda q:[tuple(k) for k in q]
    s.area(f([a+n*3+[4,3],m+n*3+[4,3],b+[2,2],m-n*3+[4,3],a-n*3+[4,3]]),SHADE,strength=.55,over=True)
    s.area(ribbon(f([a,a+d*l*.4,m]),l*.085,l*.085,l*.125),'#23407c',edge=.6); s.line(f([a-n*1.2,m-n*1.2]),1,'#9fc4e6'); s.area(f([m+n*l*.035,b,m-n*l*.035]),'#f0c052',edge=.5); s.line(f([a+d*l*.43-n*l*.055,a+d*l*.43+n*l*.055]),1.7,GOLD)
def stamp(s,p,draw=None):          # the stamp carries the city; without one, a gull over water
    Q=sheet_on(p); u0,u1,v0,v1=(.70,.925,.12,.62) if p==1 else (.76,.93,.14,.80)
    if draw is None and p==1: u0=.745; v1=.52
    e=[]; n=8
    for (ua,va),(ub,vb) in (((u0,v0),(u1,v0)),((u1,v0),(u1,v1)),((u1,v1),(u0,v1)),((u0,v1),(u0,v0))):
        for i in range(n): 
            k=.012; e+=[on(Q,lerp(ua,ub,i/n),lerp(va,vb,i/n)),on(Q,lerp(ua,ub,(i+.5)/n)+(k if ua==ub==u0 else -k if ua==ub else 0),lerp(va,vb,(i+.5)/n)+(k*2 if va==vb==v0 else -k*2 if va==vb else 0))]
    s.area(e,'#fffaf0',edge=.5,edge_colour='#8a6a58')
    def flat(t):
        t.area(box(0,0,110,130),'#6fb8dc' if draw else '#f2a75a',along=0)
        if draw: draw(t)
        else: t.area(box(0,84,110,46),'#2c6f9e',along=0); gull(t,58,84,66)
    s.onto([on(Q,u0+.017,v0+.045),on(Q,u1-.017,v0+.045),on(Q,u1-.017,v1-.045),on(Q,u0+.017,v1-.045)],flat,110,130)
def sketch(s,p):                   # her plan of the schoolyard, half still paper: school, trees, paving, sand and play; the pencil where it stopped
    Q=sheet_on(p); under(s,Q); paper(s,Q,'#fdf7e6',1.5); u0=.63 if p==1 else .75; r=random.Random(5)
    def flat(t):
        P='#33466f'; t.area([(4,4),(96,4),(96,26),(34,26),(34,52),(4,52)],'#e0805d',edge=1.6); t.area([(34,26),(96,26),(96,62),(34,62)],'#f0dcae',edge=.8)
        for i in range(6): t.line([(34+i*12,26),(34+i*12,62)],.8,'#c9a877')
        for i in range(3): t.line([(34,38+i*12),(96,38+i*12)],.8,'#c9a877')
        t.area(oval(74,82,18,13),'#f2c04e',edge=1.4); t.line([(66,86),(74,74),(82,86)],1.8,RED,smooth=False); t.line([(74,74),(74,86)],1.4,RED)
        for x,y,q in((18,72,14),(46,76,11),(22,97,10),(84,44,8),(50,46,8)):
            t.area(oval(x,y,q),'#8fbb58',edge=1.6,edge_colour='#2f5a3c')
            for i in range(7): a=i*.9+r.random()*.2; t.line([(x,y),(x+q*.88*math.cos(a),y+q*.88*math.sin(a))],.9,'#2f5a3c')
        t.line([(40,98),(62,104),(92,100)],1.2,'#8a93a8')
    s.onto([on(Q,u0,.06),on(Q,.955,.06),on(Q,.955,.95),on(Q,u0,.95)],flat,100,108)
    a,b=on(Q,.99,-.03),on(Q,.99,1.03); s.area(ribbon([a,b],6,8),'#efe0bd',edge=.7); s.line([(a[0]-1.5,a[1]),(b[0]-2,b[1])],1.6,'#ffd9a0'); s.area(oval(b[0],b[1],4,2.7),'#c9ad80',edge=.6)
    w=Q[2][0]-Q[3][0]; e=on(Q,u0+.07,.93); pencil(s,(e[0]-w*.17,e[1]+w*.055),e)
def pencil(s,a,b,c='#f3b52f'):     # from its end a to its point b
    d=np.array(b)-a; l=np.hypot(*d); d=d/l; n=np.array([-d[1],d[0]])*2.3; a=np.array(a,float); m=np.array(b)-d*7
    s.area([tuple(k) for k in(a+n+[3,3],m+n+[3,3],m-n+[3,3],a-n+[3,3])],SHADE,strength=.5,over=True)
    s.area([tuple(k) for k in(a+n,m+n,m-n,a-n)],c,edge=.6); s.area([tuple(k) for k in(m+n,np.array(b),m-n)],'#f0d2a8',edge=.4); s.line([tuple(b-d*2.4),tuple(b)],1.6,DARK); s.line([tuple(a),tuple(a+d*4)],4.4,RED)
SCREEN={1:72,2:62,3:63}; HINGE={1:.64,2:.40,3:.54}
def lid(p): Q=sheet_on(p); return on(Q,.04,HINGE[p]),on(Q,.96,HINGE[p]),Q
def tile(p,u0,u1,v0,v1):           # a part of the lit screen, its four corners
    l,r_,_=lid(p); h=SCREEN[p]; f=lambda u,v:(lerp(l[0],r_[0],u)+1.5,lerp(l[1],r_[1],u)-h+4+(h-9)*v); return [f(u0,v0),f(u1,v0),f(u1,v1),f(u0,v1)]
def talk(s,p):                     # her own computer, the call open and nobody there yet but herself in the small picture
    l,r_,Q=lid(p); h=SCREEN[p]; B=[l,r_,on(Q,1,1),on(Q,0,1)]; under(s,B,6)
    s.area([(a,b+3) for a,b in B],'#4c5878',edge=.5); s.area(B,lambda x,y:mix('#e8f1f4','#8c9cbc',np.clip((y-l[1])/(B[2][1]-l[1])*1.1,0,1)),edge=.6,along=0); L=[]
    for i in range(4):
        for j in range(12): L.append(([on(B,.07+.072*j,.12+.135*i),on(B,.07+.072*j+.055,.12+.135*i)],3.4 if p==1 else 2.4,'#33405f',3.4 if p==1 else 2.4))
    s.strokes(L); s.area([on(B,.36,.70),on(B,.64,.70),on(B,.65,.93),on(B,.35,.93)],'#a9b8cf',edge=.4)
    m=(l[0]+r_[0])/2; s.area(oval(m,l[1]-h*.5,(r_[0]-l[0])*.62,h*.8),'#8fd3ee',soft=7,strength=.30,over=True)
    s.area([(l[0]-3,l[1]-h),(r_[0]+3,r_[1]-h),(r_[0]+1,r_[1]+1.5),(l[0]-1,l[1]+1.5)],'#1f2a4a',edge=.8); s.area(tile(p,.0,.988,0,1),lambda x,y:mix('#fffef4','#bfe6f2',np.clip((x-l[0])/(r_[0]-l[0])*.75+(y-l[1]+h)/h*.3,0,1)),along=0,rough=.05,glow=True)
    s.line([(l[0]-3,l[1]-h),(r_[0]+3,r_[1]-h)],1.4,FROST); s.line([(l[0]-3,l[1]-h),(l[0]-1,l[1]+1)],1.6,'#ffb35c')
    s.onto(tile(p,.76,.985,.12,.88),lambda t:(t.area(box(0,0,60,70),'#4f9cc4',glow=True),selfie(t,30,70,1.05)),60,70)
def selfie(t,x,y,k):               # herself as the camera sees her: the cap, the braid, the red coat
    P=lambda p,c,**q:t.area(curve([(x+a*k,y-b*k) for a,b in p+p[:1]],5),c,glow=True,**q)
    P([(-24,-4),(-21,12),(-9,19),(9,19),(21,12),(24,-4)],'#cf432c',edge=.8); P([(-10,14),(-9,22),(9,22),(10,14),(0,10)],'#eeb03c',edge=.6); P([(-10,30),(-9,22),(0,17),(9,22),(10,30),(9,42),(-9,42)],'#f3b78e',edge=.7)
    P([(-11,38),(-12,46),(0,55),(12,46),(11,38),(0,41)],'#f3e5c6',edge=.7); t.line([(x-10*k,y-42*k),(x,y-44.5*k),(x+10*k,y-42*k)],2.4*k,'#23568f',glow=True); t.area(oval(x,y-55*k,4*k),'#23568f',glow=True)
    P([(10,37),(14,26),(13,12),(9,12),(10,26)],'#6b3a2a'); 
    for a in(-4,4): t.area(oval(x+a*k,y-32*k,1.3*k,1.6*k),DARK)
    t.line([(x-4*k,y-24.6*k),(x,y-23*k),(x+4*k,y-24.6*k)],1.4*k,'#a8452f'); t.line([(x,y-31*k),(x+1.2*k,y-27.8*k),(x-.6*k,y-27.6*k)],.8*k,'#b9694a')
def lay_bergen(s,p=3):               # laid on the screen: the wooden gables and the fjord behind them, she small in the corner
    def flat(t):
        t.area(box(0,0,60,70),'#f6b57a',glow=True); t.area([(0,40),(12,20),(24,30),(40,10),(60,28),(60,48),(0,48)],'#3f6f96',glow=True); t.area([(36,15),(40,10),(47,16.5),(41,19)],'#f4f7f6',glow=True)
        bryggen(t,1,52,.96,3); t.area(box(0,52,60,18),'#2f7fae',glow=True); t.line([(4,58),(28,58)],1.4,'#f6c98a',glow=True); t.line([(20,64),(50,64)],1.2,'#bfe2ee',glow=True)
    s.onto(tile(p,.76,.985,.12,.88),flat,60,70)
def message(s,p):                  # a writing pad with the line she has begun, a red pen, her telephone
    Q=sheet_on(p); under(s,Q); paper(s,Q,'#fffaf0',5); a,b=on(Q,0,0),on(Q,1,0); s.area([a,b,on(Q,1,.09),on(Q,0,.09)],'#2c6f94',edge=.5)
    for i in range(3): s.line([on(Q,.05,.42+.2*i),on(Q,.62 if i<2 else .4,.42+.2*i)],.6,'#a9c4d6')
    z=0 if p==1 else .045; K=[on(Q,.76+z,.2),on(Q,.93+z,.2),on(Q,.95+z,.9),on(Q,.75+z,.9)]; under(s,K,2); s.area([(x,y+2) for x,y in K],DARK); s.area(K,'#26314f',edge=.6); s.area([on(K,.06,.07),on(K,.94,.07),on(K,.94,.93),on(K,.06,.93)],'#7fbfe0',glow=True)
    s.area([on(K,.14,.2),on(K,.72,.2),on(K,.72,.4),on(K,.3,.4),on(K,.14,.5)],'#ffffff',glow=True); s.area([on(K,.3,.58),on(K,.86,.58),on(K,.86,.86),on(K,.72,.77),on(K,.3,.77)],'#d8f0b0',glow=True)
    pencil(s,on(Q,.66,1.12),on(Q,.52,.72),RED)
KIND=dict(letter=letter,sketch=sketch,talk=talk,message=message)
def width_of(p): Q=sheet_on(p); return Q[2][0]-Q[3][0]
def spot_of(kind,p):               # where the words of a kind stand: x, first baseline, width
    q=PLACE[p]; x,y=q['words']; w=width_of(p)
    if kind=='talk': f=tile(p,.035,.745,0,1); return f[0][0],f[0][1]+q['city']*.84,f[1][0]-f[0][0]
    if kind=='sketch' and p==1: x-=10; y-=6
    Q=sheet_on(p); u={'letter':.69 if p==1 else .75,'sketch':.62 if p==1 else .745,'message':.75 if p==1 else .79}[kind]; return x,y,min(on(Q,u,.12)[0],on(Q,u,.65)[0])-x-4
def wide(text,size,weight=900):
    from PIL import ImageFont; from world import font; return ImageFont.truetype(font(FONT,weight),200).getlength(text)*size/200
def city_size(kind,p): return round(min(PLACE[p]['city'],PLACE[p]['city']*(spot_of(kind,p)[2]-1)/wide('Copenhagen',PLACE[p]['city'])),1)
def told(s,kind,p,city,*rows):
    q=PLACE[p]; x,y,w=spot_of(kind,p); s.words(city,(FONT,900),city_size(kind,p),x,y,NAVY)
    for i,t in enumerate(rows): s.words(t,(FONT,700),q['line'],x,y+q['line']*(1.02 if kind=='talk' and p>1 else 1.08)*(i+1)+1,'#5a2f36')
def lay_gate(s,p=1): stamp(s,p,lambda t:(t.area(box(0,112,110,18),'#7c9a4c'),gate(t,55,116,.93)))

# ------------------------------------------------------------ the landing stage, she, her things
EDGE=dict(x=198,y0=422,end=262,step=.1357)   # the left edge of the one jetty at her foot; it runs on to the foot of the dyke steps; step: a plank
def slope(i): return (EDGE['x']-V.vx)/(EDGE['y0']-V.hz)+i*EDGE['step']
def edge_x(y): return V.vx+(y-V.hz)*slope(0)
def stage(s):                      # one jetty, its planks running from the thumb past her knee to the steps in the dyke; hoarfrost on it
    r=random.Random(6); y1=V.h+14; y0=EDGE['end']; X=lambda i,y:V.vx+(y-V.hz)*slope(i)
    s.area([(edge_x(y0)-3,y0+3),(edge_x(y1)-60,y1),(edge_x(y1)+20,y1),(edge_x(y0)+4,y0)],'#14204a',soft=4,strength=.7,over=True)
    s.area([(X(0,y0),y0),(X(0,y1),y1),(min(X(EDGE.get('n',60),y1),V.w+30),y1),(min(X(EDGE.get('n',60),y0+8),V.w+30),y0+8)],'#241f42'); n=0
    while X(n,y0+6)<V.w+30 and n<EDGE.get('n',60):
        a,b=slope(n),slope(n+1); D=V.f/Kd(y1); cuts=[]; d=D-r.uniform(.2,2.2)
        while d<V.f/Kd(y0): cuts.append(max(d,D)); d+=r.uniform(2.1,2.9)
        cuts.append(V.f/Kd(y0))
        for d0,d1 in zip(cuts,cuts[1:]):
            ya,yb=V.hz+1.1*V.f/d1+.6,V.hz+1.1*V.f/d0; g=.05; q=[(X(n+g,ya),ya),(X(n+1-g*.6,ya),ya),(X(n+1-g*.6,yb),yb),(X(n+g,yb),yb)]
            if min(p[0] for p in q)>V.w+4: continue
            c=r.choice(('#93604c','#a56e50','#865a50','#b07c5c','#8c625a')); ang=math.degrees(math.atan2(1,(a+b)/2)); sd=r.randrange(9999)
            def wood(x,y,c=c,a=a,b=b,sd=sd):
                u=np.clip(((x-V.vx)/np.maximum(y-V.hz,1)-a)/(b-a),0,1); K=(y-V.hz)/1.1; fine=noise(*x.shape,(max(2,3.2*s.px),max(1.5,1.6*s.px)),sd,3); big=noise(*x.shape,(34*s.px,20*s.px),sd+1,2)
                f=np.clip(.30+.55*fine+.5*big+1.3*np.abs(u-.5)**2*2-.18,0,1)*.62                                # hoarfrost: along both rims, in patches, worn in the middle
                w=mix(c,'#ffb469',np.clip(.34-(x-edge_x(y))/(V.w*.9),0,.34)); w=mix(w,'#4f4a78',np.clip((x-V.cx)/V.w*.55,0,.3))
                return mix(w,'#dde6f3',np.clip(f,0,.58))
            s.area(q,wood,along=ang,length=30,edge=.5); L=[]
            for k in range(int(5+(yb-ya)/16)):
                u=n+r.uniform(.12,.88); v=lerp(ya,yb,r.random()**.6); l=r.uniform(.05,.16)*(v-V.hz); L.append(([(X(u,v),v),(X(u+.015,v+l/2),v+l/2),(X(u,v+l),v+l)],r.uniform(.5,.9)*(.6+(v-V.hz)/500),r.choice(('#5f3b42','#6f4644','#c9926a')),.3))
            s.strokes(L); s.line([q[0],q[3]],1.5,'#ffc78a',end=2.6)
            for y in (ya+(6 if d1<cuts[-1] else 2),yb-9):
                if y<V.h: K=Kd(y); [s.area(oval(X(n+u,y),y,max(.6,.0045*K),max(.5,.003*K)),DARK) for u in(.25,.75)]
        n+=1
    s.line([(edge_x(y),y) for y in(y0,y1)],2.6,'#ffd9a0',end=5,smooth=False)
def cleat(s,x,y,k):                # an iron cleat, the mooring rope round it in eights and over the edge
    rope=lambda P,w=7:(s.line([(a+4*k,b+3*k) for a,b in P],w*k,SHADE,over=True),s.line(P,w*k,'#7a5240'),s.line(P,(w-2)*k,'#e8c78c'),s.strokes([([(a-1.6*k,b+1.6*k),(a+1.6*k,b-1.6*k)],.9*k,'#a87848',.6) for a,b in curve(P,6)[::1]]))
    rope([(x-20*k,y-4*k),(x-60*k,y-26*k),(x-110*k,y-44*k)]); s.area([(x-46*k,y+4*k),(x+46*k,y+4*k),(x+40*k,y+13*k),(x-40*k,y+13*k)],'#26304c',edge=.8)
    for a in(-15,15): s.area(box(x+(a-6)*k,y-8*k,12*k,15*k),'#33405f',edge=.6)
    s.area(ribbon([(x-52*k,y-15*k),(x-20*k,y-10*k),(x+20*k,y-10*k),(x+52*k,y-15*k)],6*k,6*k,10*k),'#3f4d6e',edge=.8); s.line([(x-50*k,y-17*k),(x-18*k,y-13.5*k),(x+18*k,y-13.5*k),(x+50*k,y-17*k)],1.8*k,FROST)
    rope([(x-20*k,y-4*k),(x+2*k,y-14*k),(x+26*k,y-6*k),(x+12*k,y+3*k),(x-10*k,y-12*k),(x-30*k,y-8*k)]); rope([(x+26*k,y-4*k),(x+58*k,y+6*k),(x+92*k,y-2*k),(x+104*k,y+14*k),(x+70*k,y+22*k),(x+40*k,y+14*k),(x+60*k,y+2*k),(x+96*k,y+8*k)])
def boot(s,x,y,left=False):         # where her boot has melted the frost: sole and heel, seen on the planks
    X,D=ground(x,y); m=-1 if left else 1; f=lambda P:[seen(X+a*m,D+b) for a,b in curve(P+P[:1],5)]
    for P in([(-.045,.13),(-.05,.2),(-.03,.28),(.01,.3),(.045,.25),(.045,.17),(.03,.12)],[(-.035,0),(-.037,.07),(0,.085),(.033,.07),(.03,0),(0,-.012)]): s.area(f(P),'#4a2a3a',strength=.85,soft=.7,rough=.2)
pose('measure',turn=86,hip=(0,216),spine=(7,14,17),neck=26,nod=17,near=A(212,326,-1,'grip',4),far=A(212,410,-1,'pinch',8),nleg=G(-150,82,-62),fleg=G(128,35),thing='find')
CLOTHES={'coat':('#cf432c','plain'),'trousers':'#2b4a7c','boots':'#2f6a50','beanie':('#f3e5c6','fair isle','#23568f'),'scarf':'#eeb03c'}
NORA=dict(x=297,y=422,h=350)
def nora(s,**k):                   # one fist round the rod, the other hand marks the height on the pile with a pencil
    q={**NORA,**k}; P=figure('measure',flip=True,clothes=CLOTHES,hair='braid',hair_colour='#6b3a2a',build='woman',skin='#f3b78e',light=(-1,-.25),things=False,**q); return P
SKIN='#f3b78e'
def lit(s,p):                      # one part of her against the dawn: a warm rim on its left, the rest gone blue towards the right
    m=s.mask(p['outline']); 
    if m is None: return
    x0,y0,a=m; w=a.shape[1]; k=NORA['h']/350; at=(x0/s.px,y0/s.px)
    first=np.where((a>.5).any(1),np.argmax(a>.5,1),w)[:,None]; d=(np.arange(w)[None]-first)/s.px/k; W=max(20,w/s.px/k*.95)
    s.area((a*np.clip((d-W*.22)/W,0,1)*.72,*at),'#34407e',over=True,along=80,rough=.2)
    if p.get('far') and p.get('limb') in('far','fleg'): s.area((a*.22,*at),'#34407e',over=True,along=80,rough=.2)
    s.area((a*np.clip(1-d/3.6,0,1)*(d>=0)*.85,*at),'#ffcf7a',along=80,rough=.1)
SMALL=('eye','brow','cheek','hair','ear','sole','collar')
def her(s,P):
    for q in P: 
        s.person([q])
        if q['name'] not in SMALL: lit(s,q)
def cap(s,a,b,w,c=SKIN):           # one finger from its knuckle a to its tip b
    a,b=np.array(a,float),np.array(b,float); d=(b-a)/np.hypot(*(b-a)); n=np.array([-d[1],d[0]]); t=[a+n*w*.5,a+(b-a)*.5+n*w*.54,b-d*w*.35+n*w*.44,b+d*w*.1,b-d*w*.35-n*w*.44,a+(b-a)*.5-n*w*.5,a-n*w*.5]
    s.area(curve([tuple(k) for k in t],5),c,along=0,rough=.05,edge=.75,edge_colour='#7a3b2e'); s.line([tuple(a+n*w*.26),tuple(b-d*w*.5+n*w*.26)],w*.24,'#cf8a68')
def fist(s,x,y,k=1.0):             # round the rule at x, pressing it to the post: four fingers, the thumb along the wood; the wrist comes from the right
    q=lambda a,b:(x+a*k,y+b*k); s.area(curve([q(23,-10),(q(12,-13)),q(5,-10),q(4,11),q(12,14),q(23,8)],5),SKIN,edge=.75,edge_colour='#7a3b2e'); s.area(curve([q(23,2),q(14,5),q(7,10),q(12,13.5),q(23,8)],5),'#cf8a68')
    for i,(u,l) in enumerate(((8,-7),(9,-8.5),(8.6,-8),(7.6,-6.2))): cap(s,q(u,-7.6+5.6*i),q(l,-7.0+5.5*i),5.9*k)
    cap(s,q(12,-10),q(-1,-16),5.4*k); s.area(oval(*q(-.2,-16.2),1.5*k,1.1*k),'#ffe0c6')
def writing(s,x,y,k=1.0):          # the point of the pencil at x, y on the post; index and thumb hold it, three fingers rest curled on the wood
    q=lambda a,b:(x+a*k,y+b*k); s.area(curve([q(33,-12),q(25,-17),q(17,-15),q(12,-6),q(15,4),q(24,5),q(34,0)],5),SKIN,edge=.75,edge_colour='#7a3b2e')
    for i,(u,l) in enumerate(((21,8.5),(21.5,10.5),(22,13))): cap(s,q(u,-3+4.6*i),q(l,-1+4.7*i),5.2*k)
    pencil(s,q(30,-25),q(0,0),'#e2482e'); cap(s,q(21,-14.5),q(9.5,-8.5),5.3*k); cap(s,q(20,-6),q(9,-5),5.0*k); s.area(oval(*q(10,-9),1.4*k,1.1*k),'#ffe0c6')
def pool(s,x,y,h):                 # what the lantern gives: a small pool on wood and water
    s.area(oval(x,y,h*1.0,h*.9),'#ffb13f',soft=h*.3,strength=.5,over=True)
def cast(s,shape,y,c=.42,b=1.0,strength=.62):   # what stands on the planks at y throws its shade towards us, away from the glow
    K0=Kd(y); d0=V.f/K0; out=[]
    for o in shape:
        q=[]
        for a,v in o: h=max(0,(y-v)/K0); K=V.f/(d0-h*c); q.append((V.cx+((a-V.cx)/K0+h*b)*K,V.hz+1.1*K))
        out.append(q)
    s.area(out,SHADE,soft=3,strength=strength,over=True)
def rule(s,x,y0,y1,w=6.5):          # her folding rule, stood in the water
    back(s,x,y1,w,70,'#d9a43a',3); s.area([(x-w/2,y0),(x+w/2,y0),(x+w/2,y1),(x-w/2,y1)],'#ffd04a',along=88,edge=.7); s.area([(x+w*.18,y0),(x+w/2,y0),(x+w/2,y1),(x+w*.18,y1)],'#c98a2c',along=88)
    n=int((y1-y0)/5.2); s.strokes([([(x-w/2,y0+4+i*5.2),(x-w/2+(w*.75 if i%5==0 else w*.45),y0+4+i*5.2)],.9,RED if i%5==0 else DARK,.9) for i in range(n)])
    for i in(1,2,3): v=lerp(y0,y1,i/4); s.area(oval(x,v,1.5),'#8a93a0',edge=.4)
    ripple(s,x,y1,w,90)
def nail(s,x,y): s.line([(x+1,y+1),(x+6,y+3)],1.6,SHADE,over=True); s.area(oval(x,y,1.9),'#dfe6ee',edge=.6)
def reason_water(s,x,y,k=1.0):     # water, coast, wetlands: a sprig of reed with its plume, tied up by a thread
    nail(s,x,y); s.line([(x,y),(x-2*k,y+9*k)],1.1,CREAM)
    for a,l,b in((-12,40,-.32),(-3,46,-.05),(7,38,.22)): s.line([(x-2*k,y+7*k),(x+a*.4*k,y+(8+l*.45)*k),(x+a*k,y+l*k)],1.9*k,'#9a6a34',end=1); 
    s.area(curve([(x-13*k,y+36*k),(x-19*k,y+48*k),(x-15*k,y+60*k),(x-9*k,y+48*k),(x-13*k,y+36*k)],5),'#c9713f',edge=.6); s.area(curve([(x-3*k,y+40*k),(x-9*k,y+54*k),(x-3*k,y+67*k),(x+3*k,y+53*k),(x-3*k,y+40*k)],5),'#a8522f',edge=.6)
    s.leaf(x-1*k,y+16*k,30*k,6*k,40,'#7fa04a',seed=2); s.leaf(x-3*k,y+20*k,28*k,6*k,140,'#5f8f4c',seed=4); s.line([(x-5*k,y+9*k),(x+2*k,y+10*k)],2.4*k,RED)
def reason_home(s,x,y,k=1.0):      # days at home: her house key on its ring, with a little wooden house
    nail(s,x,y); s.line([tuple(c) for c in oval(x-1*k,y+7*k,5.5*k,6.5*k)],1.6*k,'#9fb0c8',closed=True)
    P=lambda p,ox,oy,c,**q:s.area([(x+(ox+a)*k,y+(oy+b)*k) for a,b in p],c,**q)
    P([(-9,10),(0,0),(9,10),(9,25),(-9,25)],-10,13,'#e0a052',edge=.8); P([(-11,11),(0,-2),(11,11),(8,11),(0,3),(-8,11)],-10,13,RED,edge=.5); P([(-3,25),(-3,16),(3,16),(3,25)],-10,13,NAVY); 
    s.area(oval(x+8*k,y+18*k,6*k),'#d5dce6',edge=.8); s.area(oval(x+8*k,y+17*k,2.3*k),'#54607c'); s.area(box(x+6.2*k,y+23*k,3.8*k,23*k),'#d5dce6',edge=.7); s.area([(x+10*k,y+37*k),(x+15*k,y+37*k),(x+15*k,y+40*k),(x+12*k,y+40*k),(x+12*k,y+42*k),(x+15*k,y+42*k),(x+15*k,y+46*k),(x+10*k,y+46*k)],'#b4bfd0',edge=.6)
def reason_pay(s,x,y,k=1.0):       # the pay is right: a gold coin with a hole in it, as Danish ones have, on a red thread
    nail(s,x,y); s.line([(x,y),(x-3*k,y+14*k)],1.4,RED); s.line([(x,y),(x-1*k,y+14*k)],1,RED); cx,cy=x-2*k,y+24*k
    s.area(oval(cx+4*k,cy+2.5*k,13*k),SHADE,strength=.5,over=True); s.area(oval(cx+1,cy+1,13*k),'#a8661f'); s.area(oval(cx,cy,13*k),'#f2bd4a',edge=.9); s.line([tuple(c) for c in oval(cx,cy,10*k)],1.1*k,'#b9782c',closed=True)
    for i in range(7): a=i*.9; s.line([(cx+6*k*math.cos(a),cy+6*k*math.sin(a)),(cx+8.6*k*math.cos(a+.3),cy+8.6*k*math.sin(a+.3))],1.2*k,'#a8661f')
    s.area(oval(cx,cy,3.6*k),'#4a3040',edge=.7); s.line([tuple(c) for c in oval(cx,cy,11.6*k,n=40)[18:28]],1.8*k,'#fff3c4')
def peg(s,x,y,h,w,c,band):         # a surveyor's peg: square, pointed below, its head painted
    s.area([(x-w/2,y),(x-w/2,y-h),(x-w*.1,y-h-w*.32),(x+w/2,y-h-w*.1),(x+w/2,y)],c,along=88,edge=.6); s.area([(x+w*.14,y),(x+w*.14,y-h),(x+w/2,y-h-w*.1),(x+w/2,y)],'#a3683f',along=88)
    s.area([(x-w/2,y-h+w*1.4),(x-w/2,y-h),(x-w*.1,y-h-w*.32),(x+w/2,y-h-w*.1),(x+w/2,y-h+w*1.4)],band,edge=.5); s.area([(x-w/2,y-h),(x-w*.1,y-h-w*.32),(x+w/2,y-h-w*.1),(x+w*.1,y-h+w*.16)],FROST)
def tray(s,x,y,w):                 # "Worth it": her survey pegs sorted by height, the best three with their reasons tied on: a ticket, a leaf, a coin
    k=w/128; h=27*k; D=h*.9; m=lambda a:x+(V.cx-(x+a*k))*.05+a*k
    s.area([(x+w,y-h),(x+w+17*k,y-h*.6),(x+w+19*k,y+4),(x+8,y+4)],SHADE,soft=1.6,strength=.68,over=True)
    s.area([(m(0),y-h-D),(m(128),y-h-D),(x+w,y-h),(x,y-h)],'#4a3040',edge=.6); s.area([(m(0),y-h-D-3),(m(128),y-h-D-3),(m(128),y-h-D*.55),(m(0),y-h-D*.55)],'#b98250',edge=.5)
    for i in range(5): peg(s,x+(84+9*i)*k,y-h+5*k,(26,19,23,15,18)[i]*k,7*k,('#e6b981','#d9a56c','#efc994')[i%3],(CREAM,GOLD,CREAM)[i%3])
    T=[]
    for u,q in((11,66),(37,56),(63,46)): peg(s,x+u*k,y-h+7*k,q*k,11*k,'#efc994',RED); T.append((x+u*k,y-h+(7-q)*k))
    for a,b in T: s.line([(a-5.5*k,b+19*k),(a+5.5*k,b+20.5*k)],1.8*k,CREAM); s.line([(a+4*k,b+20*k),(a+8*k,b+24*k)],1.1*k,CREAM)
    a,b=T[1]; s.leaf(a+6*k,b+22*k,23*k,11*k,50,'#4f8f4c',seed=3); a,b=T[2]; s.area(oval(a+11*k,b+30*k,7.6*k),'#eab34a',edge=.8); s.area(oval(a+11*k,b+30*k,2.4*k),'#4a3040',edge=.5)
    a,b=T[0]; R=[(a+4*k,b+24*k),(a+22*k,b+20*k),(a+25*k,b+33*k),(a+7*k,b+37*k)]; s.area(R,'#f7b0a0',edge=.7); s.line([on(R,.2,.35),on(R,.85,.35)],1.2*k,NAVY); s.line([on(R,.2,.68),on(R,.65,.68)],1*k,NAVY)
    s.area(quad(x,y-h,w,h,.6),lambda X,Y:mix('#e0a262','#a56f58',np.clip((X-x)/w,0,1)),along=1,length=30,edge=.8); s.line([(x+1,y-h+.8),(x+w,y-h+1)],1.8,FROST); s.line([(x+.8,y-h),(x+.8,y)],2,'#ffb35c')
def quad(x,y,w,h,j=1.0): return [(x+j,y-j*.6),(x+w,y+j),(x+w-j*.7,y+h),(x-j*.4,y+h-j)]
WEEKS=dict(xl=302,xr=385,y1=709,y0=628,t=2)
def week_grid():                   # the planner's corners, and f(column, row) on its 7 x 4 days
    q=WEEKS; Q=rect(q['xl'],q['xr'],q['y1'],q['y0'],q['t']); return Q,(lambda c,w_:on(Q,.03+.94*c/7,.27+.70*w_/4))
def weeks(s):                      # "Four weeks": a planner on the planks, four rows of seven days, the first is today; its marks are pieces
    Q,f=week_grid(); under(s,Q); paper(s,Q,'#fffaf0',4); s.area([Q[0],Q[1],on(Q,1,.235),on(Q,0,.235)],'#c8402f',along=0,edge=.5)
    for i in range(9): a=on(Q,.06+.88*i/8,.0); s.line([(a[0],a[1]+2.6),(a[0]+.5,a[1]-3)],1.4,'#dfe6ee')
    s.strokes([([f(0,i),f(7,i)],.8,'#7f93b5',.8) for i in range(5)]+[([f(i,0),f(i,4)],.8,'#7f93b5',.8) for i in range(8)])
def cells(): Q,f=week_grid(); return [tuple(round(v,1) for v in f(i%7+.5,i//7+.5)) for i in range(28)]
def cell_size(): Q,f=week_grid(); return (f(4,2)[0]-f(3,2)[0])/2,(f(3,2)[1]-f(3,1)[1])/2
def ring(s,x,y): a,b=cell_size(); s.line([tuple(c) for c in oval(x,y,a*.86,b*.80)],1.7,RED,closed=True)
def today(s,x,y): a,b=cell_size(); s.area(oval(x,y,a*.6,b*.6),GOLD,edge=.7)
def flask(s,x,y,h): 
    w=h*.3; s.area(quad(x,y-h*.78,w,h*.78,.5),'#2f7a6a',along=88,edge=.7); s.area(box(x+w*.62,y-h*.76,w*.26,h*.72),'#8fd0b4',along=88); s.area(quad(x-.5,y-h,w+1,h*.24,.5),'#dfe6e6',edge=.6); s.area(box(x+w*.6,y-h*.98,w*.3,h*.2),'#ffffff')
def cup(s,x,y,w):                   # the lid of the flask, coffee in it, still steaming
    s.area(oval(x+w*.5,y+1,w*.75,w*.22),SHADE,soft=1.5,strength=.6,over=True); s.area([(x-w*.5,y-w*.7),(x+w*.5,y-w*.7),(x+w*.4,y),(x-w*.4,y)],'#dfe6e6',along=88,edge=.7); s.area([(x-w*.5,y-w*.7),(x-w*.25,y-w*.7),(x-w*.2,y),(x-w*.4,y)],'#ffd9ae',along=88)
    s.area(oval(x,y-w*.7,w*.5,w*.17),'#ffffff',edge=.6); s.area(oval(x,y-w*.68,w*.4,w*.12),'#5a3226')
    for a,h in((-.12,1.5),(.14,1.9)): s.line([(x+w*a,y-w*.85),(x+w*(a+.14),y-w*(.7+h*.4)),(x+w*(a-.08),y-w*(.7+h*.75)),(x+w*(a+.08),y-w*(.7+h))],1.6,'#e9e6ee',end=.4)
def heron(s,x,y,w): s.after(OUT+'ref/heron.png',x,y,w,tones=7,detail=.8,flip=True,contrast=1.3)
def title(s,*rows):
    s.words("Nora’s Next Job",(FONT,900),44,20,84,'#fff6e0'); 
    for i,q in enumerate(rows): s.words(q,(FONT,700),19,21,110+23*i,'#fff6e0')

# ------------------------------------------------------------ the wide picture: what her trade does to a marsh
def bank(s):                       # frosted grass right of the jetty: a planted swale, a path being staked out to the steps, her auger standing in the ground
    r=random.Random(21); W,H=V.w,V.h; top=V.hz+62; n=noise
    s.area([(930,top),(1080,top-12),(W+9,top-26),(W+9,H),(880,H),(900,top+30)],lambda x,y:mix(mix('#b7a95e','#5d7a56',np.clip((y-top)/230+.3*np.sin(x/70+y/33),0,1)),'#dfe9f0',np.clip(.34+.28*n(*x.shape,(4*s.px,9*s.px),8,3),0,.58)),along=4,length=22,rough=.2)
    S=curve([(1010,322),(1100,330),(1170,352),(1190,386),(1270,418),(1450,432)],10)          # the swale: rain lies in it, sky in the rain
    s.area(ribbon(S,17,88),'#5d4a44',along=0,rough=.3); s.area(ribbon([(x,y+2) for x,y in S],12,70),lambda x,y:mix(mix('#f7b680','#8fbcd4',np.clip((x-1010)/150,0,1)),'#3f79a8',np.clip((y-340)/90+.22*n(*x.shape,(3*s.px,30*s.px),4,2),0,1)),along=0,rough=.06)
    s.strokes([([(x-9,y),(x+9,y+.6)],1,r.choice(('#d9ecf2','#ffcf9a','#2f6796')),.3) for x,y in ((q[0]+r.uniform(-14,14),q[1]+r.uniform(-9,13)) for q in S[::1])])
    B=[]                            # drifts, as one plants them: rushes, sedge, cone flowers left for the finches
    for (x0,y0,x1,y1,m,h,c) in((1030,338,1150,372,90,24,('#a5652f','#d99c4a','#c77f3a')),(1190,360,1330,398,120,34,('#6f8a4a','#a9b063','#c9c07a')),(1300,440,1440,474,120,50,('#8a4a34','#c98a4a','#e0b06a')),(1120,398,1240,440,80,40,('#d9a04a','#f0c56f','#b9743a')),(1330,372,1440,396,70,30,('#5a3440','#7a4a44','#a9622f'))):
        for i in range(m):
            u=r.random(); x=lerp(x0,x1,u)+r.uniform(-9,9); y=lerp(y0,y1,u)+r.uniform(-9,9); l=h*r.uniform(.6,1.1); a=r.uniform(-.35,.45); B.append((y,[(x,y),(x+a*l*.4,y-l*.6),(x+a*l,y-l)],r.uniform(.9,1.9),r.choice(c+(FROST,)),r.random()<.16 and h>28))
    B.sort(key=lambda q:q[0]); s.strokes([(p,w,c,.4) for _,p,w,c,_ in B])
    for _,p,_,_,head in B:
        if head: s.area(oval(*p[-1],2.6,2.1),'#4a2f38')
    P=curve([(1240,300),(1180,316),(1080,318),(1000,316)],8); s.area(ribbon(P,7,16),'#e9d3b0',along=0,rough=.25)          # the path, still sand
    T=[(1236,303,20),(1200,311,24),(1150,320,29),(1090,328,35),(1024,331,41)]
    for (a,b,h),(c,d,k) in zip(T,T[1:]):
        L=[(lerp(a,c,i/12),lerp(b-h*.9,d-k*.9,i/12)+3.5*math.sin(math.pi*i/12)) for i in range(13)]
        for i in range(12): s.line([L[i],L[i+1]],2.3,RED if i%2 else '#fffaf0',end=2.3,smooth=False)
    for a,b,h in T: peg(s,a,b,h,h*.16,'#efc994',RED)
    x,y=1382,560                    # the soil auger: a T of steel, turned halfway in
    s.area([(x+6,y),(x+120,y+16),(x+118,y+21),(x,y+5)],SHADE,soft=1.5,strength=.6,over=True); s.line([(x,y+2),(x,y-128)],6,'#8a94a6',end=6); s.line([(x-1.8,y),(x-1.8,y-126)],1.6,'#ffcf8a',end=1.6); s.line([(x-34,y-130),(x+34,y-128)],10,'#7a4a34',end=10); s.line([(x-32,y-133),(x+32,y-131)],2.2,'#f0a45c',end=2); s.area(oval(x,y+3,14,5),'#6a4a3c',rough=.3)
def use(form):                     # the wide picture has places of its own for the same things
    if form!='desk': return
    global LEGS,PLACE,WEEKS,EDGE,NORA,SCREEN,HINGE,STILL
    V.w,V.h,V.hz,V.cx,V.f,V.gx,V.vx=1440,900,250,620,800,420,950
    LEGS=[(612,40,104,88),(76,600,64,54),(585,60,43,36),(110,560,28,18)]
    EDGE=dict(x=730,y0=547,end=318,step=.1357,n=15); NORA=dict(x=860,y=547,h=461); STILL=[(80,640,40,140)]
    PLACE={1:dict(xl=676,xr=1026,y1=838,y0=700,t=-2,words=(698,752),city=36,line=21),
           2:dict(xl=776,xr=990,y1=668,y0=588,t=2,words=(766,616),city=23,line=17),
           3:dict(xl=1034,xr=1230,y1=676,y0=594,t=-2,words=(984,625),city=23,line=17)}
    SCREEN={1:104,2:78,3:78}; HINGE={1:.64,2:.42,3:.42}; WEEKS=dict(xl=1278,xr=1428,y1=700,y0=606,t=3)
