"""The first screen, upright: third base in the evening. /tmp/bv/bin/python phone.py <px> <out.png>"""
import sys; sys.path.insert(0,'/tmp/cards/two/make')
from things import *
from base import *
import things as t, time
PITCH,HOR=70,-1900; F=(422-HOR)/math.tan(math.radians(PITCH)); HI=(422-HOR)*math.cos(math.radians(PITCH))/2.09
E=Eye(390,844,PITCH,F,HI)
VC=E.at(195,235)[1]+560   # all arcs of the table have one centre
R=lambda y:VC-E.at(195,y)[1]
def polar(r,x): return math.degrees(math.asin(x/r))
def sector(r0,r1,x0,x1,rd=3.2):
    """a field between two arcs of the table, x0..x1 mm at its middle, its corners round; y towards the player"""
    m=(r0+r1)/2; a0,a1=polar(m,x0),polar(m,x1); N=24
    o=[(r0*math.sin(math.radians(a0+(a1-a0)*i/N)),-VC+r0*math.cos(math.radians(a0+(a1-a0)*i/N))) for i in range(N+1)]+[(r1*math.sin(math.radians(a1+(a0-a1)*i/N)),-VC+r1*math.cos(math.radians(a1+(a0-a1)*i/N))) for i in range(N+1)]; return poly(o),rd
def field(c,s,w,col=flat.CREAM,a=1.,fill=0):
    q,rd=s; p=P(col,a,w); p.setPathEffect(skia.CornerPathEffect.Make(rd)); 
    if fill: f=P(col,fill); f.setPathEffect(skia.CornerPathEffect.Make(rd)); c.drawPath(q,f)
    c.drawPath(q,p)
WORDS=True
S=2.29  # points to a mm at the answers
def printing(c):
    G,W=flat.GOLDINK,flat.CREAM; cy=-VC
    b=lambda y:R(y)
    text(c,'Third Base',T('Besley',800,19.2),E.at(19,81)[0],-E.at(19,81)[1],P(W),'l',-.15)
    x,v=E.at(20,100); text(c,'78 days to the table.',T('Besley',500,8.3),x,-v,P(W),'l',.02)
    arctext(c,'BLACKJACK PAYS 3 TO 2',T('Besley',900,11.2),0,cy,b(256.5),90,P(G),.55)
    arctext(c,'Dealer must stand on all 17s',T('Besley',600,7.2,it=True),0,cy,b(271.5),90,P(W),.42)
    for y in (277,293.5): r=b(y); c.drawArc(skia.Rect.MakeLTRB(-r,cy-r,r,cy+r),40,100,False,P(W,1,.62))
    for m in (59,90,121): arctext(c,'INSURANCE PAYS 2 TO 1',T('Besley',800,5.9),0,cy,b(289.2),m,P(W),1.25)
    # my place: one betting box, the bet in its middle
    r0,r1,r2,r3=b(546),b(603),b(612),b(699); u=lambda x:x/S
    field(c,sector(r2,r3,u(-179),u(-46)),1.15,fill=.10); field(c,sector(r2,r3,u(46),u(179)),1.15,fill=.10)
    for w,x,sz,tr in (('HIT',-113.5,18,.9),('STAND',113.5,10.9,.25)):
        r=(r2+r3)/2; a=polar(r,u(x)); arctext(c,w,T('Besley',900,sz),0,cy,r+sz*.355,90-a,P(W),tr)
    x,v=0,-E.at(195,655)[1]; c.drawCircle(x,v,21.6,P(W,1,1.15)); c.drawCircle(x,v,23.3,P(W,1,.35))
    for x0,x1 in ((-179,-62),(62,179)): field(c,sector(r0,r1,u(x0),u(x1),2.6),.5,a=.8)
    for x0,x1,w,al in ((-55,-3.5,'SP','r'),(3.5,55,'LIT','l')): field(c,sector(r0,r1,u(x0),u(x1),2.6),.6,a=.42)
    if WORDS: arctext(c,'Hard 16 against a 10',T('Besley',600,9.4),0,cy,b(514),90,P(W),.05)
    arctext(c,'SPLIT',T('Besley',800,7.4),0,cy,(r0+r1)/2+2.6,90,P(W,.46),1.3)
def scene(px,night=False,parts=None):
    t.reset(); E.put(px); on=lambda n:parts is None or n in parts
    x0,v0=-125,E.at(195,860)[1]; c=flat.Cloth(-125,125,v0-25,E.at(195,-60)[1]+30,px=8)
    h=E.at(80,657); s=E.at(310,662)
    arr=c.make(printing,wear=((h[0]-1,h[1]-6,15,10,20,.55),(s[0],s[1]-3,26,8,-8,.42),(E.at(195,520)[0],E.at(195,520)[1],60,16,0,.16),(E.at(150,160)[0],E.at(150,160)[1],50,26,0,.14)))
    cloth(c,arr)
    a=lambda x,y,z=0:E.at(x,y,z)
    playing('back','',*a(92,170),1.5,scale=.885); playing('T','C',*a(148,168),-1.,z=.5,scale=.885)
    playing('J','D',*a(160,394),2.2); playing('6','S',*a(215,378),-1.6,z=.75)
    pile([25,25],*a(195,656),seed=2,turn=4)
    m=(R(546)+R(603))/2; 
    for w,x,k in (('DOUBLE',-120.5,dict(look=('#cf8a1c','#ffdf94'),seed=3)),('SURRENDER',120.5,dict(look=('#d9d3c8','#fffaf0'),seed=6,size=5.9,sx=.84,half=('#7f8fb4','#c6d2ea')))):
        q=polar(m,x/S); X,Y=m*math.sin(math.radians(q)),VC-m*math.cos(math.radians(q))
        if w=='DOUBLE': plaque('',X+2.2,Y+2.4,q-2.2,look=k['look'],seed=5); plaque(w,X,Y,q,z=3.4,**k)
        else: plaque(w,X,Y,q,**k)
    pile([25,100,100,25,25,100],*a(330,752),seed=9,turn=-14)
    paper('chart',flat.chart(41),54,86,*a(92,814),3)
    t.rail((VC,R(806)))
    shoe(*a(243,174),184,scale=.82,slope=70,cuts=(7,20,35,52,72)); rack(*a(70,-6),2,n=60,scale=.86); tray(*a(214,30),0,[(100,30),(25,38),(25,22),(5,36),(5,30),(1,34)],scale=.62,z=-19)
    lamp(-120,330,470,170,130,9500,aim=(0,105)); lamp(120,-420,700,500,500,2600,colour=(.78,.86,1),aim=(0,100)); air('#8d7a6c',.95)
if __name__=='__main__':
    px=float(sys.argv[1]); t0=time.time(); scene(px); print('built',time.time()-t0); shoot(sys.argv[2],samples=32 if px<2 else 64 if px<3 else 160); grade(sys.argv[2]); print('done',time.time()-t0)
    print(E.matrix().round(6).tolist(),'dealer/mine',[E.f/(np.array([0,E.at(195,y)[1],-HI])@E.fw)*63.5 for y in (168,380,575,655)])
