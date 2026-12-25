"""The five signals, each at its own hand of cards, the player's right hand doing it.  python signals.py <px> <out>"""
from views import *
H=1400; S=1.2; TOP=126; ROW=246
SIG=[('Hit','Tap the cloth behind your cards, or scratch it with a finger.'),
     ('Stand','Wave a flat hand, palm down, once above your cards.'),
     ('Double','An equal bet beside the first, never on top. One finger.'),
     ('Split','An equal bet beside the first, never on top. Two fingers in a V.'),
     ('Surrender','Say it, and draw a line across the cloth behind your bet.')]
NAMES={'hit':'hit','flat':'stand','one':'double','two':'split','draw':'surrender'}
def nap(c,pts,w,a=.34):
    """where a finger went, the cloth's hair lies the other way and shines"""
    from world import curve
    q=curve(pts,10); p=skia.Path(); p.moveTo(*map(float,q[0])); [p.lineTo(*map(float,z)) for z in q[1:]]; c.drawPath(p,P('#0a2050',a*.7,w*1.5,.8,cap=True)); c.drawPath(p,P('#a9c8f4',a,w,.35,cap=True)); c.drawPath(p,P('#dbe8ff',a*.7,w*.3,.2,cap=True))
def scene(px,form='phone',parts=None,words=True):
    if form=='desk': return desk(px,parts,words)
    t.reset(); on=lambda n:parts is None or n in parts; hi=3600; E=Eye(390,H,82,S*hi,hi); E.put(px); w=Words(E); A=lambda x,y,z=0:E.at(x,y,z); m=lambda x,y:(A(x,y)[0],-A(x,y)[1])
    ys=[TOP+i*ROW for i in range(5)]; bets=[None,None,((152,40),(202,42)),((216,26),(266,28)),((168,36),)]
    def printing(c):
        w(c,'Say it with your hand.',27,16,84,900,track=-.2); w(c,'Spoken words do not count here, except Surrender.',13.6,17,106,500)
        for (n,l),y in zip(SIG,ys):
            w(c,n,25,16,y+148,900,GOLD if n=='Surrender' else CREAM)
            for k,z in enumerate(wrap(l,T('Besley',500,14.6),190 if n!='Stand' else 168)): w(c,z,14.6,17,y+168+k*18.5,500)
        for i in (2,3,4):
            x,y=bets[i][0]; X,Y=m(x,ys[i]+y); c.drawCircle(X,Y,22.4,P(CREAM,.95,.9)); c.drawCircle(X,Y,23.9,P(CREAM,.9,.3))
        y=ys[0]; 
        for r,a in ((9,.34),(15,.22),(22,.12)): X,Y=m(174,y+90); c.drawCircle(X,Y,r,P('#a9c8f4',a,1.1,.5))
        y=ys[1]; nap(c,[m(30,y+126),m(8,y+84),m(12,y+36),m(34,y-2)],3.2,.3)
        y=ys[4]; nap(c,[m(118,y+86),m(170,y+82),m(200,y+84),m(240,y+80)],4.4,.5)
    x0,v0=A(0,-20); x1,v1=A(390,H+20); c=flat.Cloth(-185,185,v1-40,v0+40,px=4.6); t.cloth(c,c.make(printing,wear=[(*A(178,ys[0]+92),26,16,0,.12)]))
    def pair(a,b,x,y,dx=22,dy=-9,r=(1.5,-2.2)): playing(a[0],a[1],*A(x,y),r[0]); playing(b[0],b[1],*A(x+dx,y+dy),r[1],z=.6)
    cy=lambda i:ys[i]+58
    pair('7D','4C',56,cy(0),26); pair('TS','9H',60,cy(1),30); pair('6S','5D',52,cy(2),26)
    playing('8','S',*A(54,cy(3)),1.2); playing('8','H',*A(136,cy(3)-2),-1.8); pair('TH','6C',52,cy(4),26)
    for i in (2,3,4):
        for k,(x,y) in enumerate(bets[i]): pile([25,25],*A(x,ys[i]+y),seed=i*3+k,turn=8-20*k)
    skin=dict(sleeve=dict(long=130))
    P_=[('hit',2,(176,ys[0]+90),66,13,.6),('flat',3,(66,ys[1]+10),69,2,52),('one',2,(214,ys[2]+88),64,8,9),('two',2,(222,ys[3]+112),66,8,9),('draw',2,(238,ys[4]+84),62,14,.6)]
    for p,tp,(x,y),turn,pit,z in P_: reg('hand-'+NAMES[p],'rest',HAND.hand(p,(*A(x,y,z),z),turn=turn,tip=tp,pitch=pit,**skin))
    reg('back','rest',back(E,56,29)); t.rail((A(195,H-22)[1]+900,900),a0=70,a1=110)
    light(3.3,0,A(195,430)[1]); return E
def desk(px,parts=None,words=True):
    t.reset(); hi=2600; s=1.62; E=Eye(1440,900,80,s*hi,hi); E.put(px); w=Words(E); A=E.at; m=lambda x,y:(A(x,y)[0],-A(x,y)[1]); cx=[34+i*272 for i in range(5)]
    bet=[(60,428),(None,None),(60,428),(60,428),(60,428)]
    def printing(c):
        w(c,'Say it with your hand.',45,196,64,900,track=-.4); w(c,'Spoken words do not count here, except Surrender.',19,198,96,500)
        for (n,l),x in zip(SIG,cx):
            w(c,n,33,x,164,900,GOLD if n=='Surrender' else CREAM)
            for k,z in enumerate(wrap(l,T('Besley',500,16.5),238)): w(c,z,16.5,x+1,189+k*21,500)
        for i in range(5):
            X,Y=m(cx[i]+36,446); c.drawCircle(X,Y,22.4,P(CREAM,.95,.9)); c.drawCircle(X,Y,23.9,P(CREAM,.9,.3))
        for r,a in ((9,.34),(15,.22),(22,.12)): X,Y=m(cx[0]+138,452); c.drawCircle(X,Y,r,P('#a9c8f4',a,1.1,.5))
        x=cx[1]; nap(c,[m(x-4,298),m(x+50,246),m(x+130,232),m(x+206,262)],3.,.3)
        x=cx[4]; nap(c,[m(x-8,506),m(x+60,500),m(x+130,503),m(x+176,498)],4,.5)
    a,b=A(0,-20); a1,b1=A(1440,920); c=flat.Cloth(-475,475,b1-30,b+40,px=5); t.cloth(c,c.make(printing))
    def pair(a,b,x,y,dx=34,dy=-6,r=(1.5,-2.2)): playing(a[0],a[1],*A(x,y),r[0]); playing(b[0],b[1],*A(x+dx,y+dy),r[1],z=.6)
    y=324; pair('7D','4C',cx[0]+52,y); pair('TS','9H',cx[1]+66,y+14); pair('6S','5D',cx[2]+52,y); playing('8','S',*A(cx[3]+52,y),1.2); playing('8','H',*A(cx[3]+166,y-3),-1.8); pair('TH','6C',cx[4]+52,y)
    for i in range(5):
        for k in range(2 if i in (2,3) else 1): pile([25,25],*A(cx[i]+36+k*67,446+k*2),seed=i*3+k,turn=8-20*k)
    P_=[('hit',2,(cx[0]+140,456),16,13,.6),('flat',3,(cx[1]+96,268),10,2,52),('one',2,(cx[2]+150,486),10,8,9),('two',3,(cx[3]+176,490),6,8,9),('draw',2,(cx[4]+176,500),5,14,.6)]
    for p,tp,(x,y),turn,pit,z in P_: reg('hand-'+NAMES[p],'rest',HAND.hand(p,(*A(x,y,z),z),turn=turn,tip=tp,pitch=pit,sleeve={}))
    reg('back','rest',back(E,96,50,152,65)); t.rail((A(720,872)[1]+3600,3600),a0=82,a1=98); light(2.9,0,A(720,400)[1]); return E
LINES={'phone':dict(prev=(20,1366,200,15,600,CREAM,False,1)),'desk':dict(prev=(20,806,200,15,600,CREAM,False,1))}
SAY_={'prev':PREV['signals']}
FLAT=(); FIRST={}; OVER={'hand-'+n:2+i for i,n in enumerate(NAMES.values())}
