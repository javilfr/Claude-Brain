import sys,json,random,math,importlib
L='TRIALS/looks/exam-35-jobs-studio-1-1798149788/user/Claude-Brain/kits/look'
sys.path[:0]=[L+'/hands']
from people import figure,hand,shadow
from world import Eye,font
import numpy as np
OUT='/tmp/nora/first/'
JOBS=json.load(open('TRIALS/looks/exam-35-jobs-studio-1-1798149788/user/jobs/data/jobs.json'))
JOBS=JOBS if isinstance(JOBS,list) else JOBS['jobs']
JOBS=sorted(JOBS,key=lambda j:j['deadline'])
OVER=('rejected','missed'); BRICK='#b4492f'; INK='#1d3550'
def box(x,y,w,h):return [(x,y),(x+w,y),(x+w,y+h),(x,y+h)]
def state(j):
    if j['state'] in OVER or j['deadline']<'2026-12-24': return 'over'
    return {'applied':'sent','interview':'talking'}.get(j['state'],'open')
def holstentor(s,x,y,k):                       # Luebeck: two round brick towers, slate cones, stepped gable between
    a=lambda p,c:s.area([(x+u*k,y-v*k) for u,v in p],c)
    a([(-14,0),(14,0),(14,40),(8,40),(8,46),(4,46),(4,52),(-4,52),(-4,46),(-8,46),(-8,40),(-14,40)],'#a8432c')
    for m in(-24,24):
        a([(m-13,0),(m+13,0),(m+13,40),(m-13,40)],BRICK); a([(m+4,0),(m+13,0),(m+13,40),(m+4,40)],'#82341f' if m>0 else '#96402a')
        a([(m-15,40),(m+15,40),(m+1,78),(m-1,78)],'#47566b'); a([(m+3,40),(m+15,40),(m+1,78)],'#323f55')
        for r in(12,24,33):
            for u in(-8,-2,4): a([(m+u,r),(m+u+3,r),(m+u+3,r+6),(m+u,r+6)],'#4a2a2c')
        a([(m-13,18),(m+13,18),(m+13,20),(m-13,20)],'#e2c7a0')
    a([(-6,0),(6,0),(6,11),(0,17),(-6,11)],'#3a2630')
def bryggen(s,x,y,k):                          # Bergen: wooden gables at the quay
    for i,c in enumerate(('#b8402c','#e6b04a','#efe4cf','#a23428','#cf7a35')):
        u=x+(i-2.5)*17*k; h=(34,31,36,33,30)[i]*k
        s.area([(u,y),(u+16*k,y),(u+16*k,y-h),(u+8*k,y-h-15*k),(u,y-h)],c)
        s.area([(u-k,y-h),(u+8*k,y-h-17*k),(u+17*k,y-h),(u+15*k,y-h),(u+8*k,y-h-13*k),(u+k,y-h)],'#59402f')
        for r in(8,20):
            for q in(3,9.5): s.area(box(u+q*k,y-(r+6)*k,3.6*k,6*k),'#33435a')
def schoolyard(s,q):                           # Hamburg: her sketch, half of it still paper; q maps 0..1 to the sheet
    c=lambda x,y,r,n=20,e=1:[q(x+r*math.cos(t),y+r*e*math.sin(t)) for t in np.linspace(0,2*math.pi,n)]
    s.area([q(.08,.1),q(.92,.1),q(.92,.24),q(.08,.24)],'#c98a6c')
    for x,y,r in((.2,.42,.1),(.36,.36,.07),(.2,.68,.08)): s.area(c(x,y,r),'#7d9a58'); s.line(c(x,y,r),1,'#33563c')
    s.area([q(.46,.42),q(.62,.36),q(.66,.6),q(.5,.66)],'#d9b566')
    s.line([q(.7,.42),q(.9,.42),q(.9,.7),q(.7,.7)],.9,'#8a93a0'); s.line(c(.6,.8,.09),.9,'#8a93a0'); s.line([q(.1,.86),q(.4,.8)],.9,'#8a93a0')
def letter(s,o,back='#f7efdc',**k):                # an envelope on its four corners
    s.area(o,back,**k); m=[(o[0][0]*.5+o[1][0]*.5),(o[0][1]*.45+o[2][1]*.55)]
    s.line([o[0],m,o[1]],1.4,'#a89478',smooth=False)

def there(path):
    import paint; from paint import Sheet
    paper=lambda s,o,c:s.area(o,c,size=7,gaps=0,wander=0,jit=.01,edge=.1)
    s=Sheet(390,844,px=1,seed=4,ground='#d8a56b',light=(.8,-.5))
    e=Eye(at=(0,0,2.5),look=(0,100,2.5),wide=40,mid=(195,300),sun=(75,14))
    F=font('Young Serif')
    s.sky(0,302,('#3a86c4','#79b7dc','#f3dcae'))
    s.cloud(300,215,150,'veil')
    # Ribe over the marsh: roofs, the one square tower
    s.area([(0,303),(0,295),(120,291),(250,292),(390,296),(390,303)],'#5f7a78')
    for i in range(24):
        x=88+i*6.6; h=4+(i*7%5); s.area([(x,300),(x,300-h),(x+4,296-h-2),(x+8,300-h),(x+8,300)],('#c4532f','#a8402a','#e8d9bf','#d67440')[i%4])
    s.area(box(150,272,42,17),'#5f9c86'); s.area([(146,276),(152,256),(158,276)],'#3f7466'); s.area(box(176,238,19,54),BRICK); s.area(box(188,238,7,54),'#d9764c'); s.area(box(175,235,21,4),'#7e3324')
    s.ground([(0,300),(390,300),(390,520),(0,520)],'#97a044')
    for y,c in((306,'#b7a24a'),(322,'#7f9440'),(346,'#a9763a'),(380,'#8d9a42')): s.area([(0,y),(130,y-3),(390,y+2),(390,y+13),(210,y+9),(0,y+15)],c,gaps=.3)
    W=[(390,384),(290,392),(330,352),(262,338),(300,322),(240,312),(228,312),(270,323),(215,340),(262,364),(180,398),(60,424),(0,430),(0,844),(390,844)]
    s.water(W,('#8fc4dc','#3f8fbd','#1f5f90'))
    s.mirror(420,640,shape=[(0,430),(60,424),(180,398),(390,384),(390,660),(0,660)],calm=.7)
    s.ground([(262,470),(300,440),(400,425),(400,512),(330,506)],'#7f8f3c')
    # 34 posts, the sooner a job closes, the deeper in the water it stands
    P=[(-1.25,4.6),(.05,5.6),(1.2,6.9)]; 
    for i in range(31): t=i/30; P.append((-2.6+5.4*t+2.2*math.sin(t*7)*(1+t*2), 8.2+44*t**1.5))
    first=['Lübeck','Hamburg','Bergen']; pick=lambda c:next(j for j in JOBS if j['city']==c and state(j)!='sent'); rest=sorted([j for j in JOBS if not any(j is pick(c) for c in first)],key=lambda j:state(j)=='over')
    who=[next(j for j in JOBS if j['city']==c and state(j)!='sent') for c in first]+rest
    for i in reversed(range(34)):
        (x,d),j=P[i],who[i]; st=state(j); u,v=e.p([(x,d)])[0]; k=e.size((x,d,0)); h=1.45*k; w=max(1.6,.15*k)
        if i>2: s.area([(u,v),(u-w*3.4-h*.9,v+w*.5),(u-h*.9,v+w)],'#41683f' if d>9 else '#1c4f78',under=False,op=.55)
        if st=='over': s.area(box(u-w/2,v-h*.25,w,h*.25),'#8a7a66'); continue
        s.area([(u-w/2,v),(u-w*.45,v-h),(u+w*.4,v-h-w*.2),(u+w/2,v)],'#6d4a35'); s.area([(u+w*.1,v),(u+w*.1,v-h),(u+w*.4,v-h),(u+w/2,v)],'#c98d57')
        s.area(box(u-w*.55,v-h*.95,w*1.1,h*.16),{'open':'#e0452b','sent':'#fbf3e0','talking':'#f3b52f'}[st])
        if i<3: s.area([(u-w*.45,v),(u+w*.45,v),(u+w*.25,v+h*.5),(u-w*.5,v+h*.5)],'#244f70',op=.8); s.line([(u-w*1.4,v+2),(u+w*1.5,v+2)],2,'#dcecec')
    s.person(figure('walk_away',x=344,y=492,h=196,clothes={'coat':'#d99a21','trousers':'#2f4667','boots':'#2f5a46','beanie':'#b8412c','rucksack':'#4b3b4f'},hair='braid',build='woman',light=(1,-.3)))
    # today: a letter, a sketch, a talk, each on the post the water has reached
    a=e.p([(-1.25,4.6)])[0]; b=e.p([(.05,5.6)])[0]; c=e.p([(1.2,6.9)])[0]
    O=[(a[0]-30,a[1]-150),(a[0]+92,a[1]-158),(a[0]+96,a[1]-80),(a[0]-26,a[1]-70)]; letter(s,O,size=7,gaps=0,wander=0,edge=.1); s.words('Lübeck',F,18,O[3][0]+12,O[3][1]-10,INK)
    q=lambda x,y:(b[0]-24+86*x+4*y,b[1]-116+92*y); paper(s,[q(0,0),q(1,0),q(1,1),q(0,1)],'#fbf4e2'); schoolyard(s,q)
    s.area(box(c[0]-14,c[1]-98,30,54),'#22303f'); s.area(box(c[0]-11,c[1]-93,24,43),'#f0b850'); bryggen(s,c[0]+1,c[1]-55,.27)
    s.reeds(-10,120,850,150,n=34); s.reeds(300,400,860,190,n=30)
    s.words("Nora’s",F,58,22,104,'#fff6e2'); s.words('Next Job',F,58,22,158,'#fff6e2'); s.words('Lübeck closes on Sunday. That one first.',F,16,24,188,'#17365a')
    s.save(path)

LL={'Aarhus':(56.16,10.2),'Oslo':(59.91,10.75),'Hamburg':(53.55,10.0),'Rotterdam':(51.92,4.48),'Lübeck':(53.87,10.69),'Copenhagen':(55.68,12.57),'Malmö':(55.6,13.0),'Berlin':(52.52,13.4),'Utrecht':(52.09,5.12),'Esbjerg':(55.47,8.45),'Bremen':(53.08,8.8),'Ghent':(51.05,3.72),'Hannover':(52.37,9.73),'Odense':(55.4,10.39),'Edinburgh':(55.95,-3.19),'Gothenburg':(57.71,11.97),'Leipzig':(51.34,12.37),'Nijmegen':(51.84,5.86),'Aalborg':(57.05,9.92),'Potsdam':(52.4,13.06),'Kiel':(54.32,10.13),'Ribe':(55.33,8.77),'Eindhoven':(51.44,5.48),'Trondheim':(63.43,10.39),'Antwerp':(51.22,4.4),'Bergen':(60.39,5.32),'Apeldoorn':(52.21,5.97),'Vejle':(55.71,9.54),'Rostock':(54.09,12.13),'Amsterdam':(52.37,4.9)}
def coast(path):
    from card import Sheet; from shapely.geometry import shape,box as B
    def pr(lon,lat):                            # from high over the Weser hills, looking north
        x=(lon-8.8)*111.3*math.cos(math.radians(lat))+130; d=1130+(lat-51)*111.2; return 195+500*x/d,-100+791000/d
    s=Sheet(390,844,px=1,seed=5,ground='#2f86ad',light=(-.8,.35))
    s.area([(0,175),(390,175),(390,844),(0,844)],lambda x,y:'#2f86ad',up=0) if 0 else None
    for y,c in((250,'#5fa9c0'),(330,'#3f94b6')): s.area([(0,150),(390,150),(390,y),(260,y+12),(120,y-6),(0,y+9)],c,up=0)
    for f in json.load(open(OUT+'ref/land.json'))['features']:
        g=shape(f['geometry']).buffer(0).intersection(B(-12,48.5,30,67))
        for p in (getattr(g,'geoms',None) or [g]):
            if p.is_empty or p.geom_type!='Polygon' or p.area<.02: continue
            p=p.segmentize(.3); o=[pr(*q[:2]) for q in p.exterior.coords]; o=[(min(460,max(-70,x)),min(900,y)) for x,y in o]
            s.area([(x,y+3) for x,y in o],'#e9d3a0',up=1); s.area(o,'#8ba14c',up=2)
    s.area([(-9,-9),(399,-9),(399,186),(195,176),(-9,186)],'#bfe0e6',up=0); s.area([(-9,-9),(399,-9),(399,120),(-9,150)],'#8fc8dc',up=0)
    s.line([pr(8.8,53.08),pr(8.5,53.3),pr(8.55,53.6)],3,'#3f94b6',up=0); s.line([pr(12,52),pr(11,53),pr(10,53.55),pr(9,53.85)],3.4,'#3f94b6',up=0)
    seen={}
    for j in sorted(JOBS,key=lambda j:-LL[j['city']][0]):    # a pollard willow for each: rust twigs worth it, a stump when over
        la,lo=LL[j['city']]; n=seen[j['city']]=seen.get(j['city'],-1)+1; x,y=pr(lo,la); x+=n*9; k=.55+(y-200)/420; st=state(j)
        if j['city']=='Edinburgh': x=9
        s.line([(x,y),(x,y-(5 if st=='over' else 11)*k)],4.2*k,'#5a4136',up=1.2)
        if st!='over':
            for a in range(-70,71,20): t=math.radians(a); s.line([(x,y-10*k),(x+17*k*math.sin(t),y-10*k-17*k*math.cos(t))],1.5,{'open':'#d2551f','sent':'#fbf3e0','talking':'#ffc83a'}[st],up=.6)
    holstentor(s,334,474,1.15); bryggen(s,136,262,.95); s.area(box(180,226,34,46),'#22303f',up=2.5); s.area(box(183,230,28,38),'#f0b850',up=.3); [s.area([(u+5*math.cos(t),v+6*math.sin(t)) for t in np.linspace(0,6.2,14)],c,up=.5) for u,v,c in((190,242,'#7a3d2a'),(204,242,'#2f4667'),(197,258,'#4b3b4f'))]
    q=lambda x,y:(196+70*x-14*y,408+58*y); 
    s.area([q(0,0),q(1,0),q(1,1),q(0,1)],'#fbf4e2',up=2.5); schoolyard(s,q); letter(s,[(300,478),(372,470),(377,512),(305,521)])
    s.area([(-9,690),(90,668),(230,662),(399,640),(399,860),(-9,860)],'#5f7f35',up=5); s.area([(-9,770),(150,735),(399,722),(399,860),(-9,860)],'#76953d',up=1)
    s.person(figure('sit_look',x=262,y=800,h=330,clothes={'coat':'#d99a21','trousers':'#2f4667','boots':'#2f5a46','beanie':'#b8412c','scarf':'#2f6f86'},hair='braid',build='woman',light=(-1,-.2)))
    s.area([(18,742),(170,722),(192,800),(34,828)],'#fbf4e2',up=3)
    for x,y,r in((60,765,13),(88,788,9),(118,752,16),(146,780,11)): s.area([(x+r*math.cos(t),y+r*.7*math.sin(t)) for t in np.linspace(0,6.2,18)],'#8fae6a',up=.5)
    s.words("Nora’s Next Job",('Zilla Slab',700),46,20,100,'#17365a'); s.words('Lübeck closes on Sunday. That one first.','Inter',15,22,128,'#17365a')
    s.save(path)

def held(path):
    import paint; from paint import Sheet
    paper=lambda s,o,c:s.area(o,c,size=7,gaps=0,wander=0,jit=.01,edge=.1)
    s=Sheet(390,844,px=1,seed=8,ground='#c98a55',light=(-.8,-.5)); F=font('Young Serif'); H=font('Caveat',600)
    s.sky(0,250,('#2f7dbd','#6cb0d9','#f1d9a6')); s.area(box(0,246,390,90),'#8d9a42'); s.area([(0,262),(390,254),(390,270),(0,282)],'#4f9cc4'); s.area([(0,300),(390,280),(390,340),(0,340)],'#b87a38')
    for i in range(15): x=20+i*26; s.area([(x,292+i%3*7),(x+6,287+i%3*7),(x+13,292+i%3*7),(x+6,296+i%3*7)],'#4a4038')
    s.area(box(0,326,390,20),'#dfe3dc'); s.area(box(0,340,390,504),'#2b5d74'); s.area([(0,346),(390,346),(390,560),(0,580)],'#c7a173'); s.area([(0,346),(230,346),(60,574),(0,578)],'#e4c48f')
    s.area(box(372,0,18,340),'#dfe3dc')
    # knees, then the folding book: every fold a week, first what closes first
    s.area([(30,860),(60,600),(180,590),(200,860)],'#3f5f8c',size=14,gaps=0); s.area([(200,860),(215,590),(340,600),(370,860)],'#365280',size=14,gaps=0)
    A=[((92,366),(300,356),(318,492),(78,500)),((78,500),(318,492),(302,612),(94,618)),((94,618),(302,612),(322,742),(72,748)),((72,748),(322,742),(312,790),(84,796))]
    for i in range(34):                          # 34 paper tabs at its edge, one for each job, by what became of it
        j=JOBS[i]; y=366+i*12.4; xx=300+16*abs(math.sin((y-356)/128*1.57)); s.area(box(xx,y,14 if state(j)!='over' else 5,9),{'open':'#e0452b','sent':'#f6e9cf','talking':'#f3b52f','over':'#7d8a94'}[state(j)])
    for o,c in zip(A,('#fbf4e2','#e9dcc0','#fbf4e2','#dccdae')): paper(s,o,c)
    s.area([(110,470),(290,464),(293,482),(108,488)],'#4f9cc4'); holstentor(s,206,470,1.12)
    schoolyard(s,lambda x,y:(98+130*x,508+100*y)); bryggen(s,196,728,1.35); s.area([(92,728),(306,724),(309,740),(88,745)],'#3f8fbd')
    for w,n,x,y in(('Lübeck','Sunday',104,390),('Hamburg','Monday',240,540),('Bergen','Tuesday, 10:00',104,640)): s.words(w,F,15,x if w!='Hamburg' else 238,y,INK); s.words(n,H,16,x if w!='Hamburg' else 238,y+16,'#9c3b22')
    s.person([q for q in hand('card',x=62,y=866,h=250,clothes={'jumper':'#d99a21'},light=(-1,-.4)) if not getattr(q,'thing',False)])
    s.area([(352,470),(358,466),(300,560),(294,563),(295,556)],'#e0a02a'); s.area([(300,560),(294,563),(295,556)],'#2b2b33')
    s.area([(16,392),(52,392),(50,470),(18,470)],'#2f6f86'); s.area(box(14,378,40,16),'#d8dcd8')
    s.words("Nora’s",F,58,22,104,'#fff6e2'); s.words('Next Job',F,58,22,158,'#fff6e2'); s.words('Lübeck closes on Sunday. That one first.',F,16,24,188,'#17365a')
    s.save(path)
T={'1':there,'2':coast,'3':held}
import subprocess
if len(sys.argv)>1: T[sys.argv[1]](OUT+'s%s.png'%sys.argv[1])
else:
    for p in [subprocess.Popen([sys.executable,__file__,k]) for k in T]: p.wait()
    from PIL import Image
    im=Image.new('RGB',(1230,844),'white')
    for i in range(3):
        try: im.paste(Image.open(OUT+'s%d.png'%(i+1)).convert('RGB').resize((390,844)),(i*420,0))
        except Exception as x: print(x)
    im.save(OUT+'studies.jpg',quality=93)
