"""phone picture. python3 whole.py <px> <out>"""
import sys; sys.path.insert(0,'/tmp/nora/first/make')
from scene import *
POST=dict(x=162,K=205,high=1.33)
def far(s):
    sky(s); skein(s,176,150); land(s); ribe(s,V.gx,V.hz+1,.8); water(s,V.h+2)
    dyke(s,250,V.hz+12,V.hz+52); train(s,300,V.hz+11,92); willow(s,14,V.hz+26,34,2); willow(s,38,V.hz+21,26,5)
    tufts(s,2,[(x,V.hz+30+x*.12,.6) for x in range(-2,46,6)],22)
def piles(s,J):
    for i,q in reversed(list(enumerate(spots()))): job(s,*q,J[i+1]['st'],seed=60+i)
def the_post(s):
    x,K,h=POST['x'],POST['K'],POST['high']; stake(s,x,fy(K),K,h,.15,0,41); y=fy(K)-h*K; pool(s,x,y+6,46); lantern(s,x,y,42)
    s.line([(x-15,232),(x+15,231)],2.2,CREAM); s.line([(x-4,231.6),(x+6,231.4)],2.6,RED)
def she(s):
    P=nora(s); cast(s,[q['outline'] for q in P],NORA['y']); Q=[q for q in P if q['name']!='hand']; s.person(Q); lit(s,Q)
    fist(s,173.5,266); writing(s,169,231)
def ways(s): tray(s,100,592,124); weeks(s)
if __name__=='__main__':
    px=float(sys.argv[1]); out=sys.argv[2]
    s=Sheet(390,844,px=px,seed=7,inks=INKS,light=(-1,-.35)); J=jobs()
    far(s); piles(s,J); stage(s); the_post(s); reason_water(s,152,250); reason_home(s,158,318); reason_pay(s,158,372); rule(s,173.5,208,fy(205)+2); she(s)
    flask(s,166,506,74); cup(s,206,508,23)
    sketch(s,2); told(s,'sketch',2,'Hamburg','a schoolyard,','drawn')
    talk(s,3); lay_bergen(s,3); told(s,'talk',3,'Bergen','the call,','Tuesday 10:00')
    ways(s); s.words('Worth it',(FONT,900),18,162,585,NAVY,'center'); a=on(week_grid()[0],.5,.18); s.words('Four weeks',(FONT,900),14.5,a[0],a[1],CREAM,'center')
    c=cells(); today(s,*c[0]); [ring(s,*c[i]) for i in(3,5,14)]
    cleat(s,84,790,1.0); boot(s,262,842); boot(s,322,800,True)
    letter(s,1); lay_gate(s); told(s,'letter',1,'Lübeck','the letter')
    title(s,'Lübeck closes on Sunday. That one first.'); s.save(out)
