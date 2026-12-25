"""The three views of all the jobs together: worth, weeks, where.   python3 views.py <worth|weeks|where> <phone|desk>[-night] <px> [look]"""
import sys,os; sys.path.insert(0,'/tmp/nora/views/make')
from places2 import *
import one,scene
from PIL import Image
OUTV='/tmp/nora/views/'; JOBS=[FACTS[i] for i in ORDER]
class V3(V2):
    def __init__(v,desk,night,H): V2.__init__(v,desk,night,1,0,H); v.h=H
def post(s,v,x,y,K,st,water=True):
    """the same pile as on every job's own page, small: lantern worth it, bare perhaps, low and dark leave it, rope sent, gull in talks, broken over"""
    w0,r0=scene.back,scene.ripple
    if not water: scene.back=scene.ripple=lambda *a,**k:None
    H=dict(worth=1.0,perhaps=1.0,no=.72,sent=1.0,talking=1.0,over=.46)[st]
    if not water: s.area([(x-2,y),(x+3,y+1),(x-K*.75,y+K*.2),(x-K*.8,y+K*.15)],SH,strength=.5,over=True)
    stake(s,x,y,K,H,.26,0,5,st=='over'); t=y-H*K
    if st=='worth':
        if s.night: s.area(oval(x,t-9,K*.8),'#ffb13f',soft=9,strength=.5,over=True,glow=True)
        lantern(s,x,t-1,K*.62)
    if st=='perhaps': s.area([(x,t+1),(x+K*.42,t+K*.12),(x,t+K*.27)],'#f0b93f',edge=.7)
    if st=='talking': gull(s,x,t-1,K*.74)
    if st=='sent':
        for i in range(3): s.line([(x-K*.17,y-H*K*.66+i*3.2),(x+K*.17,y-H*K*.66+i*3.2+1)],2.6,'#f3e2c0')
        s.area([(x+K*.12,t+K*.02),(x+K*.62,t+K*.02),(x+K*.62,t+K*.36),(x+K*.12,t+K*.36)],'#fdf6e4',edge=.8); s.line([(x+K*.12,t+K*.02),(x+K*.37,t+K*.22),(x+K*.62,t+K*.02)],1.2,'#c9432f',smooth=False)
    scene.back,scene.ripple=w0,r0
def doorkey(s,x,y,h,c='#e9c25a'):
    s.area(oval(x,y-h*.72,h*.25),c,edge=.8); s.area(oval(x,y-h*.72,h*.10),'#17305f'); s.line([(x,y-h*.48),(x,y)],h*.13,c); s.line([(x,y-h*.03),(x+h*.22,y-h*.03)],h*.11,c); s.line([(x,y-h*.2),(x+h*.16,y-h*.2)],h*.1,c)
def mark(s,k,x,y,h,dark):
    if k.startswith('home'): [doorkey(s,x+5+i*h*.62,y,h,'#c4831f' if dark else '#f2cb62') for i in range(int(k[-1]))]
    if k=='water': s.area(curve([(x+h*.5,y-h),(x+h*.86,y-h*.4),(x+h*.5,y),(x+h*.14,y-h*.4),(x+h*.5,y-h)],6),'#2f86b8' if dark else '#7fd0e6',edge=.7); s.line(curve([(x+h*.32,y-h*.36),(x+h*.45,y-h*.24),(x+h*.58,y-h*.36),(x+h*.7,y-h*.27)],4),1.3,'#fdf6ea')
    if k.startswith('tongue'):
        ok=k.endswith('hers'); c=('#4f8a4a' if dark else '#a9d486') if ok else ('#c04a34' if dark else '#f08a6a'); Q=[(x,y-h*.95),(x+h*1.25,y-h*.95),(x+h*1.25,y-h*.25),(x+h*.6,y-h*.25),(x+h*.25,y+h*.05),(x+h*.3,y-h*.25),(x,y-h*.25)]
        if s.night and not ok: s.area(Q,'#fff3dc',edge=.7)
        s.area(Q,c,edge=.7) if ok else s.line(Q+[Q[0]],1.6,c,smooth=False)
        s.line([(x+h*.3,y-h*.62),(x+h*.55,y-h*.42),(x+h*.98,y-h*.8)],1.9,'#fdf6ea',smooth=False) if ok else s.line([(x+h*.35,y-h*.6),(x+h*.9,y-h*.6)],1.6,c)
def span(s,x,y,w):
    """what they pay, from the least to the most: a floating line between two corks"""
    s.line([(x-w/2,y),(x,y+1.2),(x+w/2,y)],3.4,'#ff9a5a'); [s.area(oval(x+d*w/2,y,3.6,3),'#e2472c',edge=.7) for d in(-1,1)]
# ============================================================ B worth
GRP=[('worth',('worth',),'Worth it'),('sent',('talking','sent'),'Sent, in talks'),('perhaps',('perhaps',),'Perhaps'),('no',('no',),'Leave it'),('over',('over',),'Over')]
def pay(v,k): return v(256+(k-40)*2.03,748+(k-40)*10.8)
WHY=dict(marsk='Wetlands, two days at home, its own station',**{'blau-gruen-partner':'Rain gardens, and you keep your tram','city-of-vejle':'A town that plans for its weather','stadtgruen-kiel':'The quiet good one by the sea','nordhavn-studio':'The best paid, and Mette works there','stadt-luebeck-gruenflaechen':'Safe, near, 30 days off','skov-studio':'Forests instead of water, good pay','polder-office':'Water all day, and English will do','fjord-falk':'They built your harbour bath','hav-hede':'Dunes, and far from everybody','bolig-nord':'Solid, if the coast can wait','gruen-hoch-drei':'In your own street'})   # only for the filled picture
def row_of(v,best):                # a row and what stands in it, from its upper left corner; the page lays its rows out by the same rule
    return (dict(h=98,mid=48,name=(20,24),town=(20,43),marks=(106,45),why=(20,64)) if best else dict(h=60,mid=30,name=(20,23),town=(20,42),marks=(106,44))) if not v.desk else (dict(h=64,mid=30,name=(64,27),town=(64,48),marks=(196,49),why=(336,36)) if best else dict(h=42,mid=20,name=(64,25),town=(282,25),marks=(404,27)))
def b_layout(v):
    """where the page puts each job; the rule stands in places.json"""
    P_,G,W={},{},{}; y=v(352,176)
    for g,sts,word in GRP:
        J=sorted([j for j in JOBS if j['st'] in sts],key=lambda j:((j.get('worth') or 99) if g=='worth' else sts.index(j['st']),-j['from'])); G[g]=(0,y); W[g]=(v(20,64),y+v(28,30),word); y+=v(42,44); R=row_of(v,g=='worth')
        for j in J: x=pay(v,(j['from']+j['to'])/2000); P_[j['id']]=dict(best=g=='worth',row=(0,y),post=(x,y+R['mid']+8),span=(x,y+R['mid']+11),**{k:(R[k][0],y+R[k][1]) for k in('name','town','marks','why') if k in R}); y+=R['h']
        y+=v(14,16)
    return P_,G,W,y
def b_ground(s,v):
    r=random.Random(3); hz=v(150,112); day(s,v,hz,'cold',v((300,136),(1180,100)),77); H=v.h
    s.area([(-5,hz+2)]+[(x,hz-v(5,6)-3*math.sin(x/31)) for x in np.linspace(-5,v(170,700),20)]+[(v(200,760),hz+2)],'#5f7a9c'); flat_trees(s,v(20,60),v(130,560),hz+1,v(5,7),4,'#4f5a78',7)
    s.area(box(-5,hz,v.w+10,H-hz+9),lambda x,y:mix(mix('#8fc6d8','#2a6296',np.clip((y-hz)/v(170,90),0,1)),'#143c74',np.clip((y-hz-v(170,90))/v(900,500)+.12*np.sin(x/90+y/160),0,1)),along=0,length=32); ripples(s,v,hz+4,H,('#8fcbe0','#3f7fb4','#17457c'),4,.5)
    e=v(lambda y:237+6*math.sin(y/47)+3*math.sin(y/19),lambda y:702+9*math.sin(y/61)+5*math.sin(y/23)); ys=np.linspace(v(330,150),H+5,v(110,90)); q=[(float(e(y)*(np.clip((y-v(330,150))/v(40,46),0,1)**.4)),float(y)) for y in ys]
    s.area([(a+v(7,10),b) for a,b in q]+[(-5,H+5),(-5,v(330,150))],'#cfe3e6',rough=.35); s.area(q+[(-5,H+5),(-5,v(330,150))],lambda x,y:mix('#f3dcae','#e3bd84',np.clip(x/v(260,760)+.25*np.sin(y/37),0,1)),along=80,length=22); s.area(q+[(a-v(8,11),b) for a,b in q[::-1]],'#c99a6a',strength=.7,rough=.3)
    for i in range(v(150,420)): pebble_(s,v,r.uniform(2,v(12,16)) if r.random()<.6 else e(1)-r.uniform(4,14),r.uniform(v(350,200),H),r.uniform(2,4)) if False else s.area(oval(r.uniform(2,v(230,690)),r.uniform(v(350,200),H),r.uniform(.8,2.4)),r.choice(('#b98a5a','#9a7a70','#fff3d8')))
    for k in range(40,101,v(20,10)):                                                                                                                                  # the scale: a peg every ten thousand, a thread of foam below it down to the foot
        x=pay(v,k); y0=v(300,168); s.line([(x,y0),(x,y0-v(22,20))],4.2,'#c98a4a'); s.line([(x-1.2,y0-1),(x-1.2,y0-v(21,19))],1.1,'#ffdca0'); s.words(str(k),B9,v(14,16),x,y0-v(27,25),'#fff6e0',align='center'); s.strokes([([(x,y),(x+r.uniform(-.8,.8),y+v(7,7))],1.1,'#7fb4d2',.4) for y in np.arange(v(330,184),H,v(17,17))])
    x=pay(v,52); y0=v(300,150); s.line([(x+3,y0+20),(x+4,H+5)],6,'#0f2c5c'); s.line([(x+1.2*math.sin(y/23),y) for y in np.linspace(y0-v(24,8),H+5,v(120,60))],v(4.6,5.5),'#ffc83a'); s.strokes([([(x-1.6,y),(x+1.8,y+4)],1.1,'#a8641f',.6) for y in np.arange(y0,H,9)])     # hers: the yellow rope
    for y in np.arange(y0+v(70,60),H,v(108,116)): s.area(oval(x,y,v(7,8.5),v(8.5,10)),'#e2472c',edge=1); s.area(box(x-v(6.6,8),y-2,v(13,16),4),'#fdf6ea')
    s.area(oval(x,y0-v(40,10),v(10,12)),'#ffc83a',edge=1.2); s.area(oval(x,y0-v(40,10),v(4,5)),'#e2472c')
    v.say('title','Which are worth it',v(33,40),v(20,64),v(66,56),v(350,560),'#fff6e0'); v.say('under','Best at the top, most pay at the right',v(18,19),v(20,440),v(94,54),350,'#fff6e0',weight=700); v.say('yours','yours now, 52,000',v(17,18),v(x-70,x+18),v(240,128),v(150,190),'#fff6e0',align=v('center','left'))
def b_pieces(v):
    X,Y=v((290,900),(900,500)); K=v(26,26); o={f'pile.{st}':(lambda t,st=st:post(t,v,X,Y,K,st)) for st in STATE}
    o.update({f'span.{n}':(lambda t,n=n:span(t,X,Y,n*v(2.03,10.8))) for n in range(5,16)}); o.update({f'{a}.{b}':(lambda t,k=k:mark(t,k,X,Y,v(17,17),True)) for a,b,k in(('home','1','home1'),('home','2','home2'),('home','3','home3'),('water','is','water'),('language','hers','tongue-hers'),('language','not','tongue-not'))})
    def rope(t): y=Y; x0=v(0,0); t.area([(-5,y+1),(v(160,480),y-1),(v(236,700),y+2),(v(236,700),y+4),(-5,y+4)],'#c99a6a',rough=.3,strength=.6); t.line(curve([(v(236,700),y+2),(v.w*.78,y+5),(v.w+5,y+1)],10),1.6,'#f3e2c0'); [t.area(oval(x,y+4,3.4,2.6),'#d9a868',edge=.6) for x in np.linspace(v(256,724),v.w-14,v(5,16))]
    def dry(t):                    # under each of the best: the sand lies higher and dry there, the morning sun on it
        w,h=v(232,690),v(91,57); r=random.Random(4); x0,y0=0,Y; U=[(x,y0+3+2.2*math.sin(x/v(23,41))+r.uniform(-.8,.8)) for x in np.linspace(x0-5,x0+w,v(18,34))]; D=[(x,y0+h+2.2*math.sin(x/v(31,53))+r.uniform(-.8,.8)) for x in np.linspace(x0+w-4,x0-5,v(18,34))]
        t.area([(a,b+3) for a,b in U+D],'#b98a5c',strength=.75,rough=.3); t.area(U+[(x0+w+5,y0+h*.35),(x0+w+4,y0+h*.7)]+D,lambda x,y:mix('#ffe9b4','#fbd98e',np.clip((y-y0)/h+.2*np.sin(x/29),0,1)),along=2,length=24); t.line(U,1.6,'#fffaf0',end=.6)
    o['dry.best']=dry; o['line.rest']=rope; return o,(X,Y)
def b_put(v):
    P_,G,W,_=b_layout(v); out=[('dry.best',(v(290,900),p['row'][1])) for p in P_.values() if p['best']]+[('line.rest',(v(290,720),y)) for g,(x,y) in G.items() if g!='worth']
    for j in JOBS:
        p=P_[j['id']]; out+=[(f"span.{min(15,max(5,round((j['to']-j['from'])/1000)))}",p['span']),(f"pile.{j['st']}",p['post'])]; x,y=p['marks']; h=j['homeDays']
        if h: out.append((f'home.{h}',(x,y))); x+=h*10.6+10
        if j.get('water'): out.append(('water.is',(x,y))); x+=24
        out.append((f"language.{'hers' if j['language']['ok'] else 'not'}",(x,y)))
        z=(v(18.5,22) if p['best'] else v(16.5,18)); w=v(206,262 if p['best'] else 212); v.say('name.'+j['id'],j['company'],round(min(z,z*w/wide(j['company'],B9,z)),1),*p['name'],w,NAVY,night=NAVY if p['best'] else '#fff6e0'); v.say('town.'+j['id'],j['city'],v(14,15),*p['town'],v(84,120),'#8a4326',weight=700,night='#7a2a1c' if p['best'] else '#ffcf9a')
        if p['best']: v.say('why.'+j['id'],WHY.get(j['id'],''),v(14.5,17),*p['why'],v(206,350),'#4a3a4c',2,700,lead=1.18,night='#3d2f45')
    for g,(x,y,t) in W.items(): v.say('group.'+g,t,v(23,25),x,y,v(210,300),'#a8361f',1,night='#ffb46a',lead=1.05)
    R={k:{a:([round(c,1) for c in b] if isinstance(b,tuple) else b) for a,b in row_of(v,k=='best').items()} for k in('best','other')}
    return out,dict(jobs={k:{a:([round(c,1) for c in b] if isinstance(b,tuple) else b) for a,b in p.items()} for k,p in P_.items()},lines={g:[round(c,1) for c in b] for g,b in G.items()},pay=dict(x40=pay(v,40),x100=pay(v,100),per_thousand=v(2.03,10.8)),rows=R,first=v(352,176),group=v(42,44),after_group=v(14,16),group_word=v([20,28],[64,30]),sign=dict(key=10.6,after_keys=10,water=24))
# ============================================================ C weeks
T0=lambda v:v(176,240)             # today is the first cell and larger than any other
def cell(v,d):
    if not v.desk: return (0,250 if d==0 else 250+T0(v)+(d-1)*76)
    return (28+(0 if d==0 else 342+(d-1)*175),132) if d<7 else (28+(d%7)*199,132+T0(v)+(d//7-1)*188)
def cell_wh(v,d): return (390,T0(v) if d==0 else 76) if not v.desk else ((342 if d==0 else 175,T0(v)-14) if d<7 else (199,176))
SH0=lambda v,y:v(104+16*math.sin(y/210)+6*math.sin(y/61),0)
def c_ground(s,v):
    r=random.Random(5); H=v.h
    if not v.desk:
        hz=170; day(s,v,hz,'rose',(80,156),88); sun_(s,80,152,11); s.area(box(-5,hz,v.w+10,H-hz+9),lambda x,y:mix(mix('#ffbe98','#5a94c0',np.clip((y-hz)/110,0,1)),'#1a4a84',np.clip((y-hz-90)/900,0,1)),along=0,length=30); ripples(s,v,hz+4,H,('#a9d6e6','#3f7fb4','#17457c'),4,.6)
        f=lambda y:SH0(v,y)-14 if y>250 else lerp(400,SH0(v,250)-14,np.clip((y-196)/54,0,1)**.6); ys=np.linspace(196,H+5,150); q=[(float(f(y)),float(y)) for y in ys]; s.area([(a-13-4*math.sin(b/17),b) for a,b in q]+[(v.w+5,H+5),(v.w+5,196)],'#f3efe0',rough=.35); s.area([(a-3*math.sin(b/23),b) for a,b in q]+[(v.w+5,H+5),(v.w+5,196)],lambda x,y:mix('#d3a878','#f3dcae',np.clip((x-90)/60+.2*np.sin(y/41),0,1)),along=80,length=24)
        s.area([(a,b) for a,b in q]+[(a+11+3*math.sin(b/13),b) for a,b in q[::-1]],'#a9805e',strength=.6,rough=.3)
        for d in range(28): x,y=cell(v,d); s.line(curve([(SH0(v,y)+10,y+cell_wh(v,d)[1]-2),(230,y+cell_wh(v,d)[1]-4+3*math.sin(d)),(395,y+cell_wh(v,d)[1]-1)],6),1.2,'#c99a6a',end=.5)
        for i in range(260): s.area(oval(r.uniform(110,390),r.uniform(260,H),r.uniform(.7,2)),r.choice(('#b98a5a','#fff3d8','#9a7a70')))
    else:
        hz=66; day(s,v,hz,'rose',(1180,56),88); sun_(s,1180,54,11); s.area(box(-5,hz,v.w+10,H-hz+9),lambda x,y:mix('#ffbe98','#2f6ea4',np.clip((y-hz)/50,0,1)),along=0,length=30); ripples(s,v,hz+3,H,('#a9d6e6','#3f7fb4','#17457c'),4,.6)
        for w in range(4):                                                                                                                                      # four bars of sand, one tide after the other
            y=cell(v,w*7)[1]; hh=158 if w else T0(v)-26; T_=[(x,y-6+5*math.sin(x/71+w*2)+3*math.sin(x/29)) for x in np.linspace(-5,v.w+5,60)]; B_=[(x,y+hh+5*math.sin(x/83+w)+3*math.sin(x/31)) for x in np.linspace(v.w+5,-5,60)]; s.area([(a,b-7) for a,b in T_]+[(a,b+8) for a,b in B_],'#f3efe0',rough=.35); s.area(T_+B_,lambda x,yy,y=y:mix('#f6e0b6','#dcb27e',np.clip((yy-y)/(hh+12)+.12*np.sin(x/60),0,1)),along=2,length=26); s.area(B_+[(a,b-9) for a,b in B_[::-1]],'#a9805e',strength=.55,rough=.3)
            for d in range(1,7): x=cell(v,w*7+d)[0]-9; s.line(curve([(x,y+8),(x+3,y+hh*.5),(x-1,y+hh-12)],6),1.2,'#c99a6a',end=.5)
        for i in range(400): s.area(oval(r.uniform(0,v.w),r.uniform(140,H),r.uniform(.7,2)),r.choice(('#b98a5a','#fff3d8','#9a7a70')))
    def tracks(x,y,a,n):                                                                                                                                       # where the waders walked
        for i in range(n): p=(x+i*9*math.cos(a)+(3 if i%2 else -3)*math.sin(a),y+i*9*math.sin(a)); s.strokes([([p,(p[0]+5*math.cos(a+b),p[1]+5*math.sin(a+b))],1.1,'#a9805e',.5) for b in(-.6,0,.6)])
    if not v.desk: [tracks(r.uniform(150,340),y+r.uniform(-30,30),r.uniform(.6,2.4),r.randint(5,9)) for y in range(420,H-60,190)]
    else: [tracks(r.uniform(60,1300),y+110,r.uniform(-.3,.3),9) for y in(132,320,508,696) for _ in range(3)]
    for x,y in ([(SH0(v,y)-4,y) for y in(470,486,1010,1530,1548,2050)] if not v.desk else [(1180,122),(1206,124),(240,312),(268,314),(820,500),(1330,690)]): s.area(curve([(x-7,y-9),(x-1,y-13),(x+7,y-10),(x+1,y-5),(x-7,y-9)],4),'#e9e4e2',edge=.6); s.area(oval(x-7,y-13,2.6),'#8a7f88'); s.line([(x-9,y-13),(x-14,y-11.5)],1.1,'#33304a'); [s.line([(x+q,y-6),(x+q,y)],1.1,'#33304a') for q in(-1,2)]
    v.say('title','The next four weeks',v(33,32),v(20,64),v(66,48),v(350,460),'#fff6e0'); v.say('under','One letter a day',v(18,19),v(20,470),v(94,46),v(350,500),'#fff6e0',weight=700)
KW=dict(closes='closes',write='write',talk='talk',ask='ask again')
def sheet_letter(t,x,y,h):
    Q=[(x-h*.6,y-h*.8),(x+h*.6,y-h*.86),(x+h*.64,y),(x-h*.56,y+h*.04)]; t.area([(a-3,b+3) for a,b in Q],SH,strength=.5,over=True); t.area(Q,'#fdf6e4',edge=.8); [t.line([(x-h*.4,y-h*(.6-i*.2)),(x+h*(.36-.2*(i==2)),y-h*(.63-i*.2))],1.3,'#2a5a9a') for i in range(3)]; t.line([(x+h*.1,y+h*.02),(x+h*.72,y-h*.62)],2.8,'#c9432f'); t.line([(x+h*.1,y+h*.02),(x+h*.18,y-h*.06)],2.2,'#33304a')
def shell_(t,x,y,h): t.area([(x-h*.8,y+2),(x+h*.3,y+2),(x+h*.1,y+h*.2),(x-h*.8,y+h*.18)],SH,strength=.45,over=True); Q=[(x,y)]+[(x+h*.62*math.cos(a),y-h*.18-h*.66*math.sin(a)) for a in np.linspace(-.1,math.pi+.1,12)]; t.area(Q,'#f0a088',edge=.9); [t.line([(x,y-1),(x+h*.55*math.cos(a),y-h*.18-h*.58*math.sin(a))],1.2,'#b8503f') for a in np.linspace(.35,2.8,6)]
def c_pieces(v):
    X,Y=v((250,900),(720,460)); h=v(21,22); o={'closes.day':lambda t:post(t,v,X,Y,h*.74,'worth',False),'write.day':lambda t:sheet_letter(t,X,Y,h),'talk.day':lambda t:post(t,v,X,Y,h*.8,'talking',False),'ask.day':lambda t:shell_(t,X,Y,h)}
    def today(t):                  # the sun stands on this one: high dry sand, gold, a rim of light, her red flag beside the number
        w,h=cell_wh(v,0); x0,y0=v(0,X-6),Y-v(0,4); r=random.Random(2); n=v(26,24)
        U=[(x,y0+v(6,2)+4*math.sin(x/37)+r.uniform(-1,1)) for x in np.linspace(x0-6,x0+w+v(8,-10),n)]; D=[(x,y0+h-v(7,8)+4*math.sin(x/43+1)+r.uniform(-1,1)) for x in np.linspace(x0+w+v(8,-10),x0-6,n)]; Q=U+([] if not v.desk else [(x0+w-4,y0+h*.3),(x0+w-7,y0+h*.7)])+D
        t.area([(a+v(0,3),b+5) for a,b in Q],'#a8703a',strength=.8,rough=.3); t.area(Q,lambda x,y:mix('#ffd75e','#ffb43a',np.clip(np.hypot(x-(x0+w*.2),y-(y0+h*.4))/v(330,300)+.1*np.sin(x/31+y/17),0,1)),along=4,length=26,glow=t.night); t.line(U,2.6,'#fff6cf',end=1); t.line(U[:1]+[(a,b+7) for a,b in U[1:-1]],1.2,'#ffeaa0',end=.3)
        a,b=x0+v(368,304),y0+v(52,64); t.area([(a-2,b+v(22,34)),(a+3,b+v(22,34)),(a+34,b+v(34,48)),(a+30,b+v(37,52))],'#a8703a',strength=.7,over=True); t.line([(a,b+v(24,36)),(a+1,b-v(30,42))],4,'#7a4f3c',end=4); t.line([(a-1,b+v(22,34)),(a,b-v(28,40))],1.2,'#ffdca0'); t.area(curve([(a,b-v(30,42)),(a-v(16,22),b-v(26,36)),(a-v(34,46),b-v(30,40)),(a-v(28,38),b-v(20,28)),(a-v(34,46),b-v(10,14)),(a-v(16,22),b-v(8,11)),(a,b-v(12,17)),(a,b-v(30,42))],4),'#d9402a',edge=1); t.line(curve([(a-3,b-v(26,37)),(a-v(16,22),b-v(22,31)),(a-v(28,38),b-v(26,35))],4),1.3,'#ff9a78')
    def sunday(t):                 # the coming Sunday: a band of rose shell sand and a small white flag; second to today, before all the rest
        w,h=v((392,73),(166,152)); x0,y0=v(-1,X-6),Y; r=random.Random(5); U=[(x,y0+3+2*math.sin(x/29)+r.uniform(-.7,.7)) for x in np.linspace(x0-3,x0+w,20)]; D=[(x,y0+h-3+2*math.sin(x/33)+r.uniform(-.7,.7)) for x in np.linspace(x0+w,x0-3,20)]
        t.area(U+D,lambda x,y:mix(mix('#f8b493','#ee9a7c',np.clip((y-y0)/h+.15*np.sin(x/27),0,1)),'#a8402f',np.clip((v(104,0)-x)/34,0,v(1,0))),along=2,length=22,strength=.92,rough=.15); t.line(U,1.6,'#ffe6d2',end=.6); a,b=x0+v(372,150),y0+v(34,26); t.line([(a,b+v(22,24)),(a+.6,b-v(16,18))],2.6,'#7a4f3c',end=2.6); t.area([(a,b-v(16,18)),(a-19,b-v(11,13)),(a,b-v(4,6))],'#fffaf0',edge=.9)
    def groyne(t):
        for i in range(v(13,9)): a=X-v(150,0)+(i*v(24,0)); b=Y+(0 if not v.desk else i*18); t.line([(a,b),(a+1,b-v(9,12))],v(5,5),('#7a4f3c','#a8704a')[i%2]); t.line([(a-2,b-v(9,12)),(a+3,b-v(9,12))],2,'#ffdca0')
    o['today.is']=today; o['sunday.is']=sunday; o['week.begins']=groyne; return o,(X,Y)
def c_events():
    import datetime as D
    t0=D.date(2026,12,24); d=lambda s:(D.date.fromisoformat(str(s)[:10])-t0).days; ev=[[] for _ in range(28)]; L=[j for j in JOBS if j['st'] in('worth','perhaps','sent','talking','no') and 0<=d(j['deadline'])<28]
    W=sorted([j for j in JOBS if j['st']=='worth'],key=lambda j:j['deadline']); used=set()
    for j in W:                                                                                                                                                   # one letter a day, each before its job closes: the nearest first
        k=next((q for q in range(0,28) if q not in used and q<=d(j['deadline'])),None)
        if k is not None: used.add(k); ev[k].append(('write',j))
    for j in L:
        if j['st']!='no': ev[d(j['deadline'])].append(('closes',j))
        if j['st']=='sent' and d(j['deadline'])+1<28: ev[d(j['deadline'])+1].append(('ask',j))
    ev[5].append(('talk',FACTS['kystnaer'])); return ev,t0
def slot(v,d,i,n=4):
    x,y=cell(v,d)
    if d==0: return ((150,y+(94 if n==1 else 66+i*52)) if n<3 else (146+(i%2)*122,y+66+(i//2)*52)) if not v.desk else (x+34,y+108+i*40)
    return ((144,y+(48 if n==1 else 34+i*34)) if n<3 else (140+(i%2)*126,y+34+(i//2)*34)) if not v.desk else (x+16,y+62+i*31)
def c_put(v):
    import datetime as D
    ev,t0=c_events(); out=[]; x,y=cell(v,0); at=lambda d:(v(250,cell(v,d)[0]),cell(v,d)[1]); out.append(('today.is',at(0))); sd=next(q for q in range(1,8) if (t0+D.timedelta(q)).weekday()==6); out.append(('sunday.is',at(sd)))
    for d in range(28):
        x,y=cell(v,d); a=t0+D.timedelta(d); u,b=(20,y+36) if not v.desk else (x+6,y+22); dark=not v.desk and d>0
        if d==0: v.say('weekday.0',a.strftime('%A'),v(20,24),v(20,x+14),y+v(50,40),v(110,150),'#7a2a1c',weight=900,night='#7a2a1c'); v.say('date.0',str(a.day),v(58,58),v(20,x+168),y+v(104,58),v(90,90),NAVY,night=NAVY)
        else: v.say(f'weekday.{d}',a.strftime('%a'),v(17,16),u,b,44,'#fff6e0' if dark else NAVY,weight=700,night='#fff6e0' if d else NAVY); d and v.say(f'date.{d}',str(a.day),v(24,20),u+v(0,42),b+v(24,0),44,'#fff6e0' if dark else '#a8361f' if not d else NAVY,night='#ffd98a' if d else NAVY)
        if a.weekday()==0 and d: out.append(('week.begins',(270,y) if not v.desk else (x-9,y+4)))
        n=len(ev[d])
        for i,(k,j) in enumerate(ev[d][:4]):
            X0,Y0=slot(v,d,i,n); w=(v(214 if n<3 else 92,142 if d>6 else 118)) if d else v(192 if n<3 else 86,220); z=v(17 if n<3 else 15.5,15) if d else v(21 if n<3 else 17,19); q=wide(j['company'],B9,z); z=round(max(13,z*min(1,w/q)),1); full=wide(j['company'],B9,z)<=w+2; out.append((k+'.day',(X0,Y0)))
            v.say(f'item.{d}.{i}',j['company'] if full else next(j['company'][:m].rstrip(' ,')+'…' for m in range(24,3,-1) if wide(j['company'][:m]+'…',B9,z)<=w),z,X0+v(22,21),Y0-v(5,4),w,NAVY,1,night='#fff6e0' if d else NAVY)
    return out,dict(days=[dict(cell=[round(c,1) for c in cell(v,d)],size=cell_wh(v,d),one_or_two=[[round(c,1) for c in slot(v,d,i,2)] for i in range(2)],alone=[round(c,1) for c in slot(v,d,0,1)],items=[[round(c,1) for c in slot(v,d,i)] for i in range(4)]) for d in range(28)],row=v(76,188),today=0,first=v(176,240),today_at=at(0),sunday_at={q:at(q) for q in range(1,8)},how='copy today.is to today_at and sunday.is to sunday_at[days until the coming Sunday, 1 to 7]; both lie under all else; today is always the first cell')
# ============================================================ D where
import coast
d_ground=coast.ground
def d_pieces(v):
    X,Y=v((120,430),(420,440)); K=v(21,25); return {f'pile.{st}':(lambda t,st=st:post(t,v,X,Y,K,st,False)) for st in STATE},(X,Y)
def d_put(v): return coast.words(v)
# ============================================================
def height(k,desk):
    if desk: return {'where':900,'weeks':974}.get(k) or int(b_layout(V3(True,False,3000))[3]+60)
    if k=='worth': return int(b_layout(V3(False,False,3000))[3]+70)
    return 250+176+27*76+70 if k=='weeks' else 1768
def make(k,form,px,look=False):
    desk,night=form.startswith('desk'),form.endswith('night'); v=V3(desk,night,height(k,desk)); D_=OUTV+k+'/'; g,pf,put={'worth':(b_ground,b_pieces,b_put),'weeks':(c_ground,c_pieces,c_put),'where':(d_ground,d_pieces,d_put)}[k]; [os.makedirs(D_+q,exist_ok=True) for q in('ground','pieces/'+form)]
    s=one.new(v,px); g(s,v); im=Image.fromarray((s.pull()*255+.5).astype(np.uint8)); im.save(D_+f'ground/{form}.png',compress_level=6) if not look else None; pcs,(X,Y)=pf(v); out,pl=put(v); w=im.convert('RGBA'); K={}
    for n,(name,draw) in enumerate(pcs.items()):
        q,at_=one.alone(v,draw,px,7+n); K[name]=(q,at_)
        if not look: a=Image.new('RGBA',im.size); a.paste(q,at_); a.save(D_+f'pieces/{form}/{name}.png',compress_level=4)
    for name,(x,y) in out:
        q,(a,b)=K[name]; t=Image.new('RGBA',im.size) if False else None; ox,oy=a+round((x-X)*px),b+round((y-Y)*px); cx,cy=max(0,-ox),max(0,-oy); q=q.crop((cx,cy,q.width,q.height)); w.alpha_composite(q,(max(0,ox),max(0,oy))) if ox<w.width and oy<w.height else None
    one_words=dict(v.W); q,at_=one.alone(v,lambda t:print_words(t,v),px,3); a=Image.new('RGBA',im.size); a.paste(q,at_); w.alpha_composite(a); w=w.convert('RGB'); pl.update(home=[X,Y],size=[v.w,v.h]) if k!='where' else pl.update(piece_drawn_at=[X,Y],size=[v.w,v.h])
    json.dump(dict(words=one.words_json(v),W=v.W,places=pl,H=v.h),open(D_+f'{form}.told.json','w'),ensure_ascii=False)
    if look: w.save(D_+f'{form}-look.png')
    else: (os.path.exists(D_+f'{form}.png') and os.remove(D_+f'{form}.png'), os.link(D_+f'ground/{form}.png',D_+f'{form}.png')); w.quantize(256,dither=0).save(D_+f'filled-{form}.png')
SAY={'worth':dict(line='a line between two groups',dry='dry sand under one of the best',span='from the least to the most they pay',home='days at home, one key each',water='water in the work',language='the language: hers, or not yet'),'weeks':dict(closes='a job closes',write='a letter to write',talk='a talk',ask='time to ask again',today='today',sunday='the coming Sunday',week='a new week begins'),'where':{}}
def tellall():
    for k in('worth','weeks','where'):
        D_=OUTV+k+'/'
        if not all(os.path.exists(D_+f+'.told.json') for f in('phone','desk')): continue
        v=V3(False,False,3000); pcs={'worth':b_pieces,'weeks':c_pieces,'where':d_pieces}[k](v)[0]; o={n.split('.')[0]:dict(says=SAY[k].get(n.split('.')[0],'a job: the pile as on its own page'),over=3,first=None) for n in pcs}; one.tell(D_,o,{'phone':[18,690],'desk':[0,900]}); json.dump({f:json.load(open(D_+f+'.told.json'))['places'] for f in('phone','desk')},open(D_+'places.json','w'),indent=1)
if __name__=='__main__' and sys.argv[1]=='tell': tellall()
elif __name__=='__main__': make(sys.argv[1],sys.argv[2],float(sys.argv[3]),len(sys.argv)>4); print('done',*sys.argv[1:3])
