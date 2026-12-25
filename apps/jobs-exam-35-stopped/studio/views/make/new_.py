"""The page of a job that has no picture yet: a stretch of that coast which is no particular town. What depends on the job is a piece or a word."""
from places2 import *
import things
def coastline(s,v,j):
    """dunes to the right, groynes of old piles in the surf, a beacon, far off the dyke with a church and a wood: it could be Jutland, Holstein or Zeeland"""
    hz=v(392,322); at_=v((120,372),(620,304)); day(s,v,hz,'cold',at_,311); r=random.Random(5); flat_trees(s,v(236,980),v.w+5,hz+2,v(7,10),4,'#6f7f9a',8); s.area([(v(220,930),hz+3)]+[(x,hz-v(4,6)-2*math.sin(x/19)) for x in np.linspace(v(232,960),v.w+5,14)]+[(v.w+5,hz+4)],'#8fa06a'); 
    X=v(352,1290); s.area([(X-4,hz-4),(X-4,hz-v(20,30)),(X,hz-v(38,58)),(X+4,hz-v(20,30)),(X+4,hz-4)],'#7a5a6a'); s.area(box(X+3,hz-v(12,16),v(16,26),v(10,14)),'#a85a42')
    sea(s,v,hz,v.g+20,'#dcebe0','#5fa8cc','#1f5a94',5,at_[0]); sun_(s,*at_,v(9,14))
    for i in range(v(3,5)):                                    # long low breakers running in
        y=hz+v(46,34)+i*v(40,24); P=curve([(-5,y+5),(v.w*.25,y-2+3*math.sin(i)),(v.w*.55,y+4),(v.w*.85,y-3)],10); s.line([(a,b+3) for a,b in P],4,'#2f6f9f',end=.4); s.line(P,2.6,'#f3f8f6',end=.4)
    for a,b,n,d in v(((36,hz+64,7,(15,11)),(4,hz+150,6,(17,11))),((330,hz+40,9,(38,9)),(150,hz+96,9,(44,8)))):        # groynes
        for i in range(n): x,y=a+i*d[0],b+i*d[1]*.55; h=(v(13,17)+i*v(1.6,1.4))*r.uniform(.85,1.12); s.area([(x-2.4,y),(x-2.2,y-h),(x+2.2,y-h),(x+2.6,y)],'#5a4038',edge=.4); s.line([(x+1.2*v.sun,y-2),(x+1.1*v.sun,y-h)],1.3,'#e0935a'); s.line([(x-2,y-h),(x+2,y-h)],1.6,FROST); s.line([(x-6,y+1),(x+7,y+1)],1.3,'#eef6f6',end=.4)
    shoreline(s,v,(0,hz+v(66,46)),lambda y:np.interp(y,[hz+v(66,46),hz+v(130,90),v.g,v.g+40],v([398,318,226,-20],[1460,1090,720,-20])),('#ecd0a0','#d6ad7a'))
    D=v([(300,v.g+10),(318,hz+140),(338,hz+92),(362,hz+62),(396,hz+44),(396,v.g+10)],[(1010,v.g+10),(1080,hz+96),(1160,hz+52),(1260,hz+18),(1350,hz-2),(1446,hz-14),(1446,v.g+10)]); s.area(D,lambda x,y:mix('#f3dcae','#c99a66',np.clip((y-hz-20)/170+.2*np.sin(x/23+y/31),0,1)),along=-30,edge=.5)
    cr=lambda x:np.interp(x,[p[0] for p in D[1:-1]],[p[1] for p in D[1:-1]]); fringe(s,sorted([(x,cr(x)+r.uniform(0,1)**1.6*v(120,140),.95) for x in [r.uniform(*v((318,396),(1080,1440))) for _ in range(v(46,170))]],key=lambda q:q[1]),v(24,34),('#c9b25a','#e6cf7a','#8fa04a','#6f8a44',FROST),3,8)
    for i in range(v(5,9)): x=lerp(*v((312,390),(1060,1420)),i/v(4,8)); y=cr(x)+v(34,46)+4*math.sin(i*2); s.area([(x-2,y+3),(x-2,y-v(15,21)),(x+2,y-v(15,21)),(x+2,y+3)],'#8a5a42',edge=.4)      # the fence that holds the sand
    boat(s,*v((196,hz+16,22),(860,hz+12,46))); gulls(s,v,v(((74,300,10),(110,286,7),(280,330,8)),((520,250,13),(570,234,10),(980,210,11)))); walker(s,v,*v((256,hz+150,34),(960,hz+92,44)),'walk_away','#c9382a'); stand(s,v,j); sandy(s,v,v.g-v(8,6),lambda x:4*math.sin(x/37),('#ecd2a2','#d6b07c','#fbeac6','#bd966c'),9,.4,.35)
FACTS['new']=dict(id='new',company='The office',role='What they are looking for',city='The city',head='The verdict, in one line',why=['Why it is worth it, in up to three sentences.'],watch='What to look out for.',step='The next step.',note='Her own words.',water='wetlands',st='worth',state='new',left='closes in 9 days',homeDays=0,years=None,language={},asks='',**{'from':52000,'to':60000,'now':52000},where=dict(train_hours=5,changes=0),send='x',worth=1)
ALL['new']=(coastline,1,1,'sand',('#ecd2a2','#d6b07c')); ARR['new']=0; HUSH['new']='#1b4f88'
KINDS=('low','high','bar','week'); SHOWN=('low.is','high.is','bar.8','week.2')
SAYS=dict(low=dict(says='the least they pay',over=5,first='is'),high=dict(says='the most they pay',over=5,first='is'),bar=dict(says='from the least to the most they pay',over=4,first=None),week=dict(says='the five days, so many of them at home',over=3,first=None))
def more(P_,v):
    """low and high stand drawn at 40,000; bar.N is the tape N thousand long, its left end at 40,000: move each to the right by (pay - 40) * per_thousand"""
    x0,x1,ry=scale_of(v); k=(x1-x0)/60; m=M(v)['week']
    P_['low.is']=(lambda t:knot(t,v,x0,ry),None); P_['high.is']=(lambda t:knot(t,v,x0,ry),None)
    for n in range(2,41): P_[f'bar.{n}']=(lambda t,n=n:tape(t,v,x0,x0+n*k,ry),None)
    for n in range(6): P_[f'week.{n}']=(lambda t,n=n:days(t,v,*m[:4],m[4] if len(m)>4 else 0,n),None)
def scale():
    o={}
    for f,d in(('phone',False),('desk',True)): v=V2(d,False,1,0,PH[0]['H']); v.big=False; x0,x1,ry=scale_of(v); o[f]=dict(x40=round(x0,2),x100=round(x1,2),per_thousand=round((x1-x0)/60,4),y=round(ry-3,1))
    return dict(scale=dict(**o,how='low, high and bar are drawn with their left end at x40: copy them (pay in thousands - 40) * per_thousand to the right; bar.N is N thousand long, 2 to 40'))
