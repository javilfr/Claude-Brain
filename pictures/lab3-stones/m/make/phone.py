"""python3 phone.py [px 3] [out ../phone.png]: Apgar beach on Lake McDonald, looking north-east; LOOK may name the folder of the hands"""
from things import *
from PIL import Image
PX=int(sys.argv[1]) if len(sys.argv)>1 else 3
OUT=sys.argv[2] if len(sys.argv)>2 else HERE+'/../phone.png'
HOR=318; V=(48.5292,-113.9935,18,58)
edge=lambda x:596+13*math.sin(x/78+.6)-x*.035
back=lambda x:634-.055*x+3*math.sin(x/60); belly=lambda x:717-.035*x+4*math.sin(x/47+2)
s=Sheet(390,844,PX,3,inks=INK)
# the far
s.sky(0,HOR,'#5fb0d6','#c3e2e6',along=-14)
cloud_bank(s,[(182,247,6),(200,240,10),(222,233,14),(247,230,15),(272,236,12),(298,243,8)],254,4)
cloud_bank(s,[(322,222,8),(344,212,13),(370,205,18),(398,206,19)],232,9)
cloud_bank(s,[(6,240,7),(24,234,10),(46,235,9),(64,241,5)],247,12)
s.hills(V,0,390,HOR,1.85,sun=(238,17),snow=1800,trees=1750,meadow='#8f8a62',rock='#86a0b4',share=.34,haze=26000)
# the near shore at the left
T=[('spruce',2,0,72,'#2b5a58',1),('larch',15,1,78,'#eda932',2),('spruce',27,0,56,'#33685c',3),('spruce',35,1,66,'#29584f',4),('birch',45,1,36,'#f0bf40',5),('larch',55,0,58,'#e39c2c',6),('spruce',65,1,46,'#2f6460',7),('larch',73,0,42,'#f4bb49',8),
   ('pine',82,1,33,'#416a45',9),('spruce',90,0,30,'#33685c',10),('birch',98,1,21,'#eebb3c',11),('larch',105,0,25,'#e8a434',12),('spruce',112,1,18,'#2f6460',13),('spruce',118,1,11,'#3d6f58',14)]
T=[(k,x,HOR-.5+d,h,c,n) for k,x,d,h,c,n in T]
s.area([(-5,HOR-34),(24,HOR-26),(50,HOR-17),(84,HOR-9),(108,HOR-4),(122,HOR+1),(-5,HOR+1)],'#24474c',rough=.1)
shore_wood(s,T)
# the water
s.mirror(HOR+1,700,tint='#2f8fa3',depth=.36,still=.9)
s.area([(-5,HOR-.6),(60,HOR),(124,HOR+.6),(118,HOR+1.8),(-5,HOR+3.4)],'#d3bfa8',rough=.1)
s.line([(118,HOR+1),(250,HOR+1.3),(395,HOR+1)],.8,'#d9eef0',.8)
def ground(t):
    t.ground(box(0,430,390,420),'#7d6a66'); t.ground([(-5,430),(395,430)]+[(x,edge(x)-3) for x in range(395,-6,-20)],'#4d7478')
    bed(t,box(-8,452,406,250),(3.4,8.5),1.7,4,edge)
    bed(t,box(-8,690,406,170),(6.5,11.5),2.3,17,edge)
clear_water(s,ground,452,edge,tint='#4aa9b6')
# on it
def on_water(draw,x0,y0,w,h,foot): s.reflect(draw,x0,y0,w,h,foot,tint='#2f7f95')
for i in range(60):
    q=i/59; x=-6+124*q; y0=424-60*q; broken(s,x,y0+2,(20-11*q),3.2,'#2b4560',i)
for x,y,w,l in ((10,433,3.9,64),(65,398,3.1,48),(104,373,2.4,32)): broken(s,x,y,l,w,'#3a2f45',int(x)+3)
s.reflect(lambda t:canoe(t,45,34,74),176-45,372-34,90,40,34,.9,tint='#2f7f95')
canoe(s,176,372,74)
dock(s,(-14,398),(112,350),17,8,[(.80,1,30,2.6),(.30,1,46,3.9)])
s.line([(110,351),(120,364),(141,360)],.8,'#efe2cd',.8)
for i,(x,y,q) in enumerate(((262,481,31),(312,429,22),(343,391,15),(364,367,9.5))): skip_ring(s,x,y,q,(8,5,4,3)[i],i)
s.bird(HERE+'/goldeneye.png',322,532,84,water=True)
# who throws
P=dict(skin='#f3c9a6',clothes={'jacket':'#c8432f','jeans':'#2b4b70','beanie':'#eeb63d','boots':'#38604c'},hair='braid',hair_colour='#4a2c2a',build='woman')
FX,FY=122,603
for dx,dy,q in ((-28,-1,15),(43,1,16)): s.area(oval(FX+dx+4,FY+dy,q,3.4),'#1d2a45',over=True,rough=.06,strength=.8,soft=1)
s.person(figure('thrown',FX,FY,176,things=False,**P))
s.stone('plain',373,346,5.4,2.1,-14,3,2.2,shadow=False,colours=('#f0b09a','#d2553d','#6a2630')); s.area(oval(375,358,5,.9),'#5a2a3a',over=True,strength=.5)
# the beach
log(s,back,belly)
for k,x,y,tu,sd in (('ripple',56,662,-3,14),('vein',158,658,4,8),('cabbage',260,652,-4,5)): flat_stone(s,k,x,y,46,23,8,tu,sd)
thermos(s,346,668,104)
for i,(x,y,l,t,a) in enumerate(((22,512,13,25,1),(232,556,14,-20,1),(262,583,12,160,1),(300,606,11,40,0),(40,752,21,-28,0),(214,790,24,18,0),(318,742,19,150,0),(118,716,0,0,0))):
    if l: cotton_leaf(s,x,y,l,t,['#f1b93a','#e9a32f','#f5c95a','#d98b2e'][i%4],i,bool(a))
s.words('Stones',os.environ.get('F','Original Surfer'),92,195,122,'#1b2c49','middle'); s.words('Flick it low and flat.',('Josefin Sans',600),19,195,153,'#1b2c49','middle')
s.save(OUT)
