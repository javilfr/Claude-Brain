"""The other places, and the table of all 34: who draws it, where the light comes from, what lies underfoot."""
from things import *
import places as A
from places import P,LN,ripples,ranges,flat_trees,limb,sheep,boat,goose,pollard,sail,within,snowed
_heaven=A.heaven
def heaven(s,v,hz,top,mid,low,hot,at_,clouds,seed=1,reach=1.):
    if not s.night: return _heaven(s,v,hz,top,mid,low,hot,at_,clouds,seed,reach)
    r=random.Random(seed); s.area(box(0,0,v.w,hz+3),lambda x,y:mix(mix('#0c1c44','#1f4680',np.clip(y/hz,0,1)),mix('#1f4680','#c98a70',.55),np.clip((y/hz-.8)*4,0,1)*.6),along=-9,mark=1.5,length=34,rough=.05,glow=True)
    for i in range(int(v.w*hz/1500)): x,y=r.uniform(0,v.w),hz*.86*r.random(); s.area(oval(x,y,.45+.9*r.random()**4),'#fff3cf',glow=True) if not(y>v(62,50) and y<v(262,210) and x<v(350,700)) else None
    for i in range(v(3,6)): streak(s,r.uniform(0,v.w),hz*r.uniform(.6,.9),r.uniform(150,280),5,'#2b5088',seed*70+i,.5)
def stand(s,v,j,dry=False): v.dry=dry; hush(s,v,HUSH.get(j['id'],'#143a70'))
HUSH={'terra-nord':'#1b5288','skov-studio':'#2f4f2c','parkwerk':'#3d5230','haus-der-gaerten':'#5c4436','hav-hede':'#7a4a34','tuin-tijd':'#7a4e36','atelier-loop':'#4a4866','polder-office':'#4a4862','stadtgruen-kiel':'#17447e'}
A.heaven=heaven; A.stand=stand
def cloudset(k): return {'dawn':('#f0693f','#f58a52','#fbb24a','#e7b49a'),'day':('#fff0d6','#f7e0c0','#ffffff'),'eve':('#f08a6a','#f9b27a','#c98aa0','#ffd9a0'),'rose':('#e98aa0','#f7b49a','#a886b8','#ffd0a8')}[k]
def day(s,v,hz,k,at_,seed): 
    c={'dawn':('#1f4f8e','#5fa6cc','#f9d48a','#f57a35'),'day':('#1d5798','#6ab0d8','#f3e2b4','#ffc27a'),'eve':('#17386f','#3f79b4','#f6c49a','#ff8f5a'),'rose':('#1c3f80','#5a86c0','#f0b8b0','#ff9a6a'),'cold':('#1c5a9c','#64b0d8','#e6efe0','#ffe0a0')}[k]
    heaven(s,v,hz,*c,at_,cloudset({'cold':'day'}.get(k,k)),seed)
def sun_(s,x,y,r=13): s.area(oval(x,y,r),'#fff0a0',soft=2)
def sea(s,v,y0,y1,far,mid,near,seed=3,gx=None,n=.9):
    s.area(box(-5,y0-1,v.w+10,y1-y0+3),lambda x,y:mix(mix(far,mid,np.clip((y-y0)/((y1-y0)*.35),0,1)),near,np.clip((y-y0-(y1-y0)*.35)/((y1-y0)*.55),0,1)),along=0,length=30,rough=.04); ripples(s,v,y0+4,y1,('#d6ebf0','#8fcbe0','#2a5f96','#17457c'),seed,n)
    if gx is not None:
        r=random.Random(8); s.strokes([([(q-w,y),(q+w,y+.5)],1.5,'#fff3c0',.4) for y in np.linspace(y0+2,y1-40,60) for w in(3+(y-y0)*.05,) for q in(gx+r.gauss(0,3+(y-y0)*.17),)])
def windows(s,x,y,w,h,nx,ny,seed=1,c='#3a4a6a',share=.25,ww=.55,hh=.55):
    r=random.Random(seed); a,b=w/nx,h/ny
    for i in range(nx):
        for k in range(ny): s.area(box(x+a*(i+(1-ww)/2),y+b*(k+(1-hh)/2),a*ww,b*hh),'#ffd061' if r.random()<(share if not s.night else .5) else c)
def block(s,x,y,w,h,c,nx=4,ny=3,seed=1,roof=None,side=.0,share=.2):
    s.area(box(x,y-h,w,h),c,along=88,edge=.5)
    if roof: s.area([(x-1,y-h),(x+w*.12,y-h-w*.3),(x+w*.88,y-h-w*.3),(x+w+1,y-h)],roof,edge=.4)
    windows(s,x+w*.05,y-h*.96,w*.9,h*.9,nx,ny,seed,share=share)
def walker(s,v,x,y,h,pose_='walk',c='#c9382a',flip=False): s.area([(x-3,y),(x+3,y+1),(x-v.sun*h*.9,y+h*.16),(x-v.sun*h*.95,y+h*.12)],SH,strength=.45,over=True); s.person(figure(pose_,x=x,y=y,h=h,flip=flip,clothes={'coat':c,'trousers':'#2c3a58','beanie':'#f0e2c4'},things=False,light=(v.sun,-.3)))
def bare(s,v,L): [s.tree('bare',x,y,h) for x,y,h in L]
def grass_(s,v,pts,cols,h=16,seed=2): fringe(s,pts,h,cols,seed,6)
def poly2(s,pts,c,**k): s.area(pts,c,**k)
def gulls(s,v,L): [ (s.line([(x-w,y-w*.4),(x-w*.35,y-w*.55),(x,y)],1.5,'#fdf6ea',end=.6),s.line([(x,y),(x+w*.4,y-w*.5),(x+w,y-w*.25)],1.5,'#fdf6ea',end=.6)) for x,y,w in L]
# ------------------------------------------------------------ grounds of town
def slabs(s,v,y0,cols,seed=1,sw=96,sh=46,joint='#6a6a80'):
    r=random.Random(seed); s.area(box(-5,y0-1,v.w+10,v.h-y0+9),joint); y=y0; i=0
    while y<v.h+4:
        k=float(depth(v,y,y0))*.7+.3; h=sh*k; x=-r.uniform(0,sw)
        while x<v.w+5:
            w=sw*k*r.uniform(.8,1.25); c=r.choice(cols); s.area(box(x+1,y+1,w-2,h-2),c,along=r.choice((0,8,-6)),length=22,rough=.08); s.line([(x+2,y+1.6),(x+w-3,y+1.6)],1.1,tone(c,.4))
            for q in range(3): u,z=r.uniform(x+4,x+w-4),r.uniform(y+4,y+h-4); s.area(oval(u,z,r.uniform(.6,1.6)),tone(c,-.25))
            if r.random()<.16: a,b=r.uniform(x+6,x+w*.6),y+h*.5; s.area(oval(a,b,w*.18,h*.2),FROST,rough=.5,soft=2,strength=.6)
            x+=w
        y+=h; i+=1
def setts(s,v,y0,cols,seed=1,a=21,joint='#4a4458'):
    r=random.Random(seed); s.area(box(-5,y0-1,v.w+10,v.h-y0+9),joint); y=y0; i=0
    while y<v.h+4:
        k=float(depth(v,y,y0))*.65+.35; h=a*.78*k; x=-r.uniform(0,a)
        while x<v.w+5: w=a*k*r.uniform(.8,1.35); c=r.choice(cols); o=h*.22; s.area([(x+o,y+1),(x+w-o,y+1),(x+w-1,y+h*.5),(x+w-o,y+h-1),(x+o,y+h-1),(x+1,y+h*.5)],c); s.line([(x+o,y+h*.26),(x+w-o,y+h*.24)],h*.12,tone(c,.4),end=.4); x+=w
        y+=h
    for i in range(int(v.w*(v.h-y0)/16000)): x,y=r.uniform(0,v.w),r.uniform(y0,v.h); s.line(curve([(x-20,y),(x,y+r.uniform(-3,3)),(x+r.uniform(10,40),y)],4),2.2,r.choice((FROST,'#6f8a4a')),end=.3)
def tar(s,v,y0,seed=1):
    r=random.Random(seed); s.area(box(-5,y0,v.w+10,v.h-y0+9),lambda x,y:mix('#7a7690','#5f5f80',.5+.5*np.sin(x/90+y/60)),along=0,length=24)
    for i in range(int(v.w*(v.h-y0)/90)): x,y=r.uniform(0,v.w),r.uniform(y0,v.h); s.area(oval(x,y,r.uniform(.5,1.3)),r.choice(('#a8a4b4','#4a4a6a','#c0b4b0')))
    a=v.w*.5; s.area([(a-v(26,60),y0),(a+v(26,60),y0),(a+v(64,120),y0+v(200,200)),(a+v(64,120),v.h+5),(a-v(64,120),v.h+5),(a-v(64,120),y0+v(200,200))],'#ece6da',rough=.35,strength=.9)
    for i in range(int(v.w/70)): p=[(r.uniform(-10,v.w),r.uniform(y0,v.h))]; [p.append((p[-1][0]+r.uniform(-26,40),p[-1][1]+r.uniform(8,34))) for _ in range(6)]; s.line(p,1.2,'#33304f',smooth=False); [s.line([q,(q[0]+r.uniform(-5,5),q[1]-r.uniform(5,11))],1.1,r.choice(('#c9b25a','#8fa04a')),end=.3) for q in p]
def shingle(s,v,y0,ed,base='#b0987f',seed=3,snow=.5):
    s.area([(x,y0+ed(x)) for x in np.linspace(-5,v.w+5,50)]+[(v.w+5,v.h+5),(-5,v.h+5)],base,along=4,length=20); r=random.Random(seed); S_=sorted((y0+4+(v.h-y0)*r.random(),r.uniform(-5,v.w+5)) for i in range(int(v.w*(v.h-y0)/v(330,430))))
    for y,x in S_:
        if y<y0+ed(x)+3: continue
        q=float(depth(v,y,y0)); a=r.choice((4,5,6,7,9,11,16))*q+1; b=a*r.uniform(.5,.75); s.area([(x+a*math.cos(t)*(1+.14*math.sin(3*t+x)),y+b*math.sin(t)*(1+.12*math.cos(2*t+y))) for t in np.linspace(0,6.1,11)],r.choice(('#8f8f9c','#b89a84','#7f8aa0','#d0b494','#6f6470','#c5a89a')),along=r.uniform(-30,30),edge=.6 if a>4 else 0); s.line([(x-a*.6,y-b*.45),(x,y-b*.78),(x+a*.55,y-b*.5)],a*.16+.3,'#fbe6c0',end=.3)
def rock(s,v,y0,ed,seed=3):
    """bare granite, rubbed smooth by ice: broad humps, cracks, yellow and grey lichen"""
    r=random.Random(seed); s.area([(x,y0+ed(x)) for x in np.linspace(-5,v.w+5,50)]+[(v.w+5,v.h+5),(-5,v.h+5)],lambda x,y:mix('#d9a08a','#a87a80',np.clip(.5+.5*np.sin(y/90+np.sin(x/110)*1.6+x/200),0,1)),along=12,length=30,mark=1.5)
    for i in range(int(v.w*(v.h-y0)/14000)): x,y=r.uniform(-20,v.w),r.uniform(y0+20,v.h); p=[(x,y)]; [p.append((p[-1][0]+r.uniform(20,60),p[-1][1]+r.uniform(-14,22))) for _ in range(5)]; s.line(p,r.uniform(1,2.4),'#5a4458',end=.3); s.line([(a,b+2.4) for a,b in p],1,'#f6d0b4',end=.3)
    for i in range(int(v.w*(v.h-y0)/3400)): x,y=r.uniform(0,v.w),r.uniform(y0+10,v.h); w=r.uniform(3,15); s.area(oval(x,y,w,w*.7),r.choice(('#e9b23a','#b9c0b0','#8a8f9a','#e3d9c0')),rough=.7,strength=.75)
# ------------------------------------------------------------ the places
def oslo(s,v,j):
    hz=v(424,336); Y=v(468,372); day(s,v,hz,'cold',v((60,410),(300,320)),61); s.area([(-5,hz+4)]+[(x,hz-v(10,12)-v(26,34)*math.exp(-((x-v(330,1250))/v(110,300))**2)-3*math.sin(x/23)) for x in np.linspace(-5,v.w+5,60)]+[(v.w+5,hz+4)],'#4f6a86',along=70); s.area(box(-5,hz,v.w+10,Y-hz),'#7a8aa0'); flat_trees(s,v(250,1000),v.w+5,hz+6,v(9,12),4,'#5a5a78',7)
    k=v(.98,1.9); X=v(186,880); m=lambda a,b:(X+a*k,Y-b*k); f=lambda L,c,**q:s.area([m(*p) for p in L],c,**q)
    f([(-10,30),(-10,84),(52,84),(52,30)],'#dfe8ec',edge=.6); f([(-10,84),(52,84),(52,78),(-10,78)],'#ffffff')                                                    # the tower behind
    f([(-190,0),(-190,6),(-120,44),(-118,60),(20,40),(120,18),(210,3),(210,0)],'#f7f6f0',edge=.6); f([(-116,44),(-116,58),(6,38),(6,14),(-40,18)],'#33507a'); [LN(s,[(-112+i*11,56-i*1.75),(-112+i*11,42-i*2.6)],X,Y,k,1,'#a9c9dc') for i in range(11)]
    f([(4,14),(-2,70),(84,76),(98,16)],'#8fc0d8',edge=.8); [LN(s,[(6+i*13,14),(1+i*13,70+i*.9)],X,Y,k,.9,'#fdfaf0') for i in range(8)]; [LN(s,[(4-b*.1,b),(95-b*.16,b+2)],X,Y,k,.7,'#fdfaf0') for b in(30,46,60)]; f([(10,16),(6,40),(60,42),(66,16)],'#ffe08a',strength=.5)
    f([(-118,60),(-120,64),(24,46),(130,22),(212,5),(212,2),(120,17),(20,40)],'#ffffff',edge=.4); f([(-190,0),(-60,12),(60,10),(212,0)],'#e4e6ea',along=2); [LN(s,[(-180+i*30,3),(-150+i*30,10)],X,Y,k,.6,'#a9b4c4') for i in range(12)]
    [walker(s,v,*m(a,b),v(9,15),q,c) for a,b,q,c in((-88,14,'walk','#c9382a'),(-30,10,'stand','#e6a83a'),(140,8,'walk_away','#23568f'),(150,8,'walk','#2f7a5a'))]
    s.mirror(Y+1,v.g+20,tint='#5fa6cc',still=.8); s.area(box(-5,Y+v(40,26),v.w+10,v.g-Y),'#1f4f86',soft=14,strength=.75,over=True); ripples(s,v,Y+6,v.g,('#dff0f4','#6fb0d0','#24507f'),4,.6); r=random.Random(2)
    for i in range(v(12,34)): x,y=r.uniform(v(150,300),v.w),r.uniform(Y+14,v.g-10); w=r.uniform(8,26)*(y-Y+20)/80; s.area(curve([(x-w,y),(x-w*.2,y-w*.2),(x+w,y-w*.06),(x+w*.5,y+w*.18),(x-w,y)],4),'#eef5f6',edge=.4)
    stand(s,v,j); slabs(s,v,v.g,('#f0ede6','#e3e2e2','#f7f3ea','#d9dbe0','#ece4da'),4,150,74,'#8f98ac')
def michel(s,x,y,k):
    P(s,[(-9,0),(-9,60),(9,60),(9,0)],x,y,k,'#a5503c'); P(s,[(-11,60),(-11,64),(11,64),(11,60)],x,y,k,'#5fa08a'); P(s,[(-8,64),(-8,80),(8,80),(8,64)],x,y,k,'#8a4a3c'); P(s,[(-10,80),(-6,94),(6,94),(10,80)],x,y,k,'#4f9a86'); P(s,[(-4,94),(-4,102),(0,122),(4,102),(4,94)],x,y,k,'#4f9a86'); s.area(oval(x,y-72*k,4*k),'#fdf6e0',edge=.5)
def rigging(s,x,y,k):
    s.area([(x-90*k,y-10*k),(x-80*k,y),(x+70*k,y),(x+104*k,y-17*k)],'#2f6a4c',edge=.6); s.area(box(x-86*k,y-4*k,160*k,4*k),'#a8402f'); s.line([(x-90*k,y-11*k),(x+104*k,y-17*k)],1.4*k+.4,'#fdf6e8')
    for a,h in((-54,118),(0,132),(50,112)):
        s.line([(x+a*k,y-12*k),(x+a*k,y-h*k)],2*k+.5,'#c98a4a'); [s.line([(x+(a-w)*k,y-h*q*k),(x+(a+w)*k,y-h*q*k)],1.2*k+.3,'#7a5040') for q,w in((.4,26),(.56,22),(.72,17),(.86,11))]; [s.line([(x+a*k,y-h*.94*k),(x+(a+d)*k,y-12*k)],.5,'#4a4a60') for d in(-26,-14,14,26)]
    s.line([(x+100*k,y-17*k),(x+142*k,y-34*k)],1.6,'#c98a4a'); s.line([(x+140*k,y-33*k),(x+50*k,y-108*k)],.5,'#4a4a60')
def hamburg(s,v,j,b=False):
    hz=v(384,322); gx=v(330,1240) if not b else v(60,300); day(s,v,hz,'rose' if not b else 'eve',(gx,hz-14),71+b); r=random.Random(4+b)
    if not b:
        flat_trees(s,-5,v.w+5,hz+4,v(16,22),4,'#4f5a64',v(12,16))
        x=v(150,520)
        while x<v.w+10: w=r.uniform(16,30)*v(1,1.6); h=r.uniform(22,56)*v(1,1.25); block(s,x,hz+8,w,h,r.choice(('#e9c79e','#b5533a','#8a4a4a','#d9a880','#c9b8a8')),3,5,int(x),r.choice((None,'#7a4a48','#5a5068'))); x+=w+r.uniform(0,5)
        michel(s,*v((262,hz+4,.86),(900,hz+4,1.05))); sea(s,v,hz+7,v.g+10,'#f0b0a0','#5a8ab8','#1f4a80',5)
        rigging(s,*v((76,hz+40,.98),(250,hz+48,1.15)))
        s.area([(v(90,420),v.g+20),(v(168,560),hz+30),(v(250,760),hz+14),(v.w+5,hz+10),(v.w+5,v.g+20)],'#cfc4c0',along=0)          # the promenade: steps in a sweep down to the river
        for i in range(12): t=i/11; q=curve([(v(100,440)+t*v(70,180),v.g+16),(v(176,580)+t*v(64,190),hz+92-t*v(26,20)),(v(262,800)+t*v(50,160),hz+36-t*6),(v.w+5,hz+22+t*4)],10); s.line(q,1.0+2.4*(1-t),('#8f7f8c','#f6efe6')[i%2])
        s.area(curve([(v(196,700),v.g+20),(v(270,860),hz+70),(v(330,1100),hz+42),(v.w+5,hz+40)],8).tolist()+[(v.w+5,v.g+20)] if hasattr(curve([(0,0),(1,1),(2,2)],3),'tolist') else [],'#6f6478',along=0); s.line([(v(300,1080),hz+80),(v(314,1104),hz-54)],3.4,'#5a4a5a'); s.area(oval(v(314,1104),hz-56,3.4),'#ffe08a')
        [walker(s,v,x,y,h,q,c) for x,y,h,q,c in v(((236,hz+96,30,'sit_look','#23568f'),(300,hz+104,38,'walk','#c9382a'),(356,hz+66,26,'walk_away','#e6a83a')),((760,hz+66,34,'walk','#23568f'),(980,hz+92,46,'walk','#c9382a'),(1200,hz+70,38,'walk_away','#e6a83a'),(1330,hz+100,50,'walk','#2f7a5a')))]
    else:
        x=-5
        while x<v.w: w=r.uniform(20,44); h=r.uniform(5,16); s.area(box(x,hz-h,w,h+2),r.choice(('#7a7a98','#8f8aa0','#a8808a'))); x+=w
        for a in v((20,60,350),(80,150,240,1180,1260,1360)):                                                                                                       # cranes over there
            K=v(.7,.95); s.line([(a,hz),(a,hz-44*K)],2.2,'#2f6a96'); s.line([(a+12*K,hz),(a+12*K,hz-44*K)],2.2,'#2f6a96'); s.line([(a-26*K,hz-40*K),(a+34*K,hz-58*K)],2.4,'#c9432f'); s.line([(a+6*K,hz-44*K),(a+6*K,hz-62*K),(a-22*K,hz-41*K)],1,'#4a4a60',smooth=False)
        X,Y_,k=v((222,hz+16,1.0),(850,hz+20,1.35)); f=lambda L,c,**q:P(s,L,X,Y_,k,c,**q)                                                                            # the Elbphilharmonie on its brick store
        f([(-58,0),(-58,44),(66,44),(66,0)],'#a5503c',edge=.5); windows(s,X-54*k,Y_-42*k,116*k,38*k,14,5,3,'#4a3040',.12,.4,.5); W_=[(66,50),(66,96),(50,90),(36,98),(20,86),(4,95),(-16,84),(-34,100),(-46,108),(-60,122),(-60,50)]; f(W_,'#8fc4dc',edge=.7); windows(s,X-57*k,Y_-84*k,120*k,33*k,16,5,6,'#5f98bc',.22,.7,.6); LN(s,W_[1:10],X,Y_,k,1.8,'#fdfaf0'); f([(-58,44),(-58,49),(66,49),(66,44)],'#33405e')
        sea(s,v,hz+14,v.g+10,'#f6b08a','#4f86b4','#1a4478',5,gx); s.mirror(hz+18,hz+70,tint='#4f86b4',still=.7) if False else back(s,X,hz+20,110*k,60*k,'#7a4a58',4)
        x,y=v((120,hz+66),(480,hz+70)); k=v(1,1.6); s.area([(x-46*k,y-9*k),(x-40*k,y),(x+36*k,y),(x+46*k,y-11*k)],'#2a5a8a',edge=.6); s.area(box(x-34*k,y-20*k,66*k,10*k),'#fdf6e8',edge=.5); windows(s,x-32*k,y-19*k,62*k,7*k,9,1,2,share=.7); s.area(box(x-6*k,y-27*k,18*k,7*k),'#fdf6e8',edge=.5); s.area(box(x+18*k,y-28*k,6*k,9*k),'#c9432f'); ripples(s,v,y,y+8,('#fdf6ea',),6,2,x-50*k,x+50*k)
        s.area([(v(200,900),v.g+10),(v.w+5,v(520,420)),(v.w+5,v.g+10)],'#cfc4c0',along=8); [s.line([(v(200,900)+i*v(24,60),v.g+6),(v.w+5,v(526,425)+i*9)],2,('#8f7f8c','#f6efe6')[i%2]) for i in range(7)]
    stand(s,v,j); slabs(s,v,v.g,('#8f8a98','#a49a9e','#7f7e92','#b5a6a2','#9890a0'),6,84,42,'#4a4a62')
def benthem(s,v,j):
    hz=v(410,330); day(s,v,hz,'eve',v((340,390),(1200,320)),81); r=random.Random(5)
    block(s,v(-20,120),hz+6,v(120,300),v(74,96),'#d9c9b8',v(8,16),5,3,share=.35); block(s,v(250,1000),hz+4,v(56,150),v(128,170),'#5f86a8',6,11,4,share=.42); block(s,v(310,1160),hz+6,v(90,220),v(94,130),'#cfe0e4',7,8,6,share=.3)
    x,y,k=v((186,hz+10,.9),(690,hz+10,1.3)); P(s,[(-44,0),(-44,26),(-24,48),(56,48),(72,24),(72,0)],x,y,k,'#a5412c'); P(s,[(-46,0),(-46,24),(-24,49),(-2,24),(-2,0)],x,y,k,'#c9603f',edge=.5); P(s,[(-28,0),(-28,18),(-20,18),(-20,0)],x,y,k,'#3a2a40'); [P(s,[(a,8),(a,18),(a+7,18),(a+7,8)],x,y,k,'#ffd061') for a in(10,26,42)]
    bare(s,v,v(((130,hz+12,84),(300,hz+10,70),(12,hz+14,96)),((560,hz+12,110),(930,hz+14,96),(60,hz+14,130),(1370,hz+12,120))))
    s.area(box(-5,hz+6,v.w+10,v.g-hz+10),'#bfae a2'.replace(' ',''),along=0); cx=v(206,760); a0,a1=hz+30,v.g-v(26,16)
    for i in range(6):                                                                                                                                              # the basin: concrete steps round a blue floor
        t=i/6; w0,w1=v(182,560)*(1-t*.36),v(226,760)*(1-t*.36); y0,y1=lerp(a0,a0+v(40,24),t),lerp(a1,a1-v(56,34),t); s.area([(cx-w0,y0),(cx+w0,y0),(cx+w1,y1),(cx-w1,y1)],('#e6dccf','#a89a98')[i%2],along=0,edge=.5)
    q=[(cx-w0+6,y0+5),(cx+w0-6,y0+5),(cx+w1-8,y1-5),(cx-w1+8,y1-5)]; s.area(q,'#2f7fae',along=0); m=lambda a,b:at(q,a,b); s.area([m(.05,.1),m(.4,.06),m(.62,.5),m(.3,.9),m(.03,.7)],'#5fb8c4'); s.area([m(.55,.05),m(.95,.1),m(.97,.6),m(.7,.45)],'#1f5a90'); s.line([m(.5,0),m(.5,1)],1.6,'#fdf6ea'); s.line([m(.5+.12*math.cos(a),.5+.24*math.sin(a)) for a in np.linspace(0,6.3,24)],1.5,'#fdf6ea'); s.area(curve([m(.08,.6),m(.3,.5),m(.52,.7),m(.4,.95),m(.1,.92),m(.08,.6)],5),'#9fd0e2',strength=.85)
    [s.line([m(u,.5),(m(u,.5)[0],m(u,.5)[1]-v(34,40))],2,'#c9432f') for u in(.04,.96)]
    [walker(s,v,x,y,h,q_,c) for x,y,h,q_,c in v(((86,hz+42,24,'walk','#23568f'),(286,hz+108,34,'throw','#e6a83a'),(340,hz+150,42,'sit_look','#c9382a')),((400,hz+38,30,'walk','#23568f'),(860,hz+86,42,'throw','#e6a83a'),(1180,hz+90,46,'sit_look','#c9382a'),(1300,hz+40,34,'walk_away','#2f7a5a')))]
    stand(s,v,j,True); setts(s,v,v.g,('#a89a9c','#8f8898','#bfaea8','#9a8f94'),5,30); s.area(box(-5,v.g+2,v.w+10,v(8,7)),'#c9d6dc',edge=.8)
def shoreline(s,v,ed0,ed1,cols,foam=True):
    ys=np.linspace(ed0[1],v.g+36,40); e=[(float(ed1(y))+3*math.sin(y/9),float(y)) for y in ys]
    if foam: s.area([(a-v(7,12)*((b-ed0[1])/200+.2),b+1) for a,b in e]+[(v.w+5,v.g+40),(v.w+5,ed0[1])],'#f3efe0',rough=.35)
    s.area(e+[(v.w+5,v.g+40),(v.w+5,ed0[1])],lambda x,y:mix(cols[0],cols[1],np.clip((y-ed0[1])/200+.3*np.sin(y/11+x/60),0,1)),along=6,length=22); s.area([(a+1,b) for a,b in e]+[(a+4+(b-ed0[1])*.09,b) for a,b in e[::-1]],tone(cols[1],-.3),rough=.3,strength=.6)
def amager(s,v,j,k=0):
    """three sides of the beach island: the twenty turbines of Middelgrunden; the lagoon with its bridge; south, the bridge to Sweden"""
    hz=v((388,372,392)[k],(324,316,326)[k]); at_=v(((40,374),(330,356),(70,380))[k],((200,310),(1220,300),(260,312))[k]); day(s,v,hz,('dawn','rose','cold')[k],at_,91+k); r=random.Random(9+k)
    sea(s,v,hz,v.g+20,('#f9b878','#e9b0b0','#dcebe0')[k],'#5a9ac4','#1b4a84',5+k,at_[0]); s.area([(v.w*.55,hz+1),(v.w*.7,hz-4),(v.w+5,hz-6),(v.w+5,hz+1)],'#6f82a4')
    if k==0:
        for i in range(20):                                                                                                                                         # a shallow arc of twenty
            t=i/19; x=lerp(v(120,520),v(382,1400),t); y=hz+4+v(5,7)*math.sin(math.pi*t); h=v(30,46)*(1+.5*math.sin(math.pi*t)); s.line([(x,y),(x,y-h)],1.5,'#fdf6ea'); a0=r.uniform(0,2); [s.line([(x,y-h),(x+h*.42*math.cos(a0+q*2.094),y-h+h*.42*math.sin(a0+q*2.094))],1.2,'#fdf6ea',end=.4) for q in range(3)]
        shoreline(s,v,(0,hz+60),lambda y:np.interp(y,[hz+60,hz+120,v.g,v.g+40],v([396,330,250,-20],[1460,1180,760,-20])),('#e6bf90','#cfa074')); fringe(s,[(r.uniform(*v((330,395),(1100,1440))),r.uniform(hz+v(120,90),v.g),.9) for _ in range(v(30,110))],34,('#c9b25a','#e6cf7a','#8fa04a',FROST),3,8)
        [walker(s,v,x,y,h,q,c,f) for x,y,h,q,c,f in v(((322,hz+134,40,'walk','#c9382a',False),),((1120,hz+100,46,'walk','#c9382a',False),(1168,hz+98,46,'stroll','#e6a83a',False)))]
    if k==1:
        X,Y,q=v((330,hz+2,.8),(1180,hz+2,1.1)); P(s,[(-70,0),(-70,20),(-30,34),(60,64),(60,0)],X,Y,q,'#b9cfd8',edge=.5); [LN(s,[(-66+i*13,2),(-66+i*13,20+i*4)],X,Y,q,.8,'#7f98ac') for i in range(10)]; P(s,[(28,50),(28,104),(38,106),(38,55)],X,Y,q,'#dfe8ea',edge=.4)          # Amager Bakke with its slope
        s.area(curve([(X+33*q,Y-108*q),(X+20*q,Y-122*q),(X-10*q,Y-126*q),(X-44*q,Y-138*q),(X-8*q,Y-136*q),(X+28*q,Y-128*q),(X+33*q,Y-108*q)],5),'#fdf0e0',soft=2,strength=.8)
        y0=hz+v(58,40); s.area([(-5,y0+4),(v.w*.5,y0-v(16,20)),(v.w+5,y0+4),(v.w+5,y0+10),(v.w*.5,y0-v(10,13)),(-5,y0+11)],'#fdf6ea',edge=.7); [s.line([(x,y0-v(10,13)*math.sin(math.pi*x/v.w)),(x,y0+v(16,18))],2.6,'#a8a0a8') for x in np.linspace(20,v.w-20,v(8,20))]; s.strokes([([(x,y0+4-v(20,24)*math.sin(math.pi*x/v.w)),(x,y0-6-v(20,24)*math.sin(math.pi*x/v.w))],.8,'#4a5a78',.8) for x in np.linspace(4,v.w,v(50,150))]); s.line([(x,y0-6-v(20,24)*math.sin(math.pi*x/v.w)) for x in np.linspace(-5,v.w+5,40)],1.3,'#4a5a78')
        [walker(s,v,x,y0+3-v(18,22)*math.sin(math.pi*x/v.w),v(20,28),q_,c) for x,q_,c in v(((120,'walk','#c9382a'),(230,'cycle','#e6a83a')),((420,'walk','#c9382a'),(800,'cycle','#e6a83a'),(980,'walk','#2f7a5a')))]
        fringe(s,[(r.uniform(-5,v.w+5),v.g+4,1.2) for _ in range(v(40,140))],44,('#c9b25a','#e6cf7a','#b9763a',FROST),3,8)
    if k==2:
        f=lambda t:(lerp(v(-10,60),v(400,1450),t),hz-6-v(20,24)*math.sin(math.pi*min(1,t*1.05))); s.line([f(t) for t in np.linspace(0,1,40)],3,'#4a5a78'); [s.line([f(t),(f(t)[0],hz+2)],1.6,'#8a94a8') for t in np.linspace(.02,.98,v(18,44))]                                # Oeresund bridge
        for t in(.44,.60):
            x,y=f(t); H=v(74,96); [s.line([(x+d,hz+2),(x+d*.7,y-H)],2.8,'#e6dccf') for d in(-3,3)]; [s.line([(x,y-H+6+i*v(7,9)),f(t+d*(.075-.007*i))],.6,'#5a6a88') for i in range(9) for d in(-1,1)]
        shoreline(s,v,(0,hz+40),lambda y:np.interp(y,[hz+40,hz+110,v.g,v.g+40],v([398,300,240,-20],[1460,1050,700,-20])),('#e9d0a8','#d0ab80')); gulls(s,v,v(((90,430,9),(130,418,7),(60,448,8)),((520,380,13),(570,364,10),(300,300,10),(640,392,12))))
        [walker(s,v,x,y,h,q_,c) for x,y,h,q_,c in v(((330,hz+100,34,'walk_away','#2f7a5a'),),((1200,hz+80,42,'walk_away','#2f7a5a'),))]
    stand(s,v,j)
    if k==1: boards(s,v,v.g,('#c0a890','#ad937f','#cdb69c','#a08a7c'),4,nails=v((14,),(18,700)))
    else: sandy(s,v,v.g-v(8,6),lambda x:4*math.sin(x/37),(('#e0b482','#c99a68','#f3d6a8','#b08462') if k==0 else ('#ecd4ac','#d6b48a','#fbeccb','#bd9a78')),7+k,.45,.6 if k==2 else 0)
def malmo(s,v,j):
    hz=v(396,326); at_=v((90,384),(330,316)); day(s,v,hz,'rose',at_,101); sea(s,v,hz,v.g+20,'#f6b098','#6a7ab4','#23407e',5,at_[0]); x=v(250,960)
    while x<v.w: w=random.Random(int(x)).uniform(10,22); block(s,x,hz+3,w,random.Random(int(x)+1).uniform(8,17),random.Random(int(x)).choice(('#d9c0b0','#b5705a','#c9b0b4','#a88a98')),3,2,int(x)); x+=w+1
    X,k=v((318,1.0),(1130,1.35))                                                                                                                                     # the Turning Torso: nine cubes, a quarter turn
    for i in range(9): o=10*math.cos(i*.2),12+3*math.sin(i*.35); a=X+k*(-3+i*.5); y=hz+2-i*14.5*k; s.area([(a-o[0]*k,y),(a+o[1]*k,y-1),(a+o[1]*k+.8*k,y-13*k),(a-o[0]*k+.6*k,y-12.4*k)],'#f3ece4',edge=.5); s.area([(a+(o[1]-6+i*.8)*k,y-1),(a+o[1]*k,y-1),(a+(o[1]+.8)*k,y-13*k),(a+(o[1]-5+i*.8)*k,y-13*k)],'#8f98b8'); windows(s,a-(o[0]-1)*k,y-12*k,(o[0]+3)*k,11*k,4,4,i,'#5f7098',.3,.55,.5)
    y0=hz+v(44,34); a,b=v((-5,150),(-5,560)); s.area([(a,y0+v(12,14)),(b,y0-3),(b,y0+4),(a,y0+v(24,26))],'#7a5a5c',along=2); s.line([(a,y0+v(11,13)),(b,y0-3)],1.6,'#f3cbb0'); [s.line([(lerp(a,b,t),lerp(y0+v(20,22),y0+3,t)),(lerp(a,b,t),lerp(y0+v(44,44),y0+14,t))],lerp(3.4,1.6,t),'#4a3a50') for t in np.linspace(.03,1,v(9,20))]
    X,Y,k=v((190,y0+6,.86),(700,y0+8,1.25)); f=lambda L,c,**q:P(s,L,X,Y,k,c,**q)                                                                                    # the bath house on its piles, green and white
    [LN(s,[(q,-14),(q,2)],X,Y,k,2.4,'#4a3a50') for q in range(-66,82,12)]; f([(-70,0),(-70,26),(78,26),(78,0)],'#7fae94',edge=.5); [LN(s,[(-70+i*6,0),(-70+i*6,26)],X,Y,k,.6,'#4f8070') for i in range(25)]; f([(-76,26),(-66,36),(74,36),(84,26)],'#5a4a5a',edge=.5); f([(-16,0),(-16,40),(4,56),(24,40),(24,0)],'#a9ceb4',edge=.6); f([(-20,38),(4,60),(28,38),(24,36),(4,54),(-16,36)],'#fdf6ea',edge=.4)
    for q in(-60,-44,-28,34,50,66): f([(q-5,8),(q-5,19),(q+5,19),(q+5,8)],'#fdf6ea',edge=.4); f([(q-3,10),(q-3,17),(q+3,17),(q+3,10)],'#ffd061')
    f([(-4,0),(-4,20),(12,20),(12,0)],'#fdf6ea'); LN(s,[(4,60),(4,80)],X,Y,k,1.3,DARK); f([(4,80),(18,76),(4,71)],'#f3b63c'); back(s,X,Y+8,140*k,36*k,'#3f4a78',5)
    walker(s,v,*v((66,y0+9,24),(260,y0+10,34)),'walk','#c9382a'); gulls(s,v,v(((280,300,9),(310,288,7)),((860,250,13),(910,236,10),(480,270,9)))); stand(s,v,j); boards(s,v,v.g,('#a8808a','#96707a','#b58f90','#8a6470'),7,nails=v((14,),(18,700)))
def tempelhof(s,v,j):
    hz=v(424,340); at_=v((70,408),(260,326)); day(s,v,hz,'day',at_,111); r=random.Random(3); sun_(s,at_[0],at_[1]-v(24,20),12)
    x=-5
    while x<v.w: w=r.uniform(12,30); s.area(box(x,hz-r.uniform(4,13),w,16),r.choice(('#a88a8a','#8f8aa4','#c9a08a'))); x+=w
    X,k=v((92,.8),(330,1.1)); LN(s,[(0,0),(0,120)],X,hz,k,1.6,'#8a90a8'); s.area(oval(X,hz-100*k,6*k,5*k),'#dfe4ea',edge=.5); LN(s,[(0,120),(0,138)],X,hz,k,.8,'#c9432f')                                                                                    # the television tower far off
    X,Y,k=v((290,hz+6,1.0),(1040,hz+7,1.5)); f=lambda L,c,**q:P(s,L,X,Y,k,c,**q); f([(-90,0),(-90,17),(110,17),(110,0)],'#d9c2a4',edge=.5); f([(-94,17),(-94,23),(114,23),(114,17)],'#8a7a80'); windows(s,X-88*k,Y-15*k,196*k,12*k,26,2,3,share=.12); f([(60,0),(60,48),(74,48),(74,0)],'#e6d0b0',edge=.5); f([(62,48),(62,56),(72,56),(72,48)],'#8a7a80'); f([(58,58),(67,76),(76,58)],'#fdf6ea',edge=.5); s.area(oval(X+67*k,Y-68*k,9*k,8*k),'#fdf6ea',edge=.6)       # the airport with its white radar ball
    s.area(box(-5,hz+5,v.w+10,v.g-hz+20),lambda x,y:mix('#d9b25a','#b98a44',np.clip((y-hz)/v(200,140)+.2*np.sin(x/50),0,1)),along=1); fringe(s,[(r.uniform(0,v.w),hz+9+(v.g-hz)*q,.2+.8*q) for q in sorted(r.random()**1.4 for _ in range(v(230,800)))],16,('#f0d080','#a9742f','#8f9a44','#e6bf62',FROST),4,6)
    a=v(180,560); s.area([(a-3,hz+6),(a+4,hz+6),(v(330,1100),v.g+10),(v(-90,-200),v.g+10)],'#9a92a0',along=88,rough=.06); [s.area([(lerp(a,v(120,430),t)-1.2-5*t,lerp(hz+7,v.g+10,t)),(lerp(a,v(120,430),t)+1.2+5*t,lerp(hz+7,v.g+10,t)),(lerp(a,v(120,430),t+.04)+1.4+5.4*t,lerp(hz+7,v.g+10,t+.045)),(lerp(a,v(120,430),t+.04)-1.4-5.4*t,lerp(hz+7,v.g+10,t+.045))],'#fdf6ea') for t in(.05,.14,.26,.42,.62,.84)]
    for x,y,c in v(((250,300,'#d23c2c'),(318,276,'#2f86a8')),((820,250,'#d23c2c'),(980,220,'#2f86a8'),(1220,264,'#e9a732'))): s.area([(x,y-13),(x+10,y),(x,y+15),(x-10,y)],c,edge=.7); s.line(curve([(x,y+15),(x-12,y+30),(x+4,y+40),(x-8,y+54)],5),1.2,c); s.line([(x,y),(x-v(70,160),hz+v(40,36))],.5,'#5a4a5a')
    [walker(s,v,x,y,h,q,c) for x,y,h,q,c in v(((250,hz+36,26,'hand_up','#c9382a'),(168,hz+58,30,'cycle','#23568f')),((660,hz+34,32,'hand_up','#c9382a'),(820,hz+36,32,'hand_up','#2f7a5a'),(520,hz+80,46,'cycle','#23568f')))]; stand(s,v,j,True); tar(s,v,v.g,3)
def utrecht(s,v,j):
    hz=v(392,326); day(s,v,hz,'day',v((330,376),(1230,310)),121); r=random.Random(6); x=-10
    while x<v.w+5: w=r.uniform(20,34)*v(1,1.4); h=r.uniform(34,62)*v(1,1.1); block(s,x,hz+8,w,h,r.choice(('#b5533a','#d9774a','#e9c79e','#8f4438','#f1e0c4')),3,4,int(x)+20,r.choice(('#6a4048','#8a4a40','#4f4a60')),share=.18); x+=w
    X,Y,k=v((262,hz-22,.92),(980,hz-24,1.02)); f=lambda L,c,**q:P(s,L,X,Y,k,c,**q); f([(-17,0),(-17,56),(17,56),(17,0)],'#b98a70',edge=.5); f([(-13,56),(-13,96),(13,96),(13,56)],'#c99a7a',edge=.5); f([(-9,96),(-9,126),(9,126),(9,96)],'#e0c4a0',edge=.5); f([(-9,126),(0,148),(9,126)],'#7a7a90',edge=.5); [f([(a,b),(a,b+c),(a+2.6,b+c+4),(a+5.2,b+c),(a+5.2,b)],'#4a3a50') for a,b,c in((-11,14,26),(-2.6,14,26),(6,14,26),(-9,62,22),(-2.6,62,22),(4,62,22),(-6,100,16),(1,100,16))]; f([(9,0),(17,0),(17,56),(9,56)],'#eab48a',strength=.6)     # the Dom tower
    s.area(box(-5,hz+6,v.w+10,v.g-hz+20),'#8fa24c',along=2); L=curve(v([(300,hz+16),(240,hz+30),(190,hz+58),(200,hz+110),(120,hz+190),(-60,v.g+60)],[(1100,hz+14),(900,hz+24),(700,hz+44),(690,hz+84),(420,hz+130),(-200,v.g+60)]),10); R_=curve(v([(330,hz+16),(300,hz+34),(286,hz+66),(330,hz+120),(400,hz+200),(420,v.g+60)],[(1170,hz+14),(1040,hz+28),(940,hz+50),(1010,hz+90),(1100,hz+140),(1200,v.g+60)]),10); W=[tuple(q) for q in L]+[tuple(q) for q in R_][::-1]
    s.area([(a+v(5,9),b-3) for a,b in W],'#c9b49a',rough=.1); s.area(W,lambda x,y:mix('#a9d3e2','#1f5488',np.clip((y-hz-20)/v(170,110),0,1)),along=0,length=28); s.line([tuple(q) for q in R_],v(5,7),'#a5412c'); s.line([(a,b-3) for a,b in R_],1.4,'#f1d9b8'); ripples(s,v,v(hz+100,hz+70),v.g,('#d6ebf0','#2a5f96'),4,.4,*v((90,330),(420,1000)))
    y0=hz+v(40,32); a,b=v((196,300),(690,960)); s.area([(a-10,y0+6),(lerp(a,b,.5),y0-v(9,13)),(b+10,y0+6),(b+10,y0+11),(lerp(a,b,.5),y0-3),(a-10,y0+11)],'#d9c4a8',edge=.6); s.line([(a-8,y0-4),(lerp(a,b,.5),y0-v(19,24)),(b+8,y0-4)],1.4,'#4a5a78')
    fringe(s,[(q[0]-6-r.uniform(0,8),q[1],.2+(q[1]-hz)/260) for q in L[::2]],26,('#c98a42','#e9c47c','#a9742f',FROST),5,7); bare(s,v,v(((40,hz+50,120),(100,hz+26,76),(352,hz+60,112),(20,hz+130,170)),((300,hz+40,120),(480,hz+26,90),(130,hz+70,170),(1180,hz+44,110),(1330,hz+80,180),(1060,hz+22,70))))
    x,y=v((262,hz+92),(820,hz+70)); k=v(1,1.6); s.area(curve([(x-22*k,y-5*k),(x-16*k,y),(x+18*k,y),(x+27*k,y-7*k)],4),'#d9482f',edge=.6); s.person(figure('sit_look',x=x,y=y+3*k,h=24*k,clothes={'coat':'#e6a83a','trousers':'#2c3a58','beanie':'#23568f'},things=False,light=(1,-.3))); s.line([(x-16*k,y-16*k),(x+20*k,y+3*k)],1.5,'#7a4a3a')
    walker(s,v,*v((330,hz+86,34),(1130,hz+70,44)),'walk','#23568f'); stand(s,v,j); setts(s,v,v.g,('#b5563c','#a04a38','#c96a48','#8f4238','#b8604a'),5,40,'#5a3a40')
def fano(s,v,j):
    hz=v(372,312); at_=v((80,356),(300,298)); day(s,v,hz,'dawn',at_,131); sun_(s,*at_); sea(s,v,hz,v.g,'#fbc27a','#6aa8c4','#2a6494',5,at_[0]); r=random.Random(3); s.area([(-5,hz+v(46,34)),(v(160,560),hz+v(40,28)),(v.w+5,hz+v(26,20)),(v.w+5,v.g+20),(-5,v.g+20)],'#e6bf8a',along=2); s.area([(-5,hz+v(44,32)),(v(160,560),hz+v(38,26)),(v(160,560),hz+v(43,31)),(-5,hz+v(50,38))],'#fdf3e0',rough=.4)
    for x,h,c in v(((60,22,'#d23c2c'),(104,18,'#fdf6ea'),(150,24,'#e9a732')),((200,30,'#d23c2c'),(300,24,'#fdf6ea'),(420,34,'#e9a732'),(520,26,'#2f86a8'))): y=hz+v(62,46); s.area([(x,y-3),(x-2,y-h*1.6),(x+h*.5,y-4)],c,edge=.5); s.line([(x-6,y),(x+h*.5,y)],1.4,DARK); s.area([oval(x-6,y+1,2),oval(x+h*.5,y+1,2)],DARK)
    M_=('#c9b25a','#e6cf7a','#8fa04a','#b98a3f','#f3e0a0',FROST)
    for i,(pts,c) in enumerate(v((([(190,470),(240,420),(290,404),(340,424),(395,396)],'#dfb07a'),([(-5,520),(40,474),(90,452),(140,480),(200,506),(300,470),(395,440)],'#d9a468'),([(-5,560),(60,560),(150,556),(210,530),(290,512),(350,530),(395,506)],'#cf985e')),(([(560,400),(700,350),(840,326),(960,352),(1100,330),(1240,300),(1445,330)],'#dfb07a'),([(300,430),(460,396),(560,372),(700,400),(860,384),(1040,356),(1240,380),(1445,346)],'#d9a468'),([(-5,424),(120,426),(340,440),(600,430),(800,410),(1000,428),(1200,400),(1445,420)],'#cf985e')))):
        T_=[tuple(q) for q in curve(pts,10)]; s.area(T_+[(T_[-1][0],v.g+20),(T_[0][0],v.g+20)],c,along=-14,length=26); s.area([(a,b+2) for a,b in T_]+[(a-v(10,18),b+v(12,16)+6*math.sin(a/19)) for a,b in T_[::-1]],'#fbe0ac',rough=.3,strength=.8); r_=random.Random(i+5); s.strokes([([(x,b),(x+20,b-3),(x+40,b+1)],1.2,'#b07a4a',.2) for x,b in [(r_.uniform(T_[0][0],v.w),r_.uniform(pts[0][1],v.g)) for _ in range(v(20,70))] if b>np.interp(x,[p[0] for p in T_],[p[1] for p in T_])+18])
        fringe(s,[(a+r.uniform(-4,4),b+r.uniform(0,10+i*8),.45+.35*i) for a,b in T_[::1] if r.random()<.75 and not(i==2 and a<v(240,300))],30,M_,i+3,8)
    walker(s,v,*v((262,500,40),(980,398,50)),'walk_away','#c9382a'); gulls(s,v,v(((300,330,9),(330,318,7)),((760,250,13),(810,236,10)))); stand(s,v,j,True); sandy(s,v,v.g-v(10,6),lambda x:5*math.sin(x/41),('#e0b076','#c99258','#f6d6a0','#a8743f'),7,.25); fringe(s,[(x,v.g+random.Random(x).uniform(2,30),1.1) for x in range(v(300,1000),v.w,9)],40,M_,8,8)
def wuemme(s,v,j):
    """Blockland from the other side: the lane on the crown of the dyke, the Wuemme in its bends, meadows under water"""
    hz=v(396,326); at_=v((60,380),(240,312)); day(s,v,hz,'rose',at_,141); sun_(s,at_[0],at_[1]-6,11); flat_trees(s,-5,v.w+10,hz+2,v(14,16),5,'#6f6488',v(11,12)); s.area(box(-5,hz,v.w+10,v.g-hz+20),lambda x,y:mix('#9fae58','#6f8a40',np.clip((y-hz)/v(200,130)+.2*np.sin(x/60+y/13),0,1)),along=2); r=random.Random(4)
    for pts,w0,w1 in v((([(150,hz+8),(60,hz+16),(120,hz+30),(210,hz+46),(130,hz+76),(20,hz+130),(-60,hz+210)],3,150),([(20,hz+12),(70,hz+13)],3,5),([(250,hz+22),(330,hz+24)],3,6)),(([(700,hz+7),(420,hz+13),(560,hz+24),(820,hz+36),(560,hz+58),(200,hz+92),(-160,hz+150)],3,190),([(60,hz+10),(260,hz+12)],3,7),([(900,hz+16),(1180,hz+20)],3,8))): q=curve(pts,10); s.area([(a,b-2) for a,b in ribbon(q,w0+3,w1+8)],'#7a5a40'); s.area(ribbon(q,w0,w1),lambda x,y:mix('#ffc9a0','#2f659a',np.clip((y-hz-8)/v(130,90),0,1)),along=0)
    D_=[tuple(p) for p in curve(v([(330,hz+4),(300,hz+20),(300,hz+50),(240,hz+110),(150,v.g+30)],[(1200,hz+4),(1120,hz+18),(1130,hz+40),(960,hz+90),(640,v.g+40)]),10)]; s.area(D_+[(v.w+5,v.g+40),(v.w+5,hz+2)],'#86983f',along=70); q=curve(v([(352,hz+5),(326,hz+22),(330,hz+56),(290,hz+120),(250,v.g+20)],[(1290,hz+5),(1210,hz+20),(1230,hz+46),(1090,hz+100),(960,v.g+20)]),10); s.area(ribbon(q,3,v(96,220)),'#c9b0a4',along=80); s.line([tuple(p) for p in q],1.6,'#fdf0e0',end=2.4)
    fringe(s,[(r.uniform(0,v.w),hz+10+(v.g-hz)*q_,.2+.9*q_) for q_ in sorted(r.random()**1.3 for _ in range(v(150,520)))],14,('#c9c05a','#5f7f36','#a8b850',FROST),3,6)
    A.hall(s,*v((338,hz+2,.42),(1330,hz+8,.8))); A.hall(s,*v((196,hz,.34),(900,hz+1,.5))); bare(s,v,v(((370,hz+6,36),(232,hz+2,26)),((1300,hz+6,56),(1410,hz+10,70),(960,hz+2,34)))); [goose(s,x,y,a,d,f) for x,y,a,d,f in v(((40,hz+44,6,1,True),(62,hz+48,6,1,False),(84,hz+42,5,-1,True),(230,hz+76,8,1,True)),[(300+i*34+(i%3)*9,hz+44+(i%4)*8,8,1 if i%2 else -1,i%3>0) for i in range(9)])]
    skein(s,*v((210,300),(620,230))); walker(s,v,*v((308,hz+88,44),(1140,hz+76,54)),'cycle','#e6a83a',True); stand(s,v,j); ED=lambda x:6*math.sin(x/47)+4*math.sin(x/17); turf(s,v,v.g+2,ED,('#6a8240','#94853e'),v.cols[:7],5,.4)
def gable(s,x,y,w,h,c,k=0,trim='#f3e2c0',seed=1):
    """a Flemish front: stepped, or swept"""
    r=random.Random(seed); g=h*.36; b=h-g; n=5
    if k==0: L=[(x,y-b)]+[q for i in range(n) for q in((x+w*.5*i/n,y-b-g*(i+1)/n*.92),(x+w*.5*(i+1)/n,y-b-g*(i+1)/n*.92))]; L+=[(2*x+w-a,q) for a,q in L[::-1]]
    else: L=[(x,y-b),(x+w*.06,y-b-g*.25),(x+w*.18,y-b-g*.4),(x+w*.24,y-b-g*.75),(x+w*.38,y-b-g*.85),(x+w*.5,y-h)]; L+=[(2*x+w-a,q) for a,q in L[::-1]]
    s.area(L+[(x+w,y),(x,y)],c,along=88,edge=.7); s.line(L,1.3,trim,smooth=False)
    for i in range(3):
        for q in range(3): s.area(box(x+w*(.14+.27*q),y-b*(.93-.30*i),w*.18,b*.19),'#ffd061' if r.random()<(.3 if not s.night else .55) else '#33405e',edge=.4,edge_colour=trim)
        s.line([(x,y-b*(.99-.30*i)),(x+w,y-b*(.99-.30*i))],.9,trim)
    for q in(0,1): s.area(box(x+w*(.3+.23*q),y-b-g*.36,w*.15,g*.28),'#33405e',edge=.4,edge_colour=trim)
def gent(s,v,j):
    Y=v(470,372); hz=Y; day(s,v,hz,'eve',v((330,430),(1250,340)),151); X,k=v((330,.92),(1210,1.12)); P(s,[(-22,0),(-22,92),(22,92),(22,0)],X,Y,k,'#8a7480'); P(s,[(-26,90),(0,150),(26,90)],X,Y,k,'#5a5a78',edge=.5); P(s,[(-7,0),(-7,60),(0,76),(7,60),(7,0)],X,Y,k,'#4a4058')                                        # the old post office tower
    X2=v(206,730); P(s,[(-10,0),(-10,128),(10,128),(10,0)],X2,Y,k,'#a08488'); P(s,[(-13,128),(-7,146),(-7,158),(0,178),(7,158),(7,146),(13,128)],X2,Y,k,'#5a5a78',edge=.5)                                                                     # the belfry behind
    x=-14; i=0; C=('#d9b48a','#c98a62','#e6cba0','#b5705a','#dcc09a','#a8584a','#e9d3b0','#c9a078','#b98468')
    while x<v.w: w=v((44,52,40,58,46,50,38,54)[i%8],(74,88,66,96,78,84,64,92)[i%8]); h=v((96,112,88,120,104,116,92,108)[i%8],(112,132,104,140,122,136,108,126)[i%8]); gable(s,x,Y,w,h,C[i%9],(0,1,0,0,1,0,1,0)[i%8],seed=i); x+=w-1; i+=1
    s.area(box(-5,Y-3,v.w+10,8),'#8a7f88',edge=.6); [s.area(box(x,Y-9,5,6),'#c9432f') for x in range(20,v.w,v(64,90))]; s.area(box(-5,Y+4,v.w+10,v.g-Y+20),'#3f6a9a'); s.mirror(Y+5,v.g+20,tint='#4f7aa8',still=.75); s.area(box(-5,Y+v(62,40),v.w+10,v.g-Y),'#1c437a',soft=18,strength=.75,over=True); ripples(s,v,Y+8,v.g,('#ffd9a0','#a9cfe2','#24507f'),4,.8)
    [boat(s,x,y,w) for x,y,w in v(((250,Y+26,52),),((560,Y+28,74),(940,Y+34,84)))]; stand(s,v,j); slabs(s,v,v.g,('#6f86a4','#8296ae','#5f7898','#93a4b4','#7a8aa8'),6,110,56,'#3a4668')
def herrenhausen(s,v,j):
    hz=v(376,314); day(s,v,hz,'day',v((60,360),(200,300)),161); r=random.Random(5); X=v(196,780); s.area(box(-5,hz-4,v.w+10,v.g-hz+20),'#e6cfa4',along=1)
    for x in np.linspace(-5,v.w+5,v(44,130)): s.area(curve([(x-v(7,9),hz+4),(x-v(6,8),hz-v(24,30)),(x,hz-v(32,40)-r.uniform(0,5)),(x+v(6,8),hz-v(24,30)),(x+v(7,9),hz+4)],4),r.choice(('#8a5f58','#a8705a','#7a5a68')),along=88,rough=.45)
    P(s,[(-70,0),(-70,20),(-20,20),(-20,28),(20,28),(20,20),(70,20),(70,0)],X,hz+8,v(.8,1.3),'#f3e6cc',edge=.5); windows(s,X-v(54,88),hz+8-v(14,23),v(108,176),v(10,17),16,1,3,share=.3)
    f=lambda a,t:(X+a*(v(20,40)+v(150,560)*t),hz+14+(v.g-hz-6)*t)                                                                                                  # a point of the parterre: a -1..1 across, t far to near
    s.area([f(-1.6,0),f(1.6,0),f(1.6,1),f(-1.6,1)],'#e6cfa4',along=1)
    for t0,t1 in((.06,.2),(.27,.50),(.60,1.0)):
        for a0,a1 in((-1.5,-1.02),(-.92,-.16),(.16,.92),(1.02,1.5)):
            q=[f(a0,t0),f(a1,t0),f(a1,t1),f(a0,t1)]; s.area([(a,b+3) for a,b in q],'#3f5a34'); s.area(q,'#6f9a48',edge=.6); s.area([at(q,.09,.12),at(q,.91,.12),at(q,.91,.88),at(q,.09,.88)],'#e9d8b4'); m=lambda u,w:at(q,u,w); s.line(curve([m(.18,.78),m(.22,.3),m(.42,.24),m(.5,.5),m(.58,.24),m(.78,.3),m(.82,.78),m(.6,.62),m(.5,.8),m(.4,.62),m(.18,.78)],5),v(2,3)+v(3,4)*t1,'#4f8a44'); s.area(oval(*m(.5,.5),v(4,8)*t1+1),'#c9562f')
            for u in(0,1): x,y=m(u,1); h=v(16,22)*(.4+t1); s.area([(x-h*.24,y+2),(x,y-h),(x+h*.24,y+2)],'#3f6a3c',edge=.5)
    for a,t in((-.14,.24),(.14,.24),(-.14,.55),(.14,.55)): x,y=f(a,t); h=v(24,36)*(.5+t); s.area(box(x-h*.14,y-h*.3,h*.28,h*.3),'#cfc4b8',edge=.5); s.line([(x,y-h*.3),(x+h*.04,y-h*.8)],h*.17,'#fbf6ec'); s.line([(x,y-h*.68),(x+h*.18,y-h*.9)],h*.06,'#fbf6ec'); s.area(oval(x+h*.03,y-h*.9,h*.08),'#fbf6ec',edge=.4)
    x,y=f(0,.42); H=v(170,170); s.area(oval(x,y,v(26,54),v(7,11)),'#5fa0c4',edge=1.6,edge_colour='#efe3cc'); s.strokes([([(x+r.uniform(-1,1),y),(x+r.gauss(0,3),y-H*r.uniform(.6,1)),(x+r.gauss(5,7),y-H*r.uniform(.45,.9))],r.uniform(.8,2.2),r.choice(('#ffffff','#e6f3f8','#bfe0ea')),.3) for _ in range(v(60,90))]); s.area(curve([(x-3,y-H*.5),(x-2,y-H),(x+10,y-H*.95),(x+v(26,40),y-H*.5),(x+v(20,30),y-H*.2),(x+3,y-H*.3),(x-3,y-H*.5)],5),'#eaf4f6',soft=5,strength=.6)
    walker(s,v,*v((276,hz+92,34),(980,hz+70,40)),'walk','#c9382a'); stand(s,v,j,True); sandy(s,v,v.g-2,lambda x:0,('#e9d3a8','#d3b486','#fbecc8','#b99a72'),7,.35)
def odense(s,v,j):
    hz=v(392,318); day(s,v,hz,'day',v((330,376),(1230,304)),171); r=random.Random(8); x=-10
    while x<v.w+5: w=r.uniform(22,40)*v(1,1.3); h=r.uniform(16,34)*v(1,1.2); block(s,x,hz+8,w,h,r.choice(('#e9b14e','#f1e3cc','#c9603f','#d9a05a','#f3ead8')),3,2,int(x)+20,'#b5482f',share=.2); x+=w
    s.area(box(-5,hz+6,v.w+10,v.g-hz+20),'#8a9a4c',along=2)
    def pav(x,y,a,h):                                                                                                                                                # a round pavilion: a ring of slanting timbers under a roof of grass
        s.area(oval(x,y,a,a*.27),'#5a3a30'); s.area([(x-a,y)]+[(x+a*math.cos(t),y+a*.27*math.sin(t)) for t in np.linspace(math.pi,0,24)]+[(x+a*math.cos(t),y-h+a*.27*math.sin(t)) for t in np.linspace(0,math.pi,24)],'#ffcf5a' if s.night else '#f0c27a')
        n=int(a/2.6); s.strokes([([(x+a*math.cos(t),y+a*.27*math.sin(t)),(x+a*math.cos(t+d),y-h+a*.27*math.sin(t+d))],1.9,'#8a4f2c',.9) for t in np.linspace(.04,math.pi-.04,n) for d in(-.12,.12)]); s.area(oval(x,y-h,a*1.12,a*.32),'#c98a52',edge=.7); s.area(oval(x,y-h-2,a*1.04,a*.28),'#8fa04a',edge=.4); r_=random.Random(int(x)); s.strokes([([(q,z),(q+2,z-5)],1.1,r_.choice(('#c9b25a','#6f8a3c','#d9a04a')),.3) for q,z in [(x+a*.95*u*math.cos(t),y-h-2+a*.25*u*math.sin(t)) for u,t in [(r_.random()**.5,r_.uniform(0,6.28)) for _ in range(int(a*1.4))]]])
    def hedge(pts,h0,h1,c='#3f6a3c'):
        q=curve(pts,10); H=[(a,b,lerp(h0,h1,i/len(q))) for i,(a,b) in enumerate(q)]; s.area([(a,b) for a,b,_ in H]+[(a,b-h) for a,b,h in H[::-1]],c,along=80,edge=.5); s.area([(a,b-h) for a,b,h in H]+[(a+h*.12,b-h*1.28) for a,b,h in H[::-1]],'#8fae54',rough=.2); r_=random.Random(len(pts)); s.strokes([([(a,b-h*u),(a+2,b-h*u-3)],1.1,r_.choice(('#6f9a48','#2f5230','#a9b85a')),.3) for a,b,h in H for u in(r_.random(),r_.random(),r_.random())])
    pav(*v((250,hz+34,62,22),(1010,hz+30,130,34))); pav(*v((70,hz+52,54,22),(560,hz+44,100,30))); hedge(v([(395,hz+60),(320,hz+72),(240,hz+66),(170,hz+82),(110,hz+76)],[(1445,hz+50),(1220,hz+62),(960,hz+54),(740,hz+72),(500,hz+60)]),10,15)
    s.area(ribbon(curve(v([(395,hz+92),(290,hz+100),(250,hz+134),(330,hz+190),(395,hz+250)],[(1445,hz+76),(1100,hz+84),(900,hz+112),(1120,hz+150),(1300,hz+190)]),10),v(12,20),v(60,120)),'#d9c4a4',along=2); hedge(v([(395,hz+118),(330,hz+124),(300,hz+146),(350,hz+176),(395,hz+186)],[(1445,hz+96),(1180,hz+100),(1080,hz+124),(1260,hz+150),(1445,hz+158)]),18,30); hedge(v([(-5,hz+100),(70,hz+112),(150,hz+104),(210,hz+130),(196,hz+160)],[(-5,hz+80),(300,hz+92),(600,hz+84),(780,hz+110),(740,hz+140)]),16,28)
    bare(s,v,v(((330,hz+60,130),(140,hz+48,90)),((1330,hz+60,170),(800,hz+44,120),(330,hz+46,130)))); walker(s,v,*v((262,hz+140,42),(960,hz+116,50)),'walk','#c9382a'); stand(s,v,j,True); setts(s,v,v.g,('#b0a09c','#94909c','#c4b0a0','#a0908c','#c98a6a'),6,30)
def arthur(s,v,j):
    """St Margaret's Loch: the crags straight above the water"""
    hz=v(410,328); day(s,v,hz,'day',v((40,396),(160,316)),181); r=random.Random(7); k=v(1,2.55); X=lambda a:v(a,a*2.55+250); H=v(1,.72); m=lambda a,b:(X(a),hz+14-b*H)
    T_=[(100,0),(130,20),(160,40),(186,56),(196,80),(206,118),(226,130),(262,140),(300,150),(330,166),(372,178),(410,172),(480,150),(560,150)]; s.area([m(-60,0),m(-20,12),m(60,22),m(120,18),m(180,0)],'#7a86a0',along=4)
    s.area([m(*p) for p in T_]+[m(560,-10),m(90,-10)],'#a8923f',along=30,length=26)
    C=[(186,54),(194,82),(206,118),(226,129),(262,136),(296,128),(320,112),(330,92),(300,76),(262,66),(226,58)]; s.area([m(*p) for p in C],'#7a4f44',along=88); 
    for i in range(v(46,80)): a=r.uniform(190,322); t0=np.interp(a,[186,206,262,320],[70,116,134,110]); t1=np.interp(a,[186,226,300,330],[54,60,76,90]); b0=lerp(t1,t0,r.uniform(.5,1)); b1=lerp(t1,t0,r.uniform(0,.45)); w=r.uniform(1,4)*k*.8; s.area([m(a,b0),(m(a,b0)[0]+w,m(a,b0-3)[1]),(m(a,b1)[0]+w*1.2,m(a,b1)[1]),m(a-1,b1+4)],r.choice(('#4a3040','#c9825a','#e6a874','#5f3f48','#9a6250')),along=88,rough=.25)
    fringe(s,[(*m(a,np.interp(a,[p[0] for p in T_],[p[1] for p in T_])*r.random()*.98),.6) for a in [r.uniform(110,450) for _ in range(v(120,260))] if not(186<a<326 and r.random()<.8)],15,('#e6c05a','#8a7a34','#c98a3a','#6f7a3a','#f3dc90'),4,6); s.area([m(330,166),m(372,178),m(410,172),m(400,150),m(360,152)],'#8a6a54',rough=.3,along=60)
    s.area([m(100,1),m(560,3),m(560,-14),m(80,-12)],'#7a8a40',rough=.3); X0,Y0=m(150,34); P(s,[(-7,0),(-7,16),(-1,16),(-1,8),(7,8),(7,0)],X0,Y0,v(1,1.5),'#c9a890',edge=.5)                                                                              # what is left of St Anthony's Chapel
    y0=hz+v(20,17); s.area(box(-5,y0,v.w+10,v.g-y0+20),'#3f78a8'); s.mirror(y0+1,v.g+16,tint='#4f86b0',still=.75); s.area(box(-5,y0+v(80,54),v.w+10,v.g),'#1c477c',soft=18,strength=.75,over=True); ripples(s,v,y0+6,v.g,('#e6f0ea','#8fc0da','#24507f'),4,.8)
    for x,y,a in v(((120,y0+34,7),(152,y0+40,8),(230,y0+58,9)),((420,y0+30,12),(480,y0+38,13),(700,y0+56,14),(1000,y0+40,11))): s.area(curve([(x-a,y-a*.3),(x-a*.4,y-a*.7),(x+a*.7,y-a*.55),(x+a,y),(x-a*.6,y),(x-a,y-a*.3)],4),'#ffffff',edge=.5); s.line(curve([(x-a*.7,y-a*.3),(x-a*1.0,y-a*1.1),(x-a*.7,y-a*1.6),(x-a*1.0,y-a*1.75)],4),a*.2,'#ffffff'); s.area(oval(x-a*1.1,y-a*1.68,a*.2,a*.1),'#e08a3a')
    s.tree('bare',*v((356,v.g+4,236),(1390,v.g+4,330)),seed=4); stand(s,v,j); ED=lambda x:6*math.sin(x/47)+4*math.sin(x/17); turf(s,v,v.g+2,ED,('#7a8a3a','#a08a3e'),v.cols[:7],9,.2)
def hut(s,x,y,w,h,c,roof='#5a5068',seed=1,lit_=.4):
    r=random.Random(seed); s.area([(x,y),(x,y-h),(x+w*.5,y-h-w*.42),(x+w,y-h),(x+w,y)],c,along=88,edge=.6); d=w*.7; s.area([(x+w,y),(x+w,y-h),(x+w+d,y-h),(x+w+d,y)],tone(c,-.25),along=88,edge=.5); s.area([(x+w*.5,y-h-w*.42),(x+w,y-h),(x+w+d,y-h),(x+w*.5+d,y-h-w*.42)],roof,edge=.5); s.line([(x,y),(x,y-h),(x+w*.5,y-h-w*.42),(x+w,y-h),(x+w,y)],1.2,'#fdf6ea',smooth=False)
    for a in(.2,.58): s.area(box(x+w*a,y-h*.72,w*.22,h*.36),'#ffd061' if r.random()<lit_ else '#33405e',edge=.9,edge_colour='#fdf6ea')
    s.area(box(x+w+d*.35,y-h*.7,d*.3,h*.34),'#33405e',edge=.8,edge_colour='#fdf6ea')
def styrso(s,v,j):
    hz=v(384,320); at_=v((320,366),(1200,306)); day(s,v,hz,'dawn',at_,191); sun_(s,at_[0],at_[1]); sea(s,v,hz,v.g+20,'#fbc48a','#4f8ebc','#1a4680',5,at_[0]); r=random.Random(4)
    def isle(x,y,w,h,seed): q=random.Random(seed); T_=[(x+w*(i/9-.5),y-h*math.sin(math.pi*i/9)**.55*q.uniform(.7,1.05)) for i in range(10)]; T_[0]=(x-w*.5,y);T_[-1]=(x+w*.5,y); T_=[tuple(p) for p in curve(T_,5)]; s.area(T_,'#b57f7c',along=8,rough=.15); s.area([(a,b) for a,b in T_]+[(a+3,min(y,b+h*.3)) for a,b in T_[::-1]],'#f0b490',rough=.35); s.area([(x-w*.5,y),(x+w*.5,y),(x+w*.46,y+3),(x-w*.46,y+3)],'#3f3a5c'); [s.line([(a,b+4),(a+q.uniform(-6,6),b+h*.7)],.9,'#6a4a60',end=.3) for a,b in T_[4:-4:4]]; back(s,x,y+3,w*.8,h*.8,'#4a5078',seed)
    isle(*v((60,hz+3,120,9,1),(200,hz+4,360,14,1))); isle(*v((330,hz+6,150,12,2),(900,hz+7,420,18,2))); isle(*v((206,hz+38,280,44,3),(860,hz+46,760,60,3)))
    for x,y,w,h,c,sd in v(((96,hz+22,20,16,'#b5382c',1),(136,hz+8,22,18,'#fdf3da',2),(176,hz-4,22,18,'#b5382c',3),(220,hz-2,24,18,'#f0d28a',4),(270,hz+10,22,17,'#fdf3da',5),(306,hz+26,20,14,'#b5382c',6)),((560,hz+30,34,24,'#b5382c',1),(640,hz+8,36,28,'#fdf3da',2),(730,hz-6,36,28,'#b5382c',3),(820,hz-8,40,30,'#f0d28a',4),(920,hz-4,36,28,'#fdf3da',5),(1010,hz+10,36,28,'#b5382c',6),(1110,hz+30,34,24,'#fdf3da',7))): hut(s,x,y,w,h,c,seed=sd)
    for x,y,w,h in v(((110,hz+42,18,13),(236,hz+44,18,13),(262,hz+44,18,13)),((620,hz+52,30,20),(664,hz+53,30,20),(960,hz+54,30,20))): hut(s,x,y,w,h,'#a8342a',seed=int(x),lit_=0); [s.line([(x+q,y),(x+q,y+9)],2,'#4a3a50') for q in(2,w*.6,w*1.5)]
    s.line([(v(182,810),hz-6),(v(182,810),hz-v(52,66))],1.5,'#fdf6ea'); s.area([(v(182,810),hz-v(52,66)),(v(204,842),hz-v(48,60)),(v(182,810),hz-v(43,54))],'#2a62b0'); s.line([(v(182,810),hz-v(47.5,60)),(v(203,840),hz-v(47.5,60))],1.8,'#ffcf3a')
    x,y=v((286,hz+92),(420,hz+72)); k=v(1,1.6); s.area([(x-44*k,y-10*k),(x-38*k,y),(x+34*k,y),(x+46*k,y-13*k)],'#fdf6ea',edge=.6); s.area(box(x-36*k,y-5*k,72*k,3*k),'#2a62b0'); s.area(box(x-32*k,y-21*k,58*k,11*k),'#fdf6ea',edge=.5); windows(s,x-30*k,y-20*k,54*k,8*k,8,1,2,share=.7); s.area(box(x-2*k,y-29*k,18*k,8*k),'#fdf6ea',edge=.5); [s.line([(x+(50+i*8)*k,y+1+i),(x+(62+i*10)*k,y+2+i)],1.3,'#fdf6ea') for i in range(3)]
    gulls(s,v,v(((60,320,10),(96,306,8),(120,330,7)),((330,240,13),(390,226,10),(1050,236,12)))); stand(s,v,j); rock(s,v,v.g,lambda x:9*math.sin(x/61)+5*math.sin(x/23))
def cospuden(s,v,j):
    hz=v(390,322); at_=v((300,374),(1100,308)); day(s,v,hz,'cold',at_,201); sun_(s,*at_); flat_trees(s,-5,v.w+5,hz+2,v(11,14),5,'#7a6474',v(9,11)); X,k=v((96,.9),(360,1.15))
    [LN(s,[(-9,0),(-5,94)],X,hz,k,2,'#a8683c'),LN(s,[(9,0),(5,94)],X,hz,k,2,'#a8683c')]; [LN(s,[(-9+i*.45,i*10),(8.5-i*.45,i*10+10)] if i%2 else [(9-i*.45,i*10),(-8.5+i*.45,i*10+10)],X,hz,k,1.3,'#d99a5a') for i in range(9)]; P(s,[(-9,94),(-9,104),(9,104),(9,94)],X,hz,k,'#c98a52',edge=.5); P(s,[(-11,108),(0,116),(11,108)],X,hz,k,'#7a4a34')                                       # the timber tower on the Bistumshoehe
    sea(s,v,hz,v.g+20,'#f3deb0','#5fa2cc','#1c4f88',5,at_[0]); a,b=v((395,176),(1445,760)); y=hz+v(76,54); s.area([(a,y),(b,y-v(14,12)),(b,y-v(9,7)),(a,y+v(11,11))],'#b98a62',along=2,edge=.5); [s.line([(lerp(b,a,t),y-v(12,10)+t*12),(lerp(b,a,t),y+v(6,6)+t*24)],1.6+2.4*t,'#5a4458') for t in np.linspace(.04,1,v(8,16))]; s.line([(b,y-v(26,26)),(a,y-v(22,24))],1.4,'#fdf6ea'); s.strokes([([(lerp(b,a,t),y-v(26,26)+4*t),(lerp(b,a,t),y-v(12,10)+t*10)],1.1,'#fdf6ea',.9) for t in np.linspace(0,1,v(14,34))])
    [sail(s,*q) for q in v(((60,hz+36,15),(216,hz+22,11)),((300,hz+40,28),(560,hz+22,18),(700,hz+60,34)))]; [walker(s,v,x,y_,h,q,c) for x,y_,h,q,c in v(((250,y-6,30,'walk','#c9382a'),(330,y,34,'rail','#e6a83a')),((900,y-6,36,'walk','#c9382a'),(1010,y-5,38,'rail','#e6a83a'),(1260,y,42,'walk_away','#23568f')))]
    shoreline(s,v,(0,hz+v(150,104)),lambda y_:np.interp(y_,[hz+150*v(1,.69),v.g-20,v.g,v.g+40],v([398,300,250,-20],[1460,1000,700,-20])),('#e6cfa8','#cfae84')); fringe(s,[(x,v.g+random.Random(x).uniform(-26,4),1) for x in range(v(290,1000),v.w,8)],40,('#c98a42','#e9c47c','#a9742f',FROST),5,7); stand(s,v,j); sandy(s,v,v.g-v(8,6),lambda x:4*math.sin(x/37),('#e3cba4','#cdaf86','#f6e6c6','#b0926e'),9,.5,.35)
def waal(s,v,j):
    """the new arch over the Waal, and before it the channel that was dug, seen from the island"""
    hz=v(416,334); day(s,v,hz,'day',v((60,400),(220,320)),211); flat_trees(s,-5,v.w+5,hz+2,v(8,10),5,'#7a7a90',v(8,10)); s.area(box(-5,hz,v.w+10,v.g-hz+20),lambda x,y:mix('#a9cfe0','#1f5488',np.clip((y-hz)/v(190,130),0,1)),along=0,length=30); ripples(s,v,hz+4,v.g,('#e6f0ea','#8fc0da','#2a5f96','#1b477c'),4,.9)
    x0,x1=v((120,378),(560,1260)); y=lambda x:hz-v(16,20)-v(5,8)*math.sin(math.pi*(x+20)/v.w); H=v(124,150); arc=lambda t,d=0:(lerp(x0,x1,t)+d,y(lerp(x0,x1,t))-H*math.sin(math.pi*t)**.86)
    for d,c,w in((v(9,16),'#a8b4c0',v(5,8)),(0,'#fbf6ec',v(7,11))):
        [s.line([arc(t,d),(lerp(x0,x1,t)*.5+lerp(x0,x1,1-t)*.5+(t-.5)*(x1-x0)*.72+d,y(195))],.7,'#7f8ca0') for t in np.linspace(.08,.92,17)]; s.line([arc(t,d) for t in np.linspace(0,1,50)],w,c); s.line([(a-1,b-w*.3) for a,b in [arc(t,d) for t in np.linspace(0,1,50)]],1.2,'#ffffff')
    s.area([(x,y(x)-3) for x in np.linspace(-5,v.w+5,40)]+[(x,y(x)+v(5,7)) for x in np.linspace(v.w+5,-5,40)],'#e6dccb',edge=.6); s.strokes([([(x,y(x)-3),(x,y(x)-9)],.8,'#7f8ca0',.8) for x in np.linspace(0,v.w,v(40,110))]); [s.area(box(x,y(x)-v(9,12),v(14,24),v(6,8)),c,edge=.5) for x,c in v(((60,'#c9432f'),(210,'#2a62b0'),(300,'#fdf6ea')),((300,'#c9432f'),(700,'#2a62b0'),(1000,'#fdf6ea'),(1320,'#e9a732')))]
    for a in v((-40,20,80),(-60,60,180,300,420)):                                                                                                                    # the brick vaults of the approach
        w=v(60,120); s.area([(a,y(a)+v(5,7)),(a+w,y(a)+v(5,7)),(a+w,hz+v(6,8))]+[(a+w*.5+w*.42*math.cos(t),hz+v(8,10)-v(17,24)*math.sin(t)) for t in np.linspace(0,math.pi,14)]+[(a,hz+v(6,8))],'#b5533a',edge=.6); s.line([(a+w*.5+w*.42*math.cos(t),hz+v(8,10)-v(17,24)*math.sin(t)) for t in np.linspace(0,math.pi,14)],1.8,'#efe3cc')
    [s.area(box(x-v(4,7),y(x)+4,v(8,14),hz+8-y(x)),'#d9cdbc',edge=.5) for x in(x0,x1)]; X,Y=v((250,hz+42),(760,hz+38)); k=v(1,1.8); s.area([(X-90*k,Y-6*k),(X-84*k,Y),(X+80*k,Y),(X+92*k,Y-9*k)],'#2a3f68',edge=.6); s.area(box(X-70*k,Y-10*k,118*k,5*k),'#b5533a'); s.area(box(X+56*k,Y-19*k,20*k,12*k),'#fdf6ea',edge=.5); s.area(box(X+59*k,Y-17*k,14*k,5*k),'#ffd061'); ripples(s,v,Y,Y+7,('#fdf6ea',),3,1.6,X-96*k,X+90*k)
    I=[tuple(p) for p in curve(v([(395,hz+76),(330,hz+80),(250,hz+92),(200,hz+104),(270,hz+116),(395,hz+124)],[(1445,hz+58),(1200,hz+60),(900,hz+70),(740,hz+80),(960,hz+92),(1445,hz+96)]),8)]; s.area([(a,b+3) for a,b in I],'#5a4038'); s.area(I,'#a9a44e',along=2); r=random.Random(4); [pollard(s,x,y_,h,int(x)) for x,y_,h in v(((330,hz+100,56),(372,hz+98,64)),((1080,hz+78,80),(1200,hz+76,96),(1360,hz+78,110)))]; fringe(s,[(r.uniform(*v((240,390),(860,1440))),hz+r.uniform(*v((92,118),(68,92))),.7) for _ in range(v(50,150))],20,('#c98a42','#e9c47c','#8f9a44'),4,7)
    stand(s,v,j); ED=lambda x:6*math.sin(x/47)+4*math.sin(x/17); turf(s,v,v.g+2,ED,('#7f8a40','#a8904a'),v.cols[:7],5,.25)
def aalborg(s,v,j):
    hz=v(400,324); day(s,v,hz,'cold',v((40,386),(160,310)),221); x=v(-10,-20); r=random.Random(9)
    for i,(w,h,c) in enumerate(((46,58,'#dfe4e6'),(30,72,'#c9d3da'),(28,34,'#b5705a'),(44,30,'#3f8fae'),(30,40,'#d9c4ae'),(38,92,'#3f4a66'),(48,64,'#8fb4c8'),(44,54,'#cfdade'),(40,40,'#b5533a'),(50,60,'#dfe4e6'))*2):
        w*=v(1,1.75); h*=v(1,1.2)
        if x>v.w: break
        block(s,x,hz+6,w,h,c,4 if c!='#3f8fae' else 1,6 if c!='#3f8fae' else 1,i,share=.2) if c!='#3f8fae' else (s.area(box(x,hz+6-h,w,h),c,edge=.6),s.area(oval(x+w/2,hz+6-h,w/2,w*.12),'#8fcbe0',edge=.6)); x+=w+r.uniform(1,7)
    sea(s,v,hz+5,v.g+20,'#cfe6e6','#4f9ac0','#17508a',5); q=lambda a,b:(v(a,a*3.0+320),hz+b*v(1,.72))                                                                              # the terraces step down into the fjord
    for i in range(6): t=i*13; s.area([q(150+i*21-6,40+t),q(420,34+t),q(420,54+t),q(128+i*21*0+i*6,60+t)] if False else [q(112+i*20,150-t),q(420,140-t),q(420,140-t+14),q(108+i*20,150-t+14)],'#8f98a8',edge=.6); s.area([q(112+i*20,150-t),q(420,140-t),q(420,128-t),q(130+i*20,137-t)],('#efe6da','#dfd9d2')[i%2],along=0,edge=.5); s.line([q(112+i*20,150-t),q(420,140-t)],1.6,'#ffffff')
    s.area([q(232,72),q(420,62),q(420,44),q(236,50)],'#e6dccf',along=0); [ (s.line([(x_,y_),(x_+1,y_-h)],2.6,'#8a4a3a'),s.area(oval(x_+4,y_-h,4.5,3),'#ffe08a')) for x_,y_,h in [(*q(a,58),v(92,110)) for a in(262,312,362)]]; s.tree('birch',*q(290,56),v(64,80)); s.tree('birch',*q(384,54),v(70,86))
    [walker(s,v,*q(a,b),h*v(1,1.25),p,c) for a,b,h,p,c in((170,120,32,'sit_look','#c9382a'),(230,92,28,'walk','#23568f'),(196,106,30,'sit_look','#e6a83a'),(344,60,26,'cycle','#2f7a5a'))]; X,Y=q(250,166); back(s,X,Y,v(250,700),30,'#4a6a90',3); stand(s,v,j); slabs(s,v,v.g,('#e3dad0','#cfccd0','#eee4d8','#c4c0c8','#d9cfc6'),6,130,60,'#7a7f94')
def sanssouci(s,v,j):
    hz=v(300,268); X=v(195,780); day(s,v,hz+60,'day',v((60,330),(300,296)),231); flat_trees(s,-5,v.w+5,hz+30,v(34,40),5,'#8a6058',v(13,16)); k=v(.98,2.15); f=lambda L,c,**q:P(s,L,X,hz+18,k,c,**q)
    f([(-112,0),(-112,17),(112,17),(112,0)],'#f0c25a',edge=.6); f([(-114,17),(-114,21),(114,21),(114,17)],'#fbf3e0'); f([(-22,0),(-22,24),(22,24),(22,0)],'#f6d27a',edge=.5); [f([(-24*math.cos(t),24+20*math.sin(t)) for t in np.linspace(0,math.pi,16)],'#5fa58c',edge=.6)]; f([(-3,43),(-3,49),(3,49),(3,43)],'#ffcf5a'); [f([(a-2.6,2),(a-2.6,12),(a,15),(a+2.6,12),(a+2.6,2)],'#ffe9a8' if s.night else '#4a5a78',edge=.4) for a in range(-106,110,10)]; [LN(s,[(a,1),(a,17)],X,hz+18,k,1.2,'#fbf3e0') for a in range(-101,110,10)]
    # six terraces: each wall swings back towards the middle, so that the sun stands in it; what lies higher is further off, narrower, lower and paler
    s.area(box(-5,hz+14,v.w+10,v(230,210)),lambda x,y:mix('#a9b45a','#7f9444',.5+.5*np.sin(x/41+y/17)),along=0)
    n=v(15,25); T_=[]; y=hz+18; r=random.Random(4)
    for i in range(6): W=v(176,560)+i*v(30,120); g=v(5,5)+i*v(2.4,2.5); h=v(12,10)+i*v(4.4,4.2); bow=v(7,13)+i*v(3.4,7); T_.append((W,g,h,bow,y)); y+=g+h
    for i,(W,g,h,bow,y0) in enumerate(T_):
        b=lambda x,y_:y_+bow*((x-X)/W)**2; xs=np.linspace(X-W,X+W,44); far=1-i/5; w=W/n*.62; lit=lambda u:.5+.5*u*v.sun
        s.area([(x,b(x,y0)-2) for x in xs]+[(x,b(x,y0+g)) for x in xs[::-1]],lambda a,c,far=far:mix(mix('#c3cb62','#7f9a3c',.5+.5*np.sin(a/23)),'#d9d3a0',.45*far),along=0)
        s.area([(x,b(x,y0)-2) for x in xs]+[(x,b(x,y0)+g*.45) for x in xs[::-1]],'#4a4a68',strength=.42,over=True,soft=1)                                                                       # the wall above throws its shade on the grass
        s.area([(x,b(x,y0+g)) for x in xs]+[(x,b(x,y0+g+h)) for x in xs[::-1]],lambda a,c,far=far,W=W:mix(mix('#c99a6c','#f3d6a0',np.clip(.5-.75*(a-X)/W*v.sun,0,1)),'#e9d6bc',.4*far),along=0,edge=.6)
        s.line([(x,b(x,y0+g)-.6) for x in xs],1.2+i*.34,'#fff6e2'); s.line([(x,b(x,y0+g)+1.8+i*.3) for x in xs],.8,'#8a6a58')
        for q in range(n*2+1):
            u=(q-n)/n; x=X+u*W*.985
            if abs(x-X)<v(17,32)+i*v(2,5)+w*.6: continue
            yy=b(x,y0+g); t=.1*h
            if q%2==0:                                   # a niche behind glass: dark in its depth, one pane catches the sky, white bars, two leaves
                O=[(x-w*.5,yy+h*.97),(x-w*.5,yy+h*.34),(x-w*.28,yy+h*.17),(x+w*.28,yy+h*.17),(x+w*.5,yy+h*.34),(x+w*.5,yy+h*.97)]; s.area(O,'#2f5f66' if (q//2+i)%4 else '#ffcf6a' if s.night else '#8fc6cc',edge=.6+i*.1,edge_colour='#fdf6ea'); s.area([(x-w*.5,yy+h*.97),(x-w*.5,yy+h*.4),(x-w*.12,yy+h*.4)],'#a9dcd8',strength=.8); s.line([(x,yy+h*.18),(x,yy+h*.96)],.7+i*.14,'#fdf6ea'); s.line([(x-w*.5,yy+h*.55),(x+w*.5,yy+h*.55)],.5+i*.1,'#fdf6ea')
            elif i>1: s.strokes([([(x+r.uniform(-1,1)*w*.16,yy+h*.95),(x+r.uniform(-1,1)*w*.2,yy+h*.5),(x+r.uniform(-1,1)*w*.22,yy+h*.12)],1+i*.16,r.choice(('#7a5a3a','#8a7a3a')),.4) for _ in range(2)])      # the vine on the wall between
            if q%4==1 and i<5:                           # a clipped yew on the grass above this wall
                z=v(9,10)+i*v(2.6,3.4); a=yy-1; s.area([(x-z*.3,a),(x-v.sun*z*1.5,a+g*.5),(x+z*.3,a+1)],'#33405a',strength=.5,over=True,soft=1); s.area([(x-z*.36,a),(x-z*.2,a-z*.7),(x,a-z*1.35),(x+z*.2,a-z*.7),(x+z*.36,a)],mix('#2f5a34','#6f8a6a',.5*far),edge=.4); s.line([(x+v.sun*z*.12,a-z*1.1),(x+v.sun*z*.24,a-z*.2)],1+i*.2,'#8fb05a',end=.5)
    A=v(11,20); B=v(28,62); Y0=hz+16; Y1=y; f_=lambda t:lerp(A,B,t)                                                                                                                          # the stair in the middle, 132 steps, straight up to the house
    s.area([(X-f_(0)-3,Y0),(X+f_(0)+3,Y0),(X+f_(1)+6,Y1+4),(X-f_(1)-6,Y1+4)],'#cdb594',edge=.7); s.area([(X-f_(0),Y0),(X+f_(0),Y0),(X+f_(1),Y1+3),(X-f_(1),Y1+3)],'#fbf1dc')
    for i,(W,g,h,bow,y0) in enumerate(T_):
        for q in range(v(5,7)): z=y0+g+h*q/v(5,7); t=(z-Y0)/(Y1-Y0); s.line([(X-f_(t),z),(X+f_(t),z)],.8+i*.12,'#a88c74',smooth=False)
        t=(y0+g*.5-Y0)/(Y1-Y0); s.area([(X-f_(t),y0),(X+f_(t),y0),(X+f_(t),y0+g*.8),(X-f_(t),y0+g*.8)],'#e6d3ae')
    s.area(box(-5,y+v(12,10),v.w+10,v.g-y+10),'#e6cfa4',along=1); s.area([(v(-5,-5),v.g+6),(v(-5,-5),y+v(26,18)),(v(120,480),y+v(24,18)),(v(80,330),v.g+6)],'#8fa24c'); s.area([(v.w+5,v.g+6),(v.w+5,y+v(26,18)),(v(270,1080),y+v(24,18)),(v(310,1230),v.g+6)],'#8fa24c'); yy=y+v(42,30); s.area(oval(X,yy,v(54,140),v(13,16)),'#4f94bc',edge=2,edge_colour='#fbf3e0'); s.area(oval(X,yy-1,v(8,16),4),'#f0e6d4'); s.strokes([([(X,yy-4),(X+r_*.4,yy-v(56,60)*u),(X+r_,yy-3)],1.2,'#ffffff',.3) for r_,u in [(random.Random(i).uniform(-24,24),random.Random(i+50).uniform(.5,1)) for i in range(26)]])
    walker(s,v,*v((262,y+58,40),(1010,y+34,42)),'walk','#c9382a'); stand(s,v,j,True); sandy(s,v,v.g-2,lambda x:0,('#ecd6ac','#d6b88a','#fdf0d0','#b99a72'),8,.35)
def holtenau(s,v,j):
    hz=v(396,322); day(s,v,hz,'day',v((40,382),(160,308)),241); flat_trees(s,-5,v(230,760),hz+2,v(9,11),4,'#7a6a86',9); sea(s,v,hz,v.g+20,'#cfe6ea','#3f86bc','#174a86',5); r=random.Random(5); s.area([(v(160,560),hz-2),(v.w+5,hz-v(30,24)),(v.w+5,v.g+30),(v(120,500),v.g+30),(v(196,700),hz+v(100,74)),(v(236,860),hz+v(40,28)),(v(170,620),hz+4)],'#8fa24a',along=6)
    X0,Y0=v((96,hz+24),(330,hz+24)); k=v(.86,1.5); s.area([(X0-86*k,Y0-14*k),(X0-78*k,Y0),(X0+80*k,Y0),(X0+96*k,Y0-20*k)],'#c9432f',edge=.7); s.area(box(X0-78*k,Y0-4*k,160*k,4*k),'#7a2a30'); [s.area(box(X0+(-52+q*14)*k,Y0-(24+(q%3)*7)*k,13*k,(10+(q%3)*7)*k),('#2f86a8','#e9a732','#d9774a','#4f8a6a','#dfe4e6')[q%5],edge=.4) for q in range(8)]; s.area(box(X0-78*k,Y0-42*k,22*k,28*k),'#fdf6ea',edge=.6); windows(s,X0-77*k,Y0-40*k,20*k,22*k,4,4,3,share=.4); ripples(s,v,Y0,Y0+6,('#fdf6ea',),4,1.4,X0-90*k,X0+100*k)
    E=[tuple(q) for q in curve(v([(164,hz+6),(232,hz+42),(200,hz+98),(130,hz+190),(60,v.g+30)],[(600,hz+6),(850,hz+30),(710,hz+76),(540,hz+130),(420,v.g+30)]),10)]; s.line(E,v(9,14),'#6a5f70'); s.strokes([([(a-4+r.uniform(-5,5),b),(a+r.uniform(-2,6),b+3)],3,r.choice(('#b9a89c','#8f8898','#d9c8b4')),.7) for a,b in E for _ in range(3)]); s.area(ribbon([(a+v(18,40),b) for a,b in E],v(6,12),v(44,90)),'#c4b4b0',along=80)
    for x,y,h in v(((330,hz+6,120),(372,hz+16,150),(300,hz,84)),((1130,hz+6,130),(1230,hz+14,170),(1340,hz+20,190),(1060,hz,90))): bare(s,v,[(x,y,h)])
    X,Y,k=v((268,hz+52,1.18),(980,hz+48,1.42)); f=lambda L,c,**q:P(s,L,X,Y,k,c,**q); f([(-26,0),(-26,34),(26,34),(26,0)],'#b5482f',edge=.7); f([(12,0),(12,34),(26,34),(26,0)],'#e08a56'); f([(-29,34),(-29,38),(29,38),(29,34)],'#f3e2c4',edge=.5); f([(-29,0),(-29,4),(29,4),(29,0)],'#d9c4a8'); [f([(a,6),(a,20),(a+3.4,24),(a+6.8,20),(a+6.8,6)],'#33304a',edge=.8,edge_colour='#f3e2c4') for a in(-20,-3,13)]; [LN(s,[(-28+i*7,38),(-28+i*7,43)],X,Y,k,1.2,'#f3e2c4') for i in range(9)]; LN(s,[(-29,43),(29,43)],X,Y,k,1.3,'#f3e2c4')
    f([(-11,38),(-9,90),(9,90),(11,38)],'#b5482f',along=88,edge=.7); f([(3,38),(3,90),(9,90),(11,38)],'#ea9a62',along=88); [LN(s,[(-10.6+i*.3,48+i*10),(10.6-i*.3,48+i*10)],X,Y,k,.8,'#7a3030') for i in range(4)]; f([(-13,90),(-13,95),(13,95),(13,90)],'#f3e2c4',edge=.5); f([(-7,95),(-7,107),(7,107),(7,95)],'#ffe08a',edge=.8); [LN(s,[(a,95),(a,107)],X,Y,k,1,'#33405e') for a in(-3,1,5)]; f([(-8.5,107)]+[(-8.5*math.cos(t),107+13*math.sin(t)) for t in np.linspace(0,math.pi,12)],'#5fa58c',edge=.6); LN(s,[(0,120),(0,128)],X,Y,k,1.4,'#e9b64a'); LN(s,[(20,38),(20,150)],X,Y,k,1,'#fdf6ea')
    walker(s,v,*v((196,hz+128,42),(700,hz+106,52)),'walk','#23568f'); gulls(s,v,v(((60,320,10),(100,308,8)),((560,240,13),(620,226,10)))); stand(s,v,j); setts(s,v,v.g,('#b09a96','#8f8898','#c9ada0','#a08e90','#c48a70'),8,26)
def mill(s,v,j):
    hz=v(410,330); day(s,v,hz,'day',v((330,390),(1240,316)),251); flat_trees(s,-5,v.w+5,hz+4,v(26,30),5,'#8f5f4c',v(12,14)); s.area(box(-5,hz,v.w+10,v.g-hz+20),'#93973f',along=2); r=random.Random(5); bare(s,v,v(((30,hz+10,150),(360,hz+8,130),(330,hz+2,96)),((130,hz+10,190),(280,hz+6,150),(1290,hz+8,180),(1400,hz+12,210),(1180,hz+4,130))))
    s.area([(-5,v.g+10),(-5,hz+v(66,50)),(v(130,520),hz+v(46,36)),(v(262,880),hz+v(76,58)),(v(230,800),v.g+10)],lambda x,y:mix('#6f9cb8','#1c4678',np.clip((y-hz-50)/v(120,80),0,1)),along=0); X,Y,k=v((226,hz+70,1.14),(770,hz+62,1.5)); f=lambda L,c,**q:P(s,L,X,Y,k,c,**q)
    f([(-68,-4),(-60,24),(-8,92),(4,96),(-24,34),(-26,-4)],'#6a4c50',along=60,edge=.6); [LN(s,[(-62+i*9.5,22+i*12),(-28+i*5,34+i*10.4)],X,Y,k,.7,'#9a7470') for i in range(6)]                      # the black boarded mill, its white-edged gable
    f([(-26,-4),(-26,34),(4,96),(76,84),(98,36),(98,-4)],'#2f2d44',along=0,edge=.7); f([(4,96),(-4,90),(28,102),(70,92),(78,84)],'#5a4450',edge=.5); [LN(s,[(-24+max(0,(b-34)*.48),b),(97-max(0,(b-36)*.45),b)],X,Y,k,.7,'#5f6486') for b in range(40,86,5)]; [LN(s,[(a,-4),(a,34)],X,Y,k,.7,'#5f6486') for a in range(-20,98,6)]; LN(s,[(-28,32),(4,97)],X,Y,k,2.8,'#fdf6ea'); LN(s,[(76,85),(100,34)],X,Y,k,2.8,'#fdf6ea'); LN(s,[(-26,35),(98,36)],X,Y,k,1.4,'#8a8aa8')
    for a,b in((14,60),(54,58),(14,10),(54,10)): f([(a-1,b-1),(a-1,b+17),(a+13,b+17),(a+13,b-1)],'#fdf6ea',edge=.4); f([(a+1,b+1),(a+1,b+15),(a+11,b+15),(a+11,b+1)],'#ffd061' if b<30 else '#8fa9bc'); LN(s,[(a+6,b),(a+6,b+16)],X,Y,k,1.1,'#fdf6ea'); LN(s,[(a,b+8),(a+12,b+8)],X,Y,k,1.1,'#fdf6ea')
    cx,cy,R=X-56*k,Y-8*k,30*k; s.line([(cx+R*math.cos(t),cy+R*math.sin(t)) for t in np.linspace(0,6.3,40)],4*k,'#4a3440'); s.line([(cx+R*.78*math.cos(t),cy+R*.78*math.sin(t)) for t in np.linspace(0,6.3,40)],1.6*k,'#a87a5a'); [s.line([(cx,cy),(cx+R*math.cos(t),cy+R*math.sin(t))],2*k,'#8a5a44') for t in np.linspace(0,6.28,9)[:-1]]; [s.line([(cx+R*.86*math.cos(t),cy+R*.86*math.sin(t)),(cx+R*1.16*math.cos(t+.05),cy+R*1.16*math.sin(t+.05))],3*k,'#c98a5a') for t in np.linspace(0,6.28,19)[:-1]]                                                # the wheel
    s.area([(cx-R*1.2,cy+R*.6),(cx+R*1.1,cy+R*.6),(cx+R*1.4,cy+R*1.1),(cx-R*1.4,cy+R*1.1)],'#3f78a4',rough=.2); s.strokes([([(cx+r.uniform(-R,R*.9),cy+R*.6+r.uniform(-4,6)),(cx+r.uniform(-R*1.2,R),cy+R*.95+r.uniform(-4,10))],1.6,'#f0f6f4',.3) for _ in range(40)]); [s.line([(cx-R*1.6,cy+R*.15+q),(cx+R*1.5,cy+R*.1+q)],2.4*k,'#4a3440') for q in(0,9*k)]
    walker(s,v,*v((336,hz+104,42),(1080,hz+84,52)),'walk','#c9382a'); fringe(s,[(x,v.g+random.Random(x).uniform(-8,4),.9) for x in range(-5,v(240,800),7)],30,('#c98a42','#e9c47c','#8f9a44'),5,6); stand(s,v,j); setts(s,v,v.g,('#a8604c','#925046','#b8735a','#80484a'),8,36,'#4a3440'); [leaf_(s,v,r.uniform(0,v.w),r.uniform(v.g+8,v.h),r.uniform(6,11),r.uniform(0,360),r.choice(('#e0a23a','#c9682f','#d98a3a'))) for _ in range(v(40,60))]
def antwerp(s,v,j):
    hz=v(394,322); at_=v((80,380),(300,306)); day(s,v,hz,'eve',at_,261); r=random.Random(5); x=v(170,600)
    while x<v.w: w=r.uniform(14,26)*v(1,1.5); block(s,x,hz+4,w,r.uniform(14,36)*v(1,1.2),r.choice(('#c98a6a','#e6cba8','#a8584a','#d9b48a','#b5a0a4')),3,3,int(x),r.choice((None,'#6a4a5a'))); x+=w
    X,Y,k=v((300,hz+2,1.0),(1060,hz+2,1.25)); f=lambda L,c,**q:P(s,L,X,Y,k,c,**q); f([(-11,0),(-11,70),(11,70),(11,0)],'#b08a7c',edge=.5); f([(-8,70),(-8,94),(8,94),(8,70)],'#c9a08a',edge=.5); f([(-5,94),(-4,116),(0,142),(4,116),(5,94)],'#a87f7a',edge=.5); [f([(a,b),(a,b+c),(a+3,b+c+3),(a+6,b+c),(a+6,b)],'#4a3a50') for a,b,c in((-8,20,30),(2,20,30),(-6,74,12),(1,74,12))]; f([(11,0),(11,34),(24,46),(66,46),(78,30),(78,0)],'#8a6a70',edge=.5); f([(44,46),(48,58),(52,46)],'#5fa08a')         # Our Lady
    sea(s,v,hz+3,v.g+20,'#f6b890','#6f8aa8','#2a4a7a',5,at_[0]); s.area([(v(200,760),v.g+30),(v(262,900),hz+v(90,66)),(v(330,1140),hz+v(34,26)),(v.w+5,hz+14),(v.w+5,v.g+30)],'#8a9a44',along=60)
    for i in range(9): t=i/8; a=(lerp(v(334,1150),v(150,620),t**1.2),lerp(hz+v(34,26),v.g+8,t)); s.area([a,(a[0]+v(24,60)+t*v(60,200),a[1]-2),(a[0]+v(26,64)+t*v(62,206),a[1]+3+t*8),(a[0]-3-t*8,a[1]+4+t*10)],('#e6dccf','#b5a8a8')[i%2],edge=.6)
    s.area(ribbon(curve(v([(392,hz+20),(362,hz+50),(340,hz+110),(330,hz+230)],[(1420,hz+18),(1330,hz+40),(1250,hz+90),(1200,hz+180)]),8),v(4,8),v(60,130)),'#cdbcb0',along=80); bare(s,v,v(((372,hz+30,84),(386,hz+90,130)),((1390,hz+30,120),(1330,hz+70,150),(1420,hz+110,190)))); [walker(s,v,x,y,h,q,c) for x,y,h,q,c in v(((346,hz+88,34,'walk','#23568f'),(280,hz+128,38,'sit_look','#c9382a')),((1270,hz+70,42,'cycle','#23568f'),(960,hz+92,48,'sit_look','#c9382a'),(1190,hz+110,56,'walk_away','#e6a83a')))]
    X,Y=v((90,hz+36),(420,hz+34)); k=v(1,1.6); s.area([(X-60*k,Y-6*k),(X-54*k,Y),(X+52*k,Y),(X+62*k,Y-9*k)],'#2f5a4c',edge=.6); s.area(box(X-46*k,Y-10*k,74*k,5*k),'#c98a5a'); s.area(box(X+34*k,Y-18*k,15*k,11*k),'#fdf6ea',edge=.5); stand(s,v,j); slabs(s,v,v.g,('#b0a09c','#9a909a','#c4b2a8','#8a8494'),7,74,50,'#4a4660')
def kootwijk(s,v,j):
    hz=v(392,322); at_=v((320,376),(1160,308)); day(s,v,hz,'cold',at_,271); flat_trees(s,-5,v.w+5,hz+2,v(12,15),5,'#4f6250',v(9,11)); r=random.Random(5); s.area(box(-5,hz,v.w+10,v.g-hz+20),lambda x,y:mix('#f0d29a','#dcae70',np.clip((y-hz)/v(200,130),0,1)),along=2,length=30)
    for i,(pts,c) in enumerate(v((([(-5,430),(70,416),(150,426),(260,414),(395,424)],'#e6bf84'),([(120,486),(200,450),(260,438),(320,452),(395,470)],'#dcae6e'),([(-5,520),(90,500),(190,524),(300,506),(395,526)],'#d6a566')),(([(-5,350),(260,338),(560,348),(900,336),(1445,346)],'#e6bf84'),([(480,398),(700,366),(900,350),(1100,362),(1445,384)],'#dcae6e'),([(-5,420),(360,404),(700,424),(1080,404),(1445,420)],'#d6a566')))): T_=[tuple(q) for q in curve(pts,10)]; s.area(T_+[(T_[-1][0],v.g+20),(T_[0][0],v.g+20)],c,along=-8,length=28); s.area([(a,b+1) for a,b in T_]+[(a,b+v(9,11)+5*math.sin(a/23)) for a,b in T_[::-1]],'#fdecc0',rough=.3,strength=.85); s.strokes([([(x,b),(x+w*.5,b-3),(x+w,b)],1.2,'#b98a52',.2) for x,b,w in [(r.uniform(T_[0][0],v.w),r.uniform(pts[0][1]+16,v.g),r.uniform(14,50)) for _ in range(v(40,130))]])
    def pine(x,y,h,sd):
        q=random.Random(sd); lean=q.uniform(-.12,.2)*h; s.line(curve([(x,y),(x+lean*.2,y-h*.35),(x+lean,y-h*.72)],6),h*.055+.6,'#a8593c',end=.6); s.area([(x-2,y),(x+3,y+1),(x-v.sun*h*1.2,y+h*.18),(x-v.sun*h*1.3,y+h*.13)],SH,strength=.4,over=True)
        for i in range(9): a=q.uniform(0,6.28); d=q.uniform(.05,.30)*h; X=x+lean+d*math.cos(a)*1.25; Y=y-h*.78+d*.5*math.sin(a); w=h*q.uniform(.12,.2); s.line([(x+lean*.8,y-h*.62),(X,Y)],h*.014+.5,'#8a4a38'); s.area(curve([(X-w,Y+w*.2),(X-w*.7,Y-w*.45),(X,Y-w*.62),(X+w*.8,Y-w*.4),(X+w,Y+w*.18),(X,Y+w*.3),(X-w,Y+w*.2)],5),q.choice(('#2f5a4a','#3f6e50','#28503f')),rough=.5,along=60); s.strokes([([(X+u*w,Y-.1*w),(X+u*w+q.uniform(-3,5),Y-w*q.uniform(.3,.7))],1.1,q.choice(('#7fa060','#4f8a5a')),.3) for u in np.linspace(-.8,.8,9)])
    for i,p in enumerate(v(((262,440,96),(40,424,44),(350,468,124),(88,420,30)),((880,352,120),(180,342,56),(1240,372,170),(320,340,40),(1050,360,84),(620,348,46)))): pine(*p,i)
    fringe(s,[(r.uniform(*v((180,390),(600,1440))),r.uniform(*v((460,500),(372,408))),.7) for _ in range(v(40,120))],20,('#8a5a6a','#c98a42','#e6cf7a','#6f4a5a'),4,8); [walker(s,v,x,y,h,q,c) for x,y,h,q,c in v(((196,452,28,'walk','#c9382a'),(212,447,28,'walk','#23568f')),((700,368,34,'walk','#c9382a'),(726,363,34,'walk','#23568f'),(752,360,34,'walk','#e6a83a')))]; stand(s,v,j,True); sandy(s,v,v.g-v(8,5),lambda x:4*math.sin(x/47),('#ecc88a','#d6a566','#fdeec4','#b98a52'),7,.12)
def vejle(s,v,j):
    """the shore only: nothing is built here yet"""
    hz=v(400,326); at_=v((210,384),(720,312)); day(s,v,hz,'dawn',at_,281); s.line([(x,hz-v(9,11)-v(4,5)*math.sin(math.pi*x/v.w)) for x in np.linspace(v(110,440),v(300,1010),20)],2,'#6f7898'); [s.line([(x,hz-v(12,14)),(x,hz)],1.1,'#6f7898') for x in np.linspace(v(118,460),v(292,990),v(11,20))]                  # the motorway bridge, far out
    r=random.Random(4)
    for d,x0,x1 in((-1,-5,v(150,560)),(1,v(256,900),v.w+5)):
        for q,(c,h) in enumerate((('#8a7a9c',v(26,34)),('#7a5a5c',v(48,62)),('#5a4a50',v(66,84)))): e=(x1-x0)*(1-.22*q); a0,a1=(x0,x0+e) if d<0 else (x1-e,x1); T_=[(x,hz+3+q*3-h*(((a1-x) if d<0 else (x-a0))/e)**.55*(1+.07*math.sin(x/17+q))) for x in np.linspace(a0,a1,30)]; s.area(T_+[(a1,hz+5+q*3),(a0,hz+5+q*3)],c,along=88,rough=.3); s.strokes([([(x,y+1),(x+r.uniform(-2,2),y-r.uniform(3,8))],1.1,r.choice(('#c98a6a','#4a3a48','#a8705a')),.3) for x,y in T_ for _ in range(4)])
    sea(s,v,hz+4,v.g+20,'#fbb878','#6a9cc0','#1f4d84',5,at_[0]); sun_(s,*at_); y1=v.g
    [s.line([(x,y),(x+r.uniform(-1,1),y-h)],2.6,'#4a3a48') for x,y,h in v(((250,hz+96,20),(268,hz+100,16),(290,hz+104,22),(314,hz+109,15)),((860,hz+70,24),(890,hz+73,18),(925,hz+76,26),(964,hz+80,17),(1010,hz+84,22)))]; fringe(s,[(r.uniform(*v((250,392),(900,1440))),v.g-r.uniform(0,v(30,26)),1.3) for _ in range(v(60,190))],56,('#c98a42','#e9c47c','#a9742f','#f3dc9a',FROST),5,7); [goose(s,x,y,a,-1) for x,y,a in v(((196,hz+72,6),(214,hz+76,6)),((520,hz+52,9),(552,hz+56,9),(600,hz+54,9)))]
    stand(s,v,j); ed=lambda x:6*math.sin(x/31)+4*math.sin(x/13); shingle(s,v,v.g,ed,'#b99a78',5)
def warnemuende(s,v,j):
    hz=v(400,326); day(s,v,hz,'cold',v((60,386),(240,312)),291); sea(s,v,hz,v.g+20,'#dcebe6','#5aa0c8','#1c5690',5); x0=v(20,80); s.line([(x0,hz+3),(v(250,860),hz+6)],4,'#7a7484')
    for x,c in v(((24,'#3f9a62'),(70,'#d23c2c')),((90,'#3f9a62'),(260,'#d23c2c'))): h=v(26,34); s.area([(x-3.4,hz+4),(x-2.6,hz+4-h),(x+2.6,hz+4-h),(x+3.4,hz+4)],c,edge=.6); s.area(box(x-3.5,hz+4-h*.62,7,h*.2),'#fdf6ea'); s.area(oval(x,hz+2-h,2.8),'#ffe08a')
    X,Y,k=v((130,hz+18,1.0),(470,hz+18,1.6)); s.area([(X-60*k,Y-12*k),(X-52*k,Y),(X+50*k,Y),(X+62*k,Y-15*k)],'#fdf6ea',edge=.6); s.area(box(X-54*k,Y-5*k,104*k,5*k),'#2a62b0'); s.area(box(X-50*k,Y-28*k,82*k,16*k),'#fdf6ea',edge=.5); windows(s,X-48*k,Y-26*k,78*k,12*k,13,2,3,share=.4); s.area(box(X-28*k,Y-40*k,14*k,12*k),'#2a62b0')
    s.area([(v(190,700),hz+v(40,28)),(v.w+5,hz-2),(v.w+5,v.g+30),(v(-5,-5),v.g+30),(v(70,240),v.g-10),(v(190,700),hz+v(80,56))],'#e9d3a6',along=4); s.line(curve(v([(-5,v.g+4),(70,v.g-14),(180,hz+90),(196,hz+42)],[(-5,v.g+4),(240,v.g-14),(660,hz+66),(712,hz+30)]),8),v(6,8),'#fdf6ea')
    X,Y,k=v((318,hz+16,1.18),(1120,hz+16,1.42)); f=lambda L,c,**q:P(s,L,X,Y,k,c,**q)                                                                                  # the old lighthouse and the Teepott's three curved shells
    f([(-11,0),(-8,96),(8,96),(11,0)],'#fbf6ec',along=88,edge=.7); f([(3,0),(2.4,96),(8,96),(11,0)],'#e9c9a0',along=88); [LN(s,[(-10.6+b*.027,b),(10.6-b*.027,b)],X,Y,k,.7,'#a8a4ac') for b in range(8,94,7)]; [f([(-13+i*.6,b),(-13+i*.6,b+4),(13-i*.6,b+4),(13-i*.6,b)],'#33405e') for i,b in enumerate((52,95))]; f([(-6,99),(-6,111),(6,111),(6,99)],'#ffe08a',edge=.8); f([(-7.5,111),(-4,119),(4,119),(7.5,111)],'#3f7a6a',edge=.6); [f([(-3,b),(-3,b+7),(3,b+7),(3,b)],'#4a5a78') for b in(24,66)]
    f([(-92,0),(-92,20),(-20,20),(-20,0)],'#8fc0d0',edge=.5); [LN(s,[(-92+i*8,0),(-92+i*8,20)],X,Y,k,1,'#fdf6ea') for i in range(10)]; [f([(a,20),(a+16,32),(a+34,21),(a+34,25),(a+16,37),(a,24)],'#e6dccb',edge=.6) for a in(-104,-76,-48)]
    r=random.Random(3); fringe(s,[(r.uniform(*v((330,392),(1000,1440))),hz+r.uniform(*v((40,80),(34,60))),.9) for _ in range(v(40,150))],22,('#c9b25a','#e6cf7a','#8fa04a'),5,7); [walker(s,v,x,y,h,q,c) for x,y,h,q,c in v(((236,hz+96,36,'walk','#c9382a'),(300,hz+124,42,'stroll','#23568f')),((820,hz+66,42,'walk','#c9382a'),(1000,hz+92,50,'stroll','#23568f'),(1290,hz+84,46,'walk_away','#e6a83a')))]; gulls(s,v,v(((70,330,10),(104,318,8),(210,340,9)),((620,240,13),(680,226,10),(860,260,12))))
    stand(s,v,j); sandy(s,v,v.g-v(8,6),lambda x:4*math.sin(x/37),('#ecd6ac','#d6b88c','#fdf0d0','#bd9a74'),9,.3)
def bosbaan(s,v,j):
    """the straight rowing water between the planted woods"""
    hz=v(396,326); at_=v((200,382),(640,312)); day(s,v,hz,'eve',at_,301); r=random.Random(6); V_=v(200,640); s.area(box(-5,hz,v.w+10,v.g-hz+20),'#87964a',along=2); L_=lambda t:lerp(V_-4,v(-40,-160),t**1.15); R_=lambda t:lerp(V_+6,v(350,1080),t**1.15); Yt=lambda t:hz+3+(v.g+16-hz)*t
    s.area([(L_(t),Yt(t)) for t in np.linspace(0,1,20)]+[(R_(t),Yt(t)) for t in np.linspace(1,0,20)],lambda x,y:mix(mix('#ffbf90','#7a9cc8',np.clip((y-hz)/v(70,46),0,1)),'#1f4880',np.clip((y-hz-50)/v(130,90),0,1)),along=0,length=30)
    for t in np.linspace(.05,.9,v(9,12)): [s.area(oval(lerp(L_(t),R_(t),u),Yt(t),.7+2.4*t,.6+1.8*t),c) for u,c in((.25,'#d9482f'),(.5,'#fdf6ea'),(.75,'#d9482f'))]
    for sd in(-1,1):
        for t in sorted([r.random()**1.5*.95 for _ in range(v(17,34))]): e=L_(t)-8-t*v(20,90)*r.random() if sd<0 else R_(t)+8+r.random()*v(30,300)*t**.8; h=v(34,40)+t*v(190,200)*r.uniform(.8,1.1); q=random.Random(int(e)); limb(s,e,Yt(t)+2,-math.pi/2+q.uniform(-.1,.1),h*.6,1+h*.035,q.choice(('#5a4048','#6a4a48','#4a3a4a')),q) if t>.16 else flat_trees(s,e-6,e+7,Yt(t)+1,v(22,26),int(e)+1000,'#8a5a50',8)
    fringe(s,[(R_(t)+2,Yt(t)+1,.2+.8*t) for t in np.linspace(.02,.95,v(50,90))]+[(L_(t)-2,Yt(t)+1,.2+.7*t) for t in np.linspace(.02,.6,40)],22,('#c98a42','#e9c47c','#a9742f'),4,6); y=hz+v(92,66); x=v(196,640); k=v(1,1.6)
    s.line([(x-52*k,y),(x+52*k,y-3*k)],3*k,'#e9a732'); [s.person(figure('sit_look',x=x+(d-1)*24*k,y=y+3*k,h=25*k,clothes={'coat':c,'trousers':'#2c3a58','beanie':'#f0e2c4'},things=False,light=(1,-.3))) for d,c in((0,'#c9382a'),(1,'#23568f'),(2,'#c9382a'))]; [s.line([(x+(d-1)*24*k,y-9*k),(x+(d-1)*24*k+(20 if d%2 else -20)*k,y+9*k)],1.5,'#fdf6ea') for d in range(3)]
    walker(s,v,*v((352,hz+142,44),(1130,hz+104,52)),'cycle','#e6a83a'); stand(s,v,j); ED=lambda x:6*math.sin(x/47)+4*math.sin(x/17); turf(s,v,v.g+2,ED,('#7a8a3e','#a88a42'),v.cols[:7],5,.25); [leaf_(s,v,r.uniform(0,v.w),r.uniform(v.g+10,v.h),r.uniform(6,11),r.uniform(0,360),r.choice(('#e0a23a','#c9682f','#d98a3a'))) for _ in range(v(36,50))]
def bergen(s,v,j):
    """over the water of Vaagen: Bryggen's gables, the wooden town climbing, Floeyfjellet with its line up through the firs"""
    Y=v(470,374); day(s,v,Y-40,'eve',v((30,410),(120,330)),31); r=random.Random(4); X=lambda a:v(a,a*3.15+110); D=v(1,.80); m=lambda a,b:(X(a),Y-b*D); T_=[(-60,96),(0,120),(50,150),(96,176),(140,196),(180,204),(224,200),(262,186),(300,176),(350,160),(400,150),(460,130)]
    s.area([m(-60,70),m(-20,140),m(30,170),m(80,150),m(160,120),m(160,0),m(-60,0)],'#8fa6cc',along=20); s.area([m(*p) for p in curve([(-60,100),(-20,140),(30,170),(80,152),(120,130)],6)]+[m(100,120),m(40,150),m(-20,116)],'#e6eef4',rough=.3); hill=[m(*p) for p in curve(T_,8)]; s.area(hill+[m(460,0),m(-60,0)],'#5f82b4',along=24,length=26); top=lambda a:np.interp(a,[p[0] for p in T_],[p[1] for p in T_])
    F=[]
    for i in range(v(330,900)):
        a=r.uniform(-40,420); b=top(a)*(1-r.random()**1.35*.52)
        if abs(a-(196+(b-60)*.16))<v(6,2.6) or (b>top(a)*.93 and 176<a<214): continue
        F.append((-b,a,b))
    for _,a,b in sorted(F): x,y=m(a,b); h=r.uniform(9,17)*v(1,1.25)*(1.25-b/300); s.area([(x-h*.26,y+h*.3),(x,y-h*.8),(x+h*.26,y+h*.3)],r.choice(('#26476a','#2f5a6a','#2a4a5f','#38686f')),rough=.25); s.line([(x-h*.16,y-h*.02),(x+1,y-h*.62)],1.1,'#dce8f2',end=.4)
    p0,p1=(192,40),(219,199); q=lambda t,d=0:m(lerp(p0[0],p1[0],t)+d,lerp(p0[1],p1[1],t)); s.area([q(0,-6),q(1,-3),q(1,4),q(0,6)],'#dbe7f1',rough=.2); s.strokes([([q(t,-3.4+1.4*t),q(t,3.4-1.4*t)],1.7,'#7a5a54',.9) for t in np.linspace(0,1,v(34,34))]); [s.line([q(0,d*2.4),q(1,d*1.2)],1.4,'#33304a',smooth=False) for d in(-1,1)]; s.line([q(0),q(1)],.7,'#c9a06a',smooth=False)               # sleepers, rails, the cable
    x,y=q(.47); k=v(1.0,1.3); s.area([(x-6*k,y+11*k),(x-4*k,y-11*k),(x+8*k,y-11*k),(x+6.4*k,y+11*k)],'#d23c2c',edge=.9); [s.area([(x+(-4.4+i*.4)*k,y+(6-i*6)*k),(x+(-4+i*.4)*k,y+(2-i*6)*k),(x+(5.6+i*.5)*k,y+(2-i*6)*k),(x+(5.2+i*.5)*k,y+(6-i*6)*k)],'#ffd061',edge=.5) for i in range(3)]; s.area([(x-4*k,y-11*k),(x-3*k,y-13.4*k),(x+7.4*k,y-13.4*k),(x+8*k,y-11*k)],'#eef4f8')
    x,y=q(1.0); k=v(1,1.5); s.area(box(x-15*k,y-15*k,32*k,16*k),'#f3e2c0',edge=.7); s.area([(x-19*k,y-14*k),(x+1*k,y-26*k),(x+21*k,y-14*k)],'#eef4f8',edge=.7); [s.area(box(x+(-11+i*8)*k,y-10*k,5*k,6*k),'#ffd061',edge=.4) for i in range(3)]; s.line([(x+22*k,y),(x+22*k,y-30*k)],1.2,'#fdf6ea'); s.area([(x+22*k,y-30*k),(x+33*k,y-27.5*k),(x+22*k,y-25*k)],'#c9382a')
    H=[]
    for i in range(6000):                                                                                                                                                 # houses in rows along the slope, bigger the lower
        if len(H)>v(120,300): break
        b=30+r.random()**1.5*86; a=r.uniform(-30,410); b=round(b/11)*11+4*math.sin(a/40); sz=lerp(13,7.5,(b-30)/86)*v(1,1.45); x,y=m(a,b)
        if abs(a-(192+(b-40)*.17))<v(9,4) or any(abs(x-o[0])<(sz+o[2])*.78 and abs(y-o[1])<sz*.62 for o in H): continue
        H.append((x,y,sz))
    for x,y,z in sorted(H,key=lambda o:o[1]):
        c=r.choice(('#fdf6ea','#f3e2c0','#fdf6ea','#e9b14e','#c84a34','#d9824c','#a9c0cc','#f6efe0')); h=z*r.uniform(.75,1.1); f_=r.random()<.55
        if f_: s.area([(x-z*.5,y),(x-z*.5,y-h),(x,y-h-z*.5),(x+z*.5,y-h),(x+z*.5,y)],c,edge=.4); s.line([(x-z*.62,y-h+z*.08),(x,y-h-z*.54),(x+z*.62,y-h+z*.08)],z*.17,'#f0f5f8',smooth=False)
        else: s.area(box(x-z*.65,y-h,z*1.3,h),c,edge=.4); s.area([(x-z*.72,y-h),(x-z*.5,y-h-z*.42),(x+z*.5,y-h-z*.42),(x+z*.72,y-h)],'#e3edf4',edge=.4)
        for u in(-.3,.1): s.area(box(x+u*z,y-h*.72,z*.2,h*.32),'#ffcf5a' if r.random()<.5 else '#33456a')
    X0,Y0=m(262,34); P(s,[(-9,0),(-9,34),(9,34),(9,0)],X0,Y0,v(.9,1.3),'#a89a98',edge=.5); P(s,[(-10,34),(0,56),(10,34)],X0,Y0,v(.9,1.3),'#5a6a88',edge=.5)
    x=v(-12,-20); i=0; C=('#c8402c','#eab14b','#a93428','#fdf6ea','#fdf6ea','#c8402c','#dd7a42','#a93428','#eab14b','#c8402c','#f3e2c0')                                                                     # Bryggen
    while x<v.w:
        w=v((29,27,31,25,26,30,28)[i%7],(50,46,54,44,46,52,48)[i%7]); h=v((40,37,43,40,41,44,38)[i%7],(50,46,54,50,52,55,48)[i%7]); c=C[i%11]; s.area([(x,Y),(x,Y-h),(x+w*.5,Y-h-w*.78),(x+w,Y-h),(x+w,Y)],c,along=0,edge=.8); s.line([(x-1.5,Y-h+2),(x+w*.5,Y-h-w*.82),(x+w+1.5,Y-h+2)],v(3.2,5),'#eef4f8',smooth=False); wc='#fdf6ea' if c!='#fdf6ea' else '#7a5a54'
        for b in(.26,.52,.80):
            for a in(.15,.42,.69): s.area(box(x+w*a,Y-h*b-h*.10,w*.17,h*.16),'#ffcf5a' if r.random()<.5 else '#33456a',edge=.7,edge_colour=wc)
        s.area(box(x+w*.40,Y-h-w*.36,w*.2,w*.24),'#33405e',edge=.7,edge_colour=wc); s.area(box(x+w*.36,Y-h*.17,w*.28,h*.17),'#4a2a34'); x+=w; i+=1
    s.area(box(-5,Y-1,v.w+10,9),'#6a5a60',edge=.6); s.line([(-5,Y-1),(v.w+5,Y-1)],2,'#eef4f8'); s.area(box(-5,Y+8,v.w+10,v.g-Y+20),'#2f649c'); s.mirror(Y+8,v.g+20,tint='#3f78ac',still=.72); s.area(box(-5,Y+v(70,48),v.w+10,v.g),'#173a6e',soft=18,strength=.75,over=True); ripples(s,v,Y+12,v.g,('#ffcf9a','#8fbcd8','#24507f'),4,.7)
    [boat(s,x_,y_,w_) for x_,y_,w_ in v(((250,Y+26,40),(66,Y+22,32)),((560,Y+30,66),(860,Y+26,56),(1130,Y+34,72)))]; stand(s,v,j); snowy(s,v,v.g-6,lambda x:5*math.sin(x/70)+3*math.sin(x/23),('#cfe0f0','#a9c6e4','#7fa6d2','#f6ede4'),3)
T1=('#8fae4c','#5c7f38','#c9a850','#4a6436','#d8c06a','#7a9a44','#a9743a',FROST); T2=('#a8b04a','#7a7f38','#e6c05a','#8a7a34','#d9a850','#6f8a3c','#c98a3a',FROST)
ALL={ # who draws it, light from (1 right, -1 left), 1 = dark letters on the ground, ground, colours of what comes over the edges
'marsk':(A.marsk,1,0,'turf',T1),'blau-gruen-partner':(A.blockland,1,0,'boards',None),'stadt-luebeck-gruenflaechen':(A.brodten,-1,1,'sand',('#d9a878','#c68f66')),'kystnaer':(bergen,-1,1,'snow',None),'fjord-falk':(A.aarhus,1,1,'deck',None),'bygd':(A.ladestien,-1,0,'stones',None),
'groenn-by':(oslo,-1,1,'slabs',None),'studio-weide':(hamburg,1,0,'slabs',None),'alster-plan':(lambda s,v,j:hamburg(s,v,j,True),-1,0,'slabs',None),'polder-office':(benthem,1,0,'setts',None),'nordhavn-studio':(lambda s,v,j:amager(s,v,j,0),-1,1,'sand',('#e0b482','#c99a68')),'kante-landskab':(lambda s,v,j:amager(s,v,j,1),1,0,'boards',None),'fold':(lambda s,v,j:amager(s,v,j,2),-1,1,'sand',('#ecd4ac','#d6b48a')),
'broen':(malmo,-1,0,'boards',None),'atelier-loop':(tempelhof,-1,0,'tar',None),'ooststroom':(utrecht,1,0,'setts',None),'hav-hede':(fano,-1,1,'sand',('#e0b076','#c99258')),'gruen-hoch-drei':(wuemme,-1,0,'turf',T1),'municipality-of-ghent':(gent,1,0,'slabs',None),'parkwerk':(herrenhausen,-1,1,'gravel',('#e9d3a8','#d3b486')),'skov-studio':(odense,1,0,'setts',None),'tidewater-partners':(arthur,-1,0,'turf',T2),'lindholm-ko':(styrso,1,0,'rock',None),
'freie-flaeche':(cospuden,1,1,'sand',('#e3cba4','#cdaf86')),'waterlinie':(waal,-1,0,'turf',T2),'bolig-nord':(aalborg,-1,1,'slabs',None),'haus-der-gaerten':(sanssouci,-1,1,'gravel',('#ecd6ac','#d6b88a')),'stadtgruen-kiel':(holtenau,-1,0,'setts',None),'groenbedrijf-zuid':(mill,1,0,'setts',None),'rand':(antwerp,-1,0,'slabs',None),'tuin-tijd':(kootwijk,1,1,'sand',('#ecc88a','#d6a566')),'city-of-vejle':(vejle,1,0,'stones',None),'terra-nord':(warnemuende,-1,1,'sand',('#ecd6ac','#d6b88c')),'studio-mol':(bosbaan,1,0,'turf',T2)}
NEWS=None
RK=dict(talking=0,worth=1,sent=2,perhaps=3,no=4,over=5); ORDER=sorted(FACTS,key=lambda i:(RK[FACTS[i]['st']],FACTS[i].get('worth') or 0,FACTS[i]['deadline']))
def arrange():
    o={}; last=None
    for i in ORDER:
        a=arrangement(FACTS[i])
        if a==last: a=next(b for b in((4,0) if a==4 else (0,1,4) if a in(0,2,3) else (4,0)) if b!=last and not(b==1 and kind_of(FACTS[i])=='pad' and False))
        o[i]=a; last=a
    return o
ARR=arrange()
