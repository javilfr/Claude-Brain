# the table as it is seen from your seat, on a phone
YD=.70; LOW=.152; E=(0,YD,.60,YD+LOW)   # the edge of the cloth: an ellipse, your seat at its lowest point
def yy(py): return at(195,py)[1]
d_=lambda py: yy(py)+LOW       # how far from the rail, at the middle
PB=.46                         # the print bends less than the rail
cloth.print_(dict(box=(-.42,-.18,.42,.86),k=6000,ground=0xff0b6a58,gold=0xffebb93f,cream=0xfffbeec6,dark=0xff063e35,bandcol=0xff0b4a63,centre=(0,PB-LOW),a=.60,b=PB,rail=E,tall=1.35,
  border=((.010,.0014),(.0140,.0006)),band=(d_(370),d_(345)),
  arcs=(('INSURANCE PAYS 2 TO 1','Gloock-Regular',.0205,d_(364),0xffebb93f,.0028,1,None),
        ('DEALER MUST DRAW TO 16 AND STAND ON ALL 17s','YoungSerif-Regular',.0112,d_(338),0xfffbeec6,.0008,1,None),
        ('BLACKJACK PAYS 3 TO 2','Chonburi-Regular',.0208,d_(321.5),0xffebb93f,.0010,1,0xff063e35)),
  marks=(),name=dict(x=0,y=yy(294),size=.0315),
  line=dict(text=('Sixteen against a king.','What does the book say?'),x=0,y=yy(405),lead=.0345,size=.0232),
  boxes=((*at(195,618),0,.050,.050,True),)),'phone')
tablecloth(E,(-.42,-.18,.42,.86),'phone',YD+.02)
rail(E,wid=.07,hi=.024)
A=lambda px,py: at(px,py)
c=card('10s',seed=1,s=1.06); place(c,*A(181,513),.0012,rz=4,s=1.06); c=card('6h',seed=2); place(c,*A(233,504),.0024,rz=-5,s=1.06)
c=card('back',seed=3); c.data.materials[0]=M('card_back'); place(c,*A(156,232),.0012,rz=3,s=1.36); c=card('Kd',seed=4); place(c,*A(232,234),.0016,rz=-2,s=1.36)
stack(['red','red','blue','red'],*A(195,620),seed=3)
for i,(wd) in enumerate(art.MOVES):
    px=195+(i-2)*74; o=plaque(wd); place(o,*A(px,722-3.0*(i-2)**2),.0002,rz=(i-2)*4.2)
T=tray([[('red',38)],[('green',40)],[('black',36)],[('blue',41)],[('violet',22),('yellow',12)],[('red',33)]]); T.location=(*A(192,160),0); T.scale=(.92,)*3
H=holder(); H.location=(*A(43,192),0); H.rotation_euler=(0,0,.12)
S=shoe(); S.location=(*A(346,196),0); S.rotation_euler=(0,0,math.radians(-12))
s=signstand(); s.location=(*A(56,278),0); s.rotation_euler=(0,0,math.radians(7)); s.scale=(.93,)*3
b=book(); b.location=(*A(57,606),0); b.rotation_euler=(0,0,math.radians(8)); b.scale=(.60,)*3
d=dayblock(); d.location=(*A(337,622),0); d.rotation_euler=(0,0,math.radians(-7)); d.scale=(.74,)*3
g=tumbler(); gx,gy=at(334,838,.024); g.location=(gx,gy,.0245); g.scale=(.60,)*3
for q in cupholder(.0225): q.location=(gx,gy,.0238)
DRESS='arms' not in SKIP
o1,x1=arm('hand_you','think','R','male',A(368,564),164,pitch=-6,z=.012,s=.74,tone='a')
o2,x2=arm('hand_dl','rest','R','male',A(76,162),-70,pitch=10,s=.88,tone='b')
o3,x3=arm('hand_dr','rest','L','male',A(306,160),-112,pitch=10,s=.88,tone='b')
o4,x4=arm('hand_nb','loose','L','female',A(79,522),4,pitch=5,s=.62,tone='c')
if DRESS:
    sh=[M('shirt',col='#f6f1e6',rough=.8,sheen=.2)]
    sleeve('sl_dl',x2,sh,start=.030,beyond=[((-.235,YD+.17,.15),.052),((-.205,YD+.20,.30),.062)],seed=1)
    sleeve('sl_dr',x3,sh,start=.030,beyond=[((.235,YD+.17,.15),.052),((.205,YD+.20,.30),.062)],seed=2)
    sleeve('sl_nb',x4,[knit()],start=.0,seed=3)
    sleeve('sl_you',x1,[knit('denim','#3a6fae','#234c80',34)],start=.03,seed=4)
    settle(46,[o1,o2,o3,o4])
torso((0,YD+.20,0),w=.33)
room(); stool(-.55,1.75,rz=200); stool(.62,1.9,rz=170)
LIGHTS=[('lamp',(-.42,.12,.95),(.03,.16,0),.24,21,'#ffe6c4'),('fill',(.9,-.5,1.0),(0,.2,0),1.2,13,'#bcd2ff'),('front',(.25,-.75,.75),(0,YD,.08),.7,7,'#ffe9cf'),('room',(-.8,2.6,1.2),(0,1.9,-.6),.8,30,'#ffc98a')]
WORLD=('#5a6a86',.25)
