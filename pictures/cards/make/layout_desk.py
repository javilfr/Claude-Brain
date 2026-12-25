# the same evening, sitting back: the whole half-round, the room behind it, your seat a little left of the middle
YD=.78; LOW=.205; E=(0,YD,.99,YD+LOW)
A=lambda px,py: at(px,py)
def yy(py): return at(720,py)[1]
d_=lambda py: yy(py)+LOW
PB=.60; Pa=.86
def seat(x,off=.115):
    y=YD-(YD+LOW-off)*math.sqrt(1-(x/(E[2]-off))**2); return x,y,math.degrees(math.atan(((YD+LOW-off)*x/(E[2]-off)**2)/math.sqrt(1-(x/(E[2]-off))**2)))
others=[seat(x) for x in (-.80,-.665,.60,.79)]
bx=A(476,731)
cloth.print_(dict(box=(-1.0,-.23,1.0,.92),k=3800,ground=0xff0b6a58,gold=0xffebb93f,cream=0xfffbeec6,dark=0xff063e35,bandcol=0xff0b4a63,centre=(0,PB-LOW),a=Pa,b=PB,rail=E,tall=1.42,
  border=((.012,.0022),(.0185,.0009)),band=(d_(503),d_(468)),
  arcs=(('INSURANCE PAYS 2 TO 1','Gloock-Regular',.0360,d_(494),0xffebb93f,.0060,1,None),
        ('DEALER MUST DRAW TO 16 AND STAND ON ALL 17s','YoungSerif-Regular',.0205,d_(458),0xfffbeec6,.0020,1,None),
        ('BLACKJACK PAYS 3 TO 2','Chonburi-Regular',.0400,d_(436),0xffebb93f,.0030,1,0xff063e35)),
  marks=(),name=dict(x=0,y=yy(396),size=.058),
  line=dict(text=('Sixteen against a king. What does the book say?',),x=0,y=yy(551),lead=.05,size=.0350),
  boxes=((*bx,0,.070,.070,True),)+tuple((x,y,a,.062,.066,False) for x,y,a in others)),'desk')
tablecloth(E,(-1.0,-.23,1.0,.92),'desk',YD+.02)
rail(E,wid=.085,hi=.028,n=900)
c=card('10s',seed=1); place(c,*A(424,634),.0012,rz=5,s=1.32); c=card('6h',seed=2); place(c,*A(490,628),.0024,rz=-5,s=1.32)
c=card('back',seed=3); c.data.materials[0]=M('card_back'); place(c,*A(662,322),.0012,rz=3,s=1.62); c=card('Kd',seed=4); place(c,*A(776,324),.0016,rz=-2,s=1.62)
stack(['red','red','blue','red'],*bx,seed=3,s=1.25)
for i,(wd) in enumerate(art.MOVES):
    px=814+i*103; o=plaque(wd); place(o,*A(px,694-[0,8,27,57,100][i]),.0002,rz=4+i*6.5,s=1.72)
T=tray([[('red',38)],[('green',40)],[('black',36)],[('blue',41)],[('violet',22),('yellow',12)],[('green',34)],[('black',30)],[('red',33)]]); T.location=(*A(720,226),0); T.scale=(1.12,)*3
H=holder(); H.location=(*A(478,262),0); H.rotation_euler=(0,0,.16); H.scale=(1.2,)*3
S=shoe(); S.location=(*A(1010,262),0); S.rotation_euler=(0,0,math.radians(-22)); S.scale=(1.25,)*3
s=signstand(); s.location=(*A(322,342),0); s.rotation_euler=(0,0,math.radians(10)); s.scale=(1.55,)*3
b=book(); b.location=(*A(272,618),0); b.rotation_euler=(0,0,math.radians(-14)); b.scale=(.95,)*3
d=dayblock(); d.location=(*A(132,532),0); d.rotation_euler=(0,0,math.radians(-12)); d.scale=(1.15,)*3
g=tumbler(); gx,gy=at(1368,596,.028); g.location=(gx,gy,.028); g.scale=(1.0,)*3
for q in cupholder(.037): q.location=(gx,gy,.0275)
o1,x1=arm('hand_you','think','R','male',(A(632,718)[0],A(632,718)[1]),112,pitch=-8,z=.016,s=.98,tone='a')
o2,x2=arm('hand_dl','rest','R','male',A(554,238),-66,pitch=10,s=1.05,tone='b')
o3,x3=arm('hand_dr','rest','L','male',A(888,238),-114,pitch=10,s=1.05,tone='b')
o4,x4=arm('hand_nb','loose','L','female',A(176,420),10,pitch=4,s=.95,tone='c')
sh=[M('shirt',col='#f6f1e6',rough=.8,sheen=.2)]
sleeve('sl_dl',x2,sh,start=.030,beyond=[((-.285,YD+.19,.18),.062),((-.245,YD+.23,.36),.074)],seed=1)
sleeve('sl_dr',x3,sh,start=.030,beyond=[((.285,YD+.19,.18),.062),((.245,YD+.23,.36),.074)],seed=2)
sleeve('sl_nb',x4,[knit()],start=.0,seed=3)
sleeve('sl_you',x1,[knit('denim','#3a6fae','#234c80',34)],start=.03,beyond=[((x1[-1][0]*2.3-x1[-6][0]*1.3).tolist(),.055),((x1[-1][0]*3.6-x1[-6][0]*2.6).tolist(),.062)],seed=4,crush=1.30)
settle(46,[o1,o2,o3,o4])
torso((0,YD+.23,0),w=.39,h=.60)
room(); stool(-.80,2.0,rz=200); stool(-1.45,2.4,rz=160); stool(.72,2.2,rz=170); stool(1.5,2.0,rz=190)
LIGHTS=[('lamp',(-.60,.10,1.25),(.0,.20,0),.30,34,'#ffdcae'),('fill',(1.4,-.6,1.4),(0,.2,0),1.6,26,'#bcd2ff'),('front',(.45,-1.0,1.0),(0,YD,.1),1.0,14,'#ffe9cf'),('room',(-.8,3.0,1.6),(0,2.2,-.6),1.0,150,'#ffc98a')]
WORLD=('#5a6a86',.25)
