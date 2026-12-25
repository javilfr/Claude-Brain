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
        s.area(Q,c,edge=.7) if ok else s.line(Q+[Q[0]],1.6,c,smooth=False)
        s.line([(x+h*.3,y-h*.62),(x+h*.55,y-h*.42),(x+h*.98,y-h*.8)],1.9,'#fdf6ea',smooth=False) if ok else s.line([(x+h*.35,y-h*.6),(x+h*.9,y-h*.6)],1.6,c)
def span(s,x,y,w):
    """what they pay, from the least to the most: a floating line between two corks"""
    s.line([(x-w/2,y),(x,y+1.2),(x+w/2,y)],3.4,'#ff9a5a'); [s.area(oval(x+d*w/2,y,3.6,3),'#e2472c',edge=.7) for d in(-1,1)]
# ============================================================ B worth
GRP=[('worth',('worth',),'Worth it'),('sent',('talking','sent'),'Sent, in talks'),('perhaps',('perhaps',),'Perhaps'),('no',('no',),'Leave it'),('over',('over',),'Over')]
def pay(v,k): return v(196+(k-40)*2.92,262+(k-40)*18.6)
def b_layout(v):
    """where the page puts each job; the rule stands in places.json"""
    P_,G,W={},{},{}; y=v(372,200)
    for g,sts,word in GRP:
        J=sorted([j for j in JOBS if j['st'] in sts],key=lambda j:(sts.index(j['st']),-j['from'])); 
        if not v.desk:
            G[g]=(0,y); W[g]=(20,y+26,word); y+=46
            for j in J: P_[j['id']]=dict(post=(pay(v,(j['from']+j['to'])/2000),y+36),span=(pay(v,(j['from']+j['to'])/2000),y+39),name=(20,y+18),marks=(20,y+40)); y+=54
            y+=12
        else:
            rows=[]; G[g]=(0,y-19); W[g]=(24,y+10,word)
            for j in sorted(J,key=lambda j:j['from']+j['to']):
                m=(j['from']+j['to'])/2000; x=pay(v,m); nw=wide(j['company'],B9,16.5); w=nw+16+(j['homeDays']*9+12 if j['homeDays'] else 0)+(22 if j.get('water') else 0)+22; a,b=(x-32-w,x+28) if x-32-w>150 and m<54 else (x-28,x+32+w); left=a<x-40
                for r,R in enumerate(rows):
                    if all(b<c-10 or a>d+10 for c,d in R): break
                else: rows.append([]); r=len(rows)-1; R=rows[-1]
                R.append((a,b)); yy=y+r*31; q=x-26-w if left else x+26; P_[j['id']]=dict(post=(x,yy+13),span=(x,yy+15),name=(q,yy+4),marks=(q+nw+14,yy+5))
            y+=len(rows)*31+10
    return P_,G,W,y
def b_ground(s,v):
    r=random.Random(3); hz=v(150,112); day(s,v,hz,'cold',v((300,136),(1180,100)),77); H=v.h
    s.area([(-5,hz+2)]+[(x,hz-v(5,6)-3*math.sin(x/31)) for x in np.linspace(-5,v(170,700),20)]+[(v(200,760),hz+2)],'#5f7a9c'); flat_trees(s,v(20,60),v(130,560),hz+1,v(5,7),4,'#4f5a78',7)
    s.area(box(-5,hz,v.w+10,H-hz+9),lambda x,y:mix(mix('#8fc6d8','#2a6296',np.clip((y-hz)/v(170,90),0,1)),'#143c74',np.clip((y-hz-v(170,90))/v(900,500)+.12*np.sin(x/90+y/160),0,1)),along=0,length=32); ripples(s,v,hz+4,H,('#8fcbe0','#3f7fb4','#17457c'),4,.5)
    e=v(lambda y:176+7*math.sin(y/47)+4*math.sin(y/19),lambda y:150+9*math.sin(y/61)+5*math.sin(y/23)); ys=np.linspace(v(330,176),H+5,v(90,40)); q=[(float(e(y)*(np.clip((y-v(330,176))/v(40,40),0,1)**.4)),float(y)) for y in ys]
    s.area([(a+v(7,10),b) for a,b in q]+[(-5,H+5),(-5,v(330,176))],'#cfe3e6',rough=.35); s.area(q+[(-5,H+5),(-5,v(330,176))],lambda x,y:mix('#f3dcae','#e3bd84',np.clip(x/v(210,170)+.25*np.sin(y/37),0,1)),along=80,length=22); s.area(q+[(a-v(8,11),b) for a,b in q[::-1]],'#c99a6a',strength=.7,rough=.3)
    for i in range(v(70,40)): pebble_(s,v,r.uniform(2,v(12,16)) if r.random()<.6 else e(1)-r.uniform(4,14),r.uniform(v(350,200),H),r.uniform(2,4)) if False else s.area(oval(r.uniform(2,v(170,140)),r.uniform(v(350,200),H),r.uniform(.8,2.4)),r.choice(('#b98a5a','#9a7a70','#fff3d8')))
    for k in range(40,101,v(20,10)):                                                                                                                                  # the scale: a peg every ten thousand, a thread of foam below it down to the foot
        x=pay(v,k); y0=v(300,168); s.line([(x,y0),(x,y0-v(22,20))],4.2,'#c98a4a'); s.line([(x-1.2,y0-1),(x-1.2,y0-v(21,19))],1.1,'#ffdca0'); s.words(str(k),B9,v(14,16),x,y0-v(27,25),'#fff6e0',align='center'); s.strokes([([(x,y),(x+r.uniform(-.8,.8),y+v(7,7))],1.1,'#7fb4d2',.4) for y in np.arange(v(330,184),H,v(17,17))])
    x=pay(v,52); y0=v(300,150); s.line([(x+3,y0+20),(x+4,H+5)],6,'#0f2c5c'); s.line([(x+1.2*math.sin(y/23),y) for y in np.linspace(y0-v(24,8),H+5,v(120,60))],v(4.6,5.5),'#ffc83a'); s.strokes([([(x-1.6,y),(x+1.8,y+4)],1.1,'#a8641f',.6) for y in np.arange(y0,H,9)])     # hers: the yellow rope
    for y in np.arange(y0+v(70,60),H,v(108,116)): s.area(oval(x,y,v(7,8.5),v(8.5,10)),'#e2472c',edge=1); s.area(box(x-v(6.6,8),y-2,v(13,16),4),'#fdf6ea')
    s.area(oval(x,y0-v(40,10),v(10,12)),'#ffc83a',edge=1.2); s.area(oval(x,y0-v(40,10),v(4,5)),'#e2472c')
    v.say('title','Which are worth it',v(33,40),v(20,64),v(66,56),v(350,560),'#fff6e0'); v.say('under','Most pay at the right, best at the top',v(18,19),v(20,420),v(94,54),350,'#fff6e0',weight=700); v.say('yours','yours now, 52,000',v(17,18),v(x-70,x+18),v(240,128),v(150,190),'#fff6e0',align=v('center','left'))
def b_pieces(v):
    X,Y=v((290,900),(720,500)); K=v(26,23); o={f'pile.{st}':(lambda t,st=st:post(t,v,X,Y,K,st)) for st in STATE}
    o.update({f'span.{n}':(lambda t,n=n:span(t,X,Y,n*v(2.92,18.6))) for n in range(5,16)}); o.update({f'{a}.{b}':(lambda t,k=k:mark(t,k,X,Y,v(17,15),not v.desk)) for a,b,k in(('home','1','home1'),('home','2','home2'),('home','3','home3'),('water','is','water'),('language','hers','tongue-hers'),('language','not','tongue-not'))})
    def rope(t): y=Y; x0=v(0,0); t.area([(-5,y+1),(v(120,120),y-1),(v(172,150),y+2),(v(172,150),y+4),(-5,y+4)],'#c99a6a',rough=.3,strength=.6); t.line(curve([(v(172,150),y+2),(v.w*.6,y+5),(v.w+5,y+1)],10),1.6,'#f3e2c0'); [t.area(oval(x,y+4,3.4,2.6),'#d9a868',edge=.6) for x in np.linspace(v(200,200),v.w-14,v(7,26))]
    o['line.rest']=rope; return o,(X,Y)
def b_put(v):
    P_,G,W,_=b_layout(v); out=[(f'line.rest',(v(290,720),y)) for g,(x,y) in G.items() if g!='worth']
    for j in JOBS:
        p=P_[j['id']]; out+=[(f"span.{min(15,max(5,round((j['to']-j['from'])/1000)))}",p['span']),(f"pile.{j['st']}",p['post'])]; x,y=p['marks']; h=j['homeDays']
        if h: out.append((f'home.{h}',(x,y))); x+=h*v(10.6,9.4)+12
        if j.get('water'): out.append(('water.is',(x,y))); x+=v(24,22)
        out.append((f"language.{'hers' if j['language']['ok'] else 'not'}",(x,y)))
        v.say('name.'+j['id'],j['company'],v(16.5,16.5),*p['name'],v(146,190),v(NAVY,'#fff6e0'),night='#fff6e0') if v.desk or wide(j['company'],B9,16.5)<146 else v.say('name.'+j['id'],j['company'],round(16.5*146/wide(j['company'],B9,16.5),1),*p['name'],146,NAVY,night='#fff6e0')
    for g,(x,y,t) in W.items(): v.say('group.'+g,t,v(21,20),x,y,v(200,124),v('#a8361f','#a8361f'),v(1,3),night='#ffb46a',lead=1.05)
    return out,dict(jobs={k:{a:[round(c,1) for c in b] for a,b in p.items()} for k,p in P_.items()},lines={g:[round(c,1) for c in b] for g,b in G.items()},pay=dict(x40=pay(v,40),per_thousand=v(2.92,18.6)),row=v(54,31),group=v(58,10))
# ============================================================ C weeks
def cell(v,d): return (0,250+d*76) if not v.desk else (28+(d%7)*199,132+(d//7)*188)
SH0=lambda v,y:v(104+16*math.sin(y/210)+6*math.sin(y/61),0)
def c_ground(s,v):
    r=random.Random(5); H=v.h
    if not v.desk:
        hz=170; day(s,v,hz,'rose',(80,156),88); sun_(s,80,152,11); s.area(box(-5,hz,v.w+10,H-hz+9),lambda x,y:mix(mix('#ffbe98','#5a94c0',np.clip((y-hz)/110,0,1)),'#1a4a84',np.clip((y-hz-90)/900,0,1)),along=0,length=30); ripples(s,v,hz+4,H,('#a9d6e6','#3f7fb4','#17457c'),4,.6)
        f=lambda y:SH0(v,y)-14 if y>250 else lerp(400,SH0(v,250)-14,np.clip((y-196)/54,0,1)**.6); ys=np.linspace(196,H+5,150); q=[(float(f(y)),float(y)) for y in ys]; s.area([(a-13-4*math.sin(b/17),b) for a,b in q]+[(v.w+5,H+5),(v.w+5,196)],'#f3efe0',rough=.35); s.area([(a-3*math.sin(b/23),b) for a,b in q]+[(v.w+5,H+5),(v.w+5,196)],lambda x,y:mix('#d3a878','#f3dcae',np.clip((x-90)/60+.2*np.sin(y/41),0,1)),along=80,length=24)
        s.area([(a,b) for a,b in q]+[(a+11+3*math.sin(b/13),b) for a,b in q[::-1]],'#a9805e',strength=.6,rough=.3)
        for d in range(28): x,y=cell(v,d); s.line(curve([(SH0(v,y)+10,y+74),(230,y+72+3*math.sin(d)),(395,y+75)],6),1.2,'#c99a6a',end=.5)
        for i in range(260): s.area(oval(r.uniform(110,390),r.uniform(260,H),r.uniform(.7,2)),r.choice(('#b98a5a','#fff3d8','#9a7a70')))
    else:
        hz=66; day(s,v,hz,'rose',(1180,56),88); sun_(s,1180,54,11); s.area(box(-5,hz,v.w+10,H-hz+9),lambda x,y:mix('#ffbe98','#2f6ea4',np.clip((y-hz)/50,0,1)),along=0,length=30); ripples(s,v,hz+3,H,('#a9d6e6','#3f7fb4','#17457c'),4,.6)
        for w in range(4):                                                                                                                                      # four bars of sand, one tide after the other
            y=cell(v,w*7)[1]; T_=[(x,y-6+5*math.sin(x/71+w*2)+3*math.sin(x/29)) for x in np.linspace(-5,v.w+5,60)]; B_=[(x,y+158+5*math.sin(x/83+w)+3*math.sin(x/31)) for x in np.linspace(v.w+5,-5,60)]; s.area([(a,b-7) for a,b in T_]+[(a,b+8) for a,b in B_],'#f3efe0',rough=.35); s.area(T_+B_,lambda x,yy,y=y:mix('#f6e0b6','#dcb27e',np.clip((yy-y)/170+.12*np.sin(x/60),0,1)),along=2,length=26); s.area(B_+[(a,b-9) for a,b in B_[::-1]],'#a9805e',strength=.55,rough=.3)
            for d in range(1,7): x=cell(v,d)[0]-9; s.line(curve([(x,y+8),(x+3,y+80),(x-1,y+146)],6),1.2,'#c99a6a',end=.5)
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
    X,Y=v((250,900),(720,460)); h=v(21,22); o={'closes.day':lambda t:post(t,v,X,Y,h*1.12,'worth',False),'write.day':lambda t:sheet_letter(t,X,Y,h),'talk.day':lambda t:post(t,v,X,Y,h*1.0,'talking',False),'ask.day':lambda t:shell_(t,X,Y,h)}
    def today(t): (t.area(curve([(X-v(66,84),Y-v(20,14)),(X,Y-v(34,28)),(X+v(66,84),Y-v(20,14)),(X+v(62,84),Y+v(14,10)),(X,Y+v(22,16)),(X-v(64,84),Y+v(14,10)),(X-v(66,84),Y-v(20,14))],8),'#ffcf5a',strength=.85,rough=.25))
    def groyne(t):
        for i in range(v(13,9)): a=X-v(150,0)+(i*v(24,0)); b=Y+(0 if not v.desk else i*18); t.line([(a,b),(a+1,b-v(9,12))],v(5,5),('#7a4f3c','#a8704a')[i%2]); t.line([(a-2,b-v(9,12)),(a+3,b-v(9,12))],2,'#ffdca0')
    o['today.is']=today; o['week.begins']=groyne; return o,(X,Y)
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
    x,y=cell(v,d); return ((144,y+(48 if n==1 else 34+i*34)) if n<3 else (140+(i%2)*126,y+34+(i//2)*34)) if not v.desk else (x+16,y+62+i*31)
def c_put(v):
    import datetime as D
    ev,t0=c_events(); out=[]; x,y=cell(v,0); out.append(('today.is',(x+v(62,88),y+v(40,16)) if not v.desk else (x+86,y+17)))
    for d in range(28):
        x,y=cell(v,d); a=t0+D.timedelta(d); u,b=(20,y+36) if not v.desk else (x+6,y+22); dark=not v.desk and d>0
        v.say(f'weekday.{d}',a.strftime('%a'),v(17,16),u,b,44,'#fff6e0' if dark else NAVY,weight=700,night='#fff6e0' if d else NAVY); v.say(f'date.{d}',str(a.day),v(24,20),u+v(0,42),b+v(24,0),44,'#fff6e0' if dark else '#a8361f' if not d else NAVY,night='#ffd98a' if d else NAVY)
        if a.weekday()==0 and d: out.append(('week.begins',(270,y) if not v.desk else (x-9,y+4)))
        n=len(ev[d])
        for i,(k,j) in enumerate(ev[d][:4]):
            X0,Y0=slot(v,d,i,n); w=(v(214 if n<3 else 92,142)); z=v(17 if n<3 else 15.5,15); q=wide(j['company'],B9,z); z=round(max(13,z*min(1,w/q)),1); full=wide(j['company'],B9,z)<=w+2; out.append((k+'.day',(X0,Y0)))
            v.say(f'item.{d}.{i}',j['company'] if full else next(j['company'][:m].rstrip(' ,')+'…' for m in range(24,3,-1) if wide(j['company'][:m]+'…',B9,z)<=w),z,X0+v(22,21),Y0-v(5,4),w,NAVY,1,night='#fff6e0')
    return out,dict(days=[dict(cell=[round(c,1) for c in cell(v,d)],one_or_two=[[round(c,1) for c in slot(v,d,i,2)] for i in range(2)],alone=[round(c,1) for c in slot(v,d,0,1)],items=[[round(c,1) for c in slot(v,d,i)] for i in range(4)]) for d in range(28)],row=v(76,188),today=0)
# ============================================================ D where
def proj(v,la,lo):
    d=json.load(open(OUTV+'where/base/map.json')); p=d['point']; a,b,a0,b0=map(math.radians,(la,lo,p['lat0'],p['lon0'])); k=math.sqrt(2/(1+math.sin(a0)*math.sin(a)+math.cos(a0)*math.cos(a)*math.cos(b-b0))); X=p['x0']+p['k']*p['R']*k*math.cos(a)*math.sin(b-b0)/1000*(1000 if p['k']<.01 else 1); Y=p['y0']-p['k']*p['R']*k*(math.cos(a0)*math.sin(a)-math.sin(a0)*math.cos(a)*math.cos(b-b0))/1000*(1000 if p['k']<.01 else 1); return onmap(v,X,Y)
def onmap(v,X,Y):
    p=json.load(open(OUTV+'where/base/map.json'))['point']; q=p['k']*1000; f=v(.336,.575)/q; return (v(192,700)+(X-p['x0'])*f, v(452,462)+(Y-p['y0'])*f)
HOMEXY=(53.0833,8.8133)
def d_layout(v):
    """each true town and beside it, on a thread, the piles of its jobs: pushed apart until none covers another"""
    J=[j for j in JOBS]; T_={j['id']:proj(v,j['where']['lat'],j['where']['lon']) for j in J}; hx=proj(v,*HOMEXY); r=random.Random(2); A={i:[x+r.uniform(-3,3)+(10 if x>v(200,650) else -10),y+r.uniform(-3,3)] for i,(x,y) in T_.items()}; dx,dy=(30,41) if not v.desk else (140,44); ids=list(A)
    fix={} if not v.desk else {'bolig-nord':(600,322),'fjord-falk':(600,368),'city-of-vejle':(600,414),'hav-hede':(600,460),'marsk':(600,506),'stadtgruen-kiel':(600,552),'alster-plan':(600,598),'nordhavn-studio':(1090,404),'kante-landskab':(1090,450),'fold':(1090,496),'broen':(1090,542),'skov-studio':(1090,588),'terra-nord':(1090,634),'stadt-luebeck-gruenflaechen':(1090,680),'studio-weide':(960,690),'studio-mol':(440,664),'polder-office':(420,712),'gruen-hoch-drei':(600,648),'blau-gruen-partner':(716,776),'municipality-of-ghent':(400,806)}
    for it in range(1500):
        for i in fix: A[i][:]=fix[i]
        for i in ids: A[i][0]+=(T_[i][0]-A[i][0])*.012; A[i][1]+=(T_[i][1]-A[i][1])*.012
        for n,i in enumerate(ids):
            for k in ids[n+1:]+['home']:
                a=A[i]; b=A[k] if k!='home' else [hx[0],hx[1]+4]; u,w=a[0]-b[0],a[1]-b[1]; ox,oy=dx-abs(u),dy-abs(w)
                if ox>0 and oy>0:
                    if ox*(dy/dx)<oy: p=ox*.5*(1 if u>=0 else -1); a[0]+=p; b[0]-=p
                    else: p=oy*.5*(1 if w>=0 else -1); a[1]+=p; b[1]-=p
            A[i][0]=min(max(A[i][0],v(22,40)),v.w-v(22,110)); A[i][1]=min(max(A[i][1],v(186,60)),v(742,868))
    for i in fix: A[i][:]=fix[i]
    return T_,A,hx
def d_ground(s,v):
    import cv2
    m=np.asarray(Image.open(OUTV+'where/base/map.png').convert('RGB'))[...,0]>127; m=cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_OPEN,np.ones((2,2),np.uint8)); s.area(box(-5,-5,v.w+10,v.h+10),lambda x,y:mix('#1f568e','#17407a',np.clip(y/v.h+.2*np.sin(x/80+y/110),0,1)),along=0,length=30); ripples(s,v,4,v.h,('#5f9cc6','#2f6ea4','#143a70'),4,.55)
    C,hi=cv2.findContours(m,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_SIMPLE); L=[];Hs=[]
    for c,h in zip(C,hi[0]):
        if cv2.contourArea(c)<v(26,12): continue
        p=[onmap(v,float(a),float(b)) for a,b in c[:,0]]
        if max(q[0] for q in p)<-20 or min(q[0] for q in p)>v.w+20: continue
        (L if h[3]<0 else Hs).append(p)
    for w,c in((13,'#2f7aae'),(6,'#6fb4d0')): [s.line(p+[p[0]],w,c,smooth=False) for p in L if len(p)>3]
    for p in L: s.area([(a+2,b+3) for a,b in p],'#0f2f60',strength=.8); s.area(p,lambda x,y:mix(mix('#eef3f2','#b9cf9a',np.clip((y-v(230,150))/v(190,260),0,1)),'#e6cf94',np.clip((y-v(440,430))/v(180,330)+.18*np.sin(x/37+y/29),0,1)),along=-20,length=22,edge=.8,edge_colour='#fdf0d0')
    [s.area(p,'#4f94bc',edge=.4) for p in Hs]; r=random.Random(4); W_=lambda x,y:0<=x<v.w and 0<=y<v.h
    def land(x,y):
        p=json.load(open(OUTV+'where/base/map.json'))['point']; f=v(.336,.575)/(p['k']*1000); X=int((x-v(192,700))/f+p['x0']); Y=int((y-v(452,462))/f+p['y0']); return all(0<=X+a<m.shape[1] and 0<=Y+b<m.shape[0] and m[Y+b,X+a] for a in(-9,0,9) for b in(-9,0))
    S_=[(r.uniform(0,v.w),r.uniform(0,v.h)) for _ in range(v(900,2600))]
    for x,y in sorted([q for q in S_ if land(*q)],key=lambda q:q[1]):
        n=y<v(400,370); h=v(8,10)*r.uniform(.7,1.2)
        if n and x<v(330,960) and r.random()<.5: s.area([(x-h,y+h*.5),(x-h*.2,y-h*.8),(x+h,y+h*.5)],'#8fa6c0',edge=.5); s.area([(x-h*.55,y-h*.2),(x-h*.2,y-h*.8),(x+h*.35,y-h*.1),(x,y-h*.3)],'#ffffff')
        elif n or r.random()<.3: s.area([(x-h*.3,y+h*.4),(x,y-h*.7),(x+h*.3,y+h*.4)],r.choice(('#4f7a5a','#6f9a5a','#3f6a58')),rough=.2)
        elif r.random()<.5: s.strokes([([(x,y),(x+h*.8,y-1)],1.2,r.choice(('#b9a04e','#8fae5c','#c98a4a')),.3)])
    T_,A_,hx=d_layout(v)
    for i,(x,y) in T_.items(): a,b=A_[i]; s.line([(x,y),((x+a)/2+2,(y+b)/2+3),(a,b)],1.9,'#d8432c') if math.hypot(a-x,b-y)>7 else None
    for x,y in set((round(x,1),round(y,1)) for x,y in T_.values()): s.area(oval(x,y,v(3.4,4.4)),'#e2472c',edge=1,edge_colour='#fdf6ea')
    if v.desk:
        o=type(s).dusk; lamplit(s,.7)
        for n,(i,(a,b)) in enumerate(A_.items()): q=[(a+12,b-17+n%3-1),(a+117,b-17-n%3+1),(a+118,b+15),(a+12,b+15.5)]; s.area([(c-2,d+3) for c,d in q],SH,strength=.5,over=True,soft=1); s.area(q,'#fdf4de',along=1,edge=.6); s.line([(a+2,b+2),(a+14,b)],1.2,'#d8432c')
        s.__dict__.pop('dusk',None)
    x,y=hx; k=v(1,1.35); s.area(oval(x,y-4,v(22,30)),'#ffcf5a',soft=9,strength=.75,over=True,glow=s.night); s.area([(x-9*k,y+8*k),(x-9*k,y-6*k),(x,y-15*k),(x+9*k,y-6*k),(x+9*k,y+8*k)],'#c8402c',edge=1); s.line([(x-11*k,y-4*k),(x,y-16*k),(x+11*k,y-4*k)],2.6*k,'#fdf6ea',smooth=False); s.area(box(x-3*k,y-2*k,6*k,10*k),'#ffd061',edge=.6)
    boat(s,*v((60,330),(250,330)),v(34,56)); gulls(s,v,v(((110,250,8),(130,240,6)),((420,240,12),(470,226,9)))); c='#fff6e0'
    v.say('title','Where they are',v(33,40),v(20,64),v(66,70),v(250,420),c); v.say('under','from Bremen, by train',v(18,20),v(20,66),v(94,100),v(230,300),c,weight=700)
    if not v.desk: s.area(curve([(-10,770),(90,760),(210,768),(395,758)],8).tolist()+[(400,850),(-10,850)] if hasattr(curve([(0,0),(1,1),(2,0)],3),'tolist') else [(-10,770),(90,760),(210,766),(400,758),(400,850),(-10,850)],'#143565',rough=.25); v.say('chosen','Marsk, Ribe',22,20,796,350,c); v.say('hours','5 h 15 min by train',18,20,822,350,'#ffd98a',weight=700)
def d_pieces(v):
    X,Y=v((120,430),(420,440)); K=v(21,25); return {f'pile.{st}':(lambda t,st=st:post(t,v,X,Y,K,st,False)) for st in STATE},(X,Y)
def d_put(v):
    T_,A_,hx=d_layout(v); out=[]
    for j in sorted(JOBS,key=lambda j:A_[j['id']][1]):
        x,y=A_[j['id']]; out.append((f"pile.{j['st']}",(x,y+8)))
        if v.desk: W_=wide(j['company'],B9,14.5); v.say('name.'+j['id'],j['company'],round(max(11,14.5*min(1,97/W_)),1),x+17,y-3,104,'#fff6e0' if False else NAVY); v.say('hours.'+j['id'],hours(j['where']['train_hours']) if j['where'].get('train_hours') else 'home',13,x+17,y+11,104,'#a8361f',weight=700)
    return out,dict(jobs={i:dict(pile=[round(a,1),round(b+8,1)],town=[round(c,1) for c in T_[i]]) for i,(a,b) in A_.items()},home=[round(c,1) for c in hx])
# ============================================================
def height(k,desk):
    if desk: return 900
    if k=='worth': return int(b_layout(V3(False,False,3000))[3]+70)
    return 250+28*76+70 if k=='weeks' else 844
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
SAY={'worth':dict(line='a line between two groups',span='from the least to the most they pay',home='days at home, one key each',water='water in the work',language='the language: hers, or not yet'),'weeks':dict(closes='a job closes',write='a letter to write',talk='a talk',ask='time to ask again',today='today',week='a new week begins'),'where':{}}
def tellall():
    for k in('worth','weeks','where'):
        D_=OUTV+k+'/'
        if not all(os.path.exists(D_+f+'.told.json') for f in('phone','desk')): continue
        v=V3(False,False,3000); pcs={'worth':b_pieces,'weeks':c_pieces,'where':d_pieces}[k](v)[0]; o={n.split('.')[0]:dict(says=SAY[k].get(n.split('.')[0],'a job: the pile as on its own page'),over=3,first=None) for n in pcs}; one.tell(D_,o,{'phone':[18,690],'desk':[0,900]}); json.dump({f:json.load(open(D_+f+'.told.json'))['places'] for f in('phone','desk')},open(D_+'places.json','w'),indent=1)
if __name__=='__main__' and sys.argv[1]=='tell': tellall()
elif __name__=='__main__': make(sys.argv[1],sys.argv[2],float(sys.argv[3]),len(sys.argv)>4); print('done',*sys.argv[1:3])
