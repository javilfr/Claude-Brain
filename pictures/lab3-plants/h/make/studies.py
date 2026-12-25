import sys, math, numpy as np, cv2
K='WORK/wt-studio/kits/look/hands'; sys.path.insert(0,K)
from crayon import *
from people import figure, hand
INK=['#f7c93f','#d8397e','#8dd0e6','#2a5fae','#d58055','#26243f']
r=np.random.default_rng(4)
def blobs(s,shape,cols,n,z):
    p=np.float32(shape);a,b=p.min(0),p.max(0);q=r.uniform(a,b,(n,2));q=inside(q,p) if 0 else q[[cv2.pointPolygonTest(p,(float(x),float(y)),False)>0 for x,y in q]]
    s.strokes([(oval(x,y,z*r.uniform(.6,1.2),z*r.uniform(.4,.9),7,r.uniform(0,180)),None,cols[r.integers(len(cols))]) for x,y in q])
def pot(s,x,y,w,h,c='#cf6f45',soil='#4a3230'):
    s.area([(x-w/2,y-h),(x+w/2,y-h),(x+w*.36,y),(x-w*.36,y)],c); s.area(oval(x,y-h,w/2,w*.16),tone(c,.3)); s.area(oval(x,y-h,w*.42,w*.12),soil)
def fan(s,x,y,h,w,n,c,wd):
    for i,a in enumerate(np.linspace(-1,1,n)): s.line([(x,y),(x+a*w*.5,y-h*.6*(1-.3*a*a)),(x+a*w,y-h*(1-.6*a*a))],wd,tone(c,.25*math.sin(i*2.3)),.5,wd*.9)
DRY,WET='#dcc09a','#46302e'
MAG=['#c72a7a','#d8397e','#b02378','#e76ba6','#4b7d3f']
def there():
    s=Sheet(390,844,1,3,inks=INK,light=(-1,-.5)); s.sky(0,256,'#5fb6dd','#e4f0e6'); s.area(box(0,250,110,20),'#5aa0c8'); blobs(s,box(0,268,110,190),['#f6efe0','#e8d9c8','#cf7a55','#b8c7dc'],220,9)
    s.area(box(92,58,300,366),'#fbf3e2'); s.area([(92,60),(390,60),(390,200),(300,170),(250,205),(200,160),(120,190),(92,240)],'#8f2467'); blobs(s,[(88,50),(390,46),(390,215),(300,185),(250,215),(200,172),(120,200),(86,250)],MAG,900,6)
    s.area(box(288,205,96,204),'#26405a'); blobs(s,box(300,230,75,130),['#2f7d55','#4fa066','#1f5a4a'],40,14); s.line([(238,185),(250,300),(243,385)],6,'#8a6a55',9)
    s.line([(105,60),(105,400)],7,'#8fa6b5'); blobs(s,box(82,140,46,250),['#2f7a4a','#5b9a4e'],110,6)
    s.area(box(92,408,300,16),'#d98a62'); s.area(box(92,424,300,60),'#c9d2e0'); s.area(box(0,484,390,46),'#c96f4c')
    fan(s,38,480,170,46,9,'#3f7f5c',13); s.person(figure('hand_up',156,410,165,flip=True,clothes={'jumper':'#e8b23c','trousers':'#38507c'},hair='bun',build='woman'))
    s.line([(205,390),(203,300)],4,'#7a5a48'); blobs(s,oval(203,268,40,48),['#2f7a45','#4f9448','#24603f'],120,8); s.area(oval(222,292,7,8),'#f7c93f')
    pot(s,203,414,50,42,soil=DRY); pot(s,244,404,34,28,soil=DRY); pot(s,314,412,36,28,soil=DRY); fan(s,314,386,56,36,9,'#9db98a',7); pot(s,352,404,34,28,'#e6e0d2',DRY)
    s.area(box(262,386,28,28),'#9fb2bd'); s.line([(290,404),(306,380)],4,'#9fb2bd')
    s.area(box(0,530,390,320),'#fbf4e4')
    for x in range(4,390,13): s.line([(x,426),(x,528)],1.6,'#26304a')
    s.line([(0,425),(390,425)],4,'#26304a'); s.line([(0,524),(390,524)],3,'#26304a')
    for x,c in ((90,'#93a89c'),(156,'#2f7a45'),(222,None)):
        pot(s,x,494,34,32,soil=WET)
        if c: blobs(s,oval(x,444,26,22),[c,tone(c,.3)],70,4)
    blobs(s,oval(156,424,22,8),['#dd2f2c'],16,5); s.area(oval(292,512,11,8),'#30303c')
    for i in range(16): a=r.uniform(-.2,2.2); s.line([(330,548),(330-60*math.cos(a)*.6,548+60*math.sin(a)),(330-110*math.cos(a)*.6,548+120*math.sin(a)*.9)],2,'#6b5148',.6)
    s.words('Not the','Yeseva One',62,18,606,'#21509a'); s.words('Caper','Yeseva One',62,18,662,'#21509a'); s.words('Four are thirsty. Start with the aloe.',('Overlock',700),17,20,690,'#26406e')
    blobs(s,box(0,806,390,50),['#c96f4c','#b85a3e','#dd8d62'],160,14); return s
def above():
    s=Sheet(390,844,1,3,inks=INK,light=(-1,.6)); s.wall(box(0,0,390,844),'slabs','#dd9b74',34); blobs(s,box(0,0,96,844),MAG,1100,7); s.area(box(362,0,30,844),'#f6efe0')
    s.area(box(96,0,140,96),'#e8e2d4')
    def p(x,y,R,soil,col,n,l):
        s.shadow(oval(x,y,R),26,.6,toward=(30,-34)); s.area(oval(x,y,R),'#c96b45'); s.area(oval(x,y,R*.85),soil)
        for i in range(n): a=i*2.4; q=l*(.6+.4*(i%3)/2); s.line([(x,y),(x+q*.6*math.cos(a),y+q*.6*math.sin(a)),(x+q*math.cos(a),y+q*math.sin(a))],l*.17,tone(col,.3*math.sin(i)),.6,l*.2)
    p(170,60,36,DRY,'#8fae86',13,46); p(150,560,48,DRY,'#3f8a4a',12,38); p(300,700,46,WET,'#2f7a55',11,80); p(372,300,20,WET,'#9bb0a2',30,30); p(372,420,20,WET,'#2f7a45',18,28); p(290,150,30,WET,'#c96b45',0,1)
    s.area(oval(166,548,9,11),'#f7c93f'); s.area(oval(250,440,46,26),'#e8b23c'); s.area(oval(254,432,20,20),'#5a3b2e'); s.line([(285,440),(330,425)],12,'#e8b23c')
    s.words('Not the','Yeseva One',54,118,300,'#fff6e2'); s.words('Caper','Yeseva One',54,118,352,'#fff6e2'); s.words('Four are thirsty.',('Overlock',700),17,120,380,'#fff6e2'); return s
def inhand():
    s=Sheet(390,844,1,3,inks=INK,light=(-1,-.5)); s.area(box(0,0,390,560),'#f4e6cc'); blobs(s,box(230,0,170,330),MAG,500,10); s.area(box(0,540,390,304),'#cd7a53')
    s.shadow(oval(200,760,130,30),30,.5); fan(s,195,520,330,160,13,'#8fae86',34); pot(s,195,760,250,230,soil=DRY)
    s.person(hand('card',290,844,330,clothes={'jumper':'#e8b23c'}))
    s.words('Not the','Yeseva One',58,22,110,'#21509a'); s.words('Caper','Yeseva One',58,22,166,'#21509a'); s.words('Four are thirsty. Start with the aloe.',('Overlock',700),17,24,196,'#26406e'); return s
ims=[(f().pull()*255).astype(np.uint8) for f in (there,above,inhand)]
g=np.full((844,16,3),255,np.uint8); cv2.imwrite('studies.jpg',np.hstack([ims[0],g,ims[1],g,ims[2]])[...,::-1],[1,92])
# type trials
t=Sheet(800,420,1,2,inks=INK); t.area(box(0,0,800,420),'#fbf4e4')
for i,f in enumerate(['Yeseva One','Caprasimo','Oldenburg',('Overlock',900),'Kurale','Galindo','Gabriela','Chonburi','Laila','Macondo','Fondamento','Ribeye']):
    try: t.words('Not the Caper',f,44,20+(i%2)*400,56+(i//2)*66,'#21509a')
    except Exception as e: print(f,e)
t.save('work/type.png')
