"""The first screen, upright: third base in the evening.  /tmp/bv/bin/python phone.py <px> <out.png> [samples]"""
import sys,os,time,json; sys.path.insert(0,'/tmp/cards/one/make')
from things import *
from base import *
import things as t
from flat import INKS
W_,H_=390,844
PITCH,HOR=70,-3000; F=(422-HOR)/math.tan(math.radians(PITCH)); HI=(422-HOR)*math.cos(math.radians(PITCH))/2.09
E=Eye(390,844,PITCH,F,HI)
VC=E.at(195,235)[1]+640   # all arcs of the table have one centre
R=lambda y,x=195:VC-E.at(x,y)[1]
def polar(r,x): return math.degrees(math.asin(x/r))
def onarc(xs,ys):
    """a point of the screen's middle column carried along its arc to xs: x, v, turn"""
    r=R(ys); q=polar(r,E.at(xs,ys)[0]); return r*math.sin(math.radians(q)),VC-r*math.cos(math.radians(q)),q
ANS=dict(hit=dict(at=(70,651),w=51.5,h=36.5,size=16.5,tr=.9),stand=dict(at=(320,651),w=51.5,h=36.5,size=10.5,sx=.85,tr=.2),
 double=dict(at=(77,572),w=50,h=23.5,size=7.4,letter='#1a0c02'),split=dict(at=(195,572),w=46,h=23.5,size=7.6,groove=True),surrender=dict(at=(313,572),w=50,h=23.5,size=5.6,sx=.86,tr=.15))
BET=(195,650); CHIPS=.82; STACK=(322,752); RACK=(36,-4,0,.8); SHOE=(312,195,-92,.905); GRID=(107,751,2)
def outline(c,w,h,rd=4.6,sw=.7,a=.95,col=flat.CREAM): c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-w/2,-h/2,w,h),rd,rd),P(col,a,sw))
def printing(c,name=True):
    G,W=flat.GOLDINK,flat.CREAM; cy=-VC; b=R
    if name: x,v=E.at(19,83.5); text(c,'Third Base',T('Besley',800,18.0),x,-v,P(W),'l',-.12)
    arctext(c,'BLACKJACK PAYS 3 TO 2',T('Besley',900,10.6),0,cy,b(252.5),90.7,P(G),.38)
    arctext(c,'Dealer must stand on all 17s',T('Besley',600,6.9,it=True),0,cy,b(265.5),90,P(W),.4)
    for y in (271,286.5): r=b(y); c.drawArc(skia.Rect.MakeLTRB(-r,cy-r,r,cy+r),40,100,False,P(W,1,.62))
    for m in (68.5,90,111.5): arctext(c,'INSURANCE PAYS 2 TO 1',T('Besley',800,5.7),0,cy,b(282.5),m,P(W),1.2)
    for s_ in (1,): x,v=E.at(195+s_*213,408); c.drawCircle(x,-v,21,P(W,.5,.8)); c.drawCircle(x,-v,19.3,P(W,.5,.25))
    for n,q in ANS.items():
        X,V,tu=onarc(*q['at']); c.save(); c.translate(X,-V); c.rotate(-tu)
        if n!='split': outline(c,q['w']+3.4,q['h']+3.2)
        else:
            for s_ in (-1,1): c.save(); c.translate(s_*(q['w']/2-5.4),0); outline(c,13.4,19.6,1.6,.75); outline(c,11.4,17.6,1.,.22); c.restore()
        c.restore()
    x,v=E.at(*BET); c.drawCircle(x,-v,18.4,P(W,1,.9))
def cloth_of(key,c,**k):
    p='/tmp/cloth_%s.npz'%key
    if os.path.exists(p) and os.path.getmtime(p)>max(os.path.getmtime(HERE+'/make/'+f) for f in ('flat.py',key.split('_')[0]+'.py')): z=np.load(p); c.height=z['h']; return z['a']
    a=c.make(**k); np.savez(p,a=a,h=c.height); return a
def words(c): pass
def answer(n,state,where=None,A=ANS):
    """one of the five, in one of its states, on its printed place"""
    q=dict(A[n]); rest=q.pop('rest',4.9); X,V,tu=(where or onarc)(*q.pop('at')); w,h=q.pop('w'),q.pop('h'); size=q['size']; ink=INKS[n]; obs=[]
    if state=='asleep':
        def d(c):
            sz=min(size,10.5) if n!='split' else rest; f=T('Besley',800,sz,sx=q.get('sx',.92)); text(c,n.upper(),f,0,sz*.36,P(flat.CREAM,.72 if n!='split' else .95),'m',.5 if n!='split' else .1)
        return decal('asleep_%s_%d'%(n,w),flat.words(d,w,h),w,h,X,V,tu)
    z={'ready':0,'pressed':-2.6,'right':0}[state]
    obs+=plaque(n.upper(),ink,X,V,tu,w,h,z=z,seed=len(n)*3+1,scale=.985 if state=='pressed' else 1,**q)
    if state=='right':   # the lamp falls on it, and its place burns in its own ink
        def ring(c): 
            for sw,al,bl in ((3.4,.16,1.6),(1.05,1,0)): p=P('#ffd978',al,sw,blur=bl); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-w/2-1.8,-h/2-1.8,w+3.6,h+3.6),5,5),p)
        obs+=decal('ring%d_%d'%(w,h),flat.words(ring,w+18,h+18,px=14,worn=0),w+18,h+18,X,V,tu,z=.2,emit=.45)
        L=bpy.data.lights.new('spot','SPOT'); L.energy=3000*(w*h/1900)**.5; L.color=(1,.86,.62); L.spot_size=math.radians(2.3*math.degrees(math.atan(w*.62/200))); L.spot_blend=.8; L.shadow_soft_size=1.2; o=bpy.data.objects.new('spot',L); sc_().collection.objects.link(o); o.location=((X-20)*U,(V+30)*U,20); o.rotation_euler=(Vector((X*U,V*U,0))-o.location).to_track_quat('-Z','Y').to_euler(); obs.append(o)
    return obs
sc_=lambda:t.sc
def bets(n,x,v,s=CHIPS,seed=2):
    """1: my bet in its ring; 2..4: as many equal bets, two side by side, the others on top of them; half: what surrender leaves"""
    k=dict(scale=s); d=39.6*s/2; q=math.radians(32); a=(x-d*math.cos(q),v-d*math.sin(q)); b=(x+d*math.cos(q),v+d*math.sin(q)); two=[25,25]
    if n==0: return []
    if n=='half': return pile([25],x,v,seed,turn=4,**k)
    if n==1: return pile(two,x,v,seed,turn=4,**k)
    o=pile(two,*a,seed,turn=8,**k)+pile(two,*b,seed+3,turn=-9,**k)
    if n==3: o+=pile(two,x,v,seed+5,turn=3,z=6.6*s+.1,**k)
    if n==4: o+=pile(two,a[0]+3,a[1]-1,seed+5,turn=20,z=6.6*s+.1,**k)+pile(two,b[0]+3,b[1]-1,seed+6,turn=-24,z=6.6*s+.1,**k)
    return o
RUN=[25,100,25,100,25,100]
def lights(k=1.):
    lamp(-25,285,300,110,110,5900*k,colour=(1,.79,.53),aim=(-6,205),spread=150)
    l=lamp(20,128,330,300,34,85*k,colour=(1,.86,.66),aim=(10,60)); g=bpy.data.collections.new('shine')
    for o in t.sc.objects:
        if o.get('plaque'): g.objects.link(o)
    l.light_linking.receiver_collection=g
    lamp(60,-520,700,600,400,640*k,colour=(.74,.83,1),aim=(0,150)); air('#7f7a86',.6*k)
REST=dict(hit='ready',stand='ready',double='ready',split='asleep',surrender='ready',bet=1,stack=4,rack=3,cuts=3,chart='rest')
FIVE=('hit','stand','double','split','surrender'); all5=lambda q:{n:q for n in FIVE}
PASSES=[dict(all5('ready'),bet=1,stack=1,rack=0,cuts=1),dict(all5('asleep'),stack=2,rack=1,cuts=2),dict(all5('pressed'),bet='half',stack=3,rack=2,cuts=3),
 dict(hit='right',stack=4,rack=3,cuts=4),dict(stand='right',stack=5,rack=4,cuts=5),dict(double='right',stack=6,cuts=6),dict(split='right',chart='rest',cuts=7),dict(surrender='right',cuts=8),dict(bet=2),dict(bet=3),dict(bet=4)]
def base():
    """what always stays: the cloth, the rail, the tray and the shoe with nobody's mistake in it"""
    c=flat.Cloth(-125,125,E.at(195,870)[1]-20,E.at(195,-60)[1]+30,px=8); at=E.at; s0=at(300,215)
    arr=cloth_of('phone',c,printing=printing,centre=(0,VC),slides=((s0,at(215,250),at(140,165),46,16,.013),(s0,at(290,330),at(190,390),52,22,.013),(s0,at(320,420),at(60,470),40,12,.012),(at(60,470),at(195,520),at(340,470),30,14,.012)),
        wear=((*at(195,490),66,17,0,.12),(*at(60,651),30,20,8,.2),(*at(330,651),30,18,-8,.2)))
    cloth(c,arr); rail((VC,R(812))); tray(*at(148,34),0,[(1,34),(5,36),(5,33),(25,38),(25,31),(100,30)],scale=.66,z=-22)
def shoe_(n,owed=None): return shoe(*E.at(*SHOE[:2]),SHOE[2],scale=SHOE[3],waiting=n,owed=owed)
def things(st):
    """name -> its bodies, for every thing the state names"""
    at=E.at; o={}
    for n in ANS:
        if n in st: o[n]=answer(n,st[n])
    if 'bet' in st: o['bet']=bets(st['bet'],*at(*BET))
    if st.get('stack'): o['stack']=pile(RUN[:st['stack']],*at(*STACK),seed=9,turn=-12,scale=CHIPS,loose=.35,lean=(1.5,-1.1))
    if 'rack' in st: o['rack']=rack(*at(*RACK[:2]),RACK[2],n=[0,14,30,48,75][st['rack']],scale=RACK[3])
    if st.get('chart')=='rest': o['chart']=pocket(0)
    if 'cuts' in st: o['cuts']=shoe_(st['cuts'],st.get('owed'))
    return o
def pocket(n,count=False): return paper('chart%d'%n,flat.chart(n,count=count),flat.CARDW,flat.CARDH,*E.at(*GRID[:2]),GRID[2],r=3,bend=.3,rough=.22)
def dealt():
    a=lambda x,y:E.at(x,y); playing('back','',*a(92,168),1.5,scale=.78); playing('T','C',*a(142,166.5),-1.,z=.5,scale=.78)
    playing('J','D',*a(163,380),2.2,scale=.93); playing('6','S',*a(214,367),-1.6,z=.75,scale=.93)
def live():
    """the words that change, as the app will set them"""
    def put(n,s,f,x,y,al='l',col=flat.CREAM):
        X,V=E.at(x,y); w=120; decal(n,flat.words(lambda c:text(c,s,f,0 if al=='m' else -w/2,2,P(col),al),w,14,worn=0),w,14,X+(0 if al=='m' else w/2),V+2,0,z=.15)
    put('line','78 days to the table.',T('Besley',500,7.6,sx=.95),20,99.5); put('say','Hard 16 against a 10',T('Besley',600,9.2),195,503,'m')
def scene(px):
    """the whole picture as he first sees it"""
    t.reset(); E.put(px); base(); st=dict(REST); st['chart']=None; st['owed']='3 to come back'; things(st); pocket(41,True); dealt(); live(); lights()
if __name__=='__main__':
    px=float(sys.argv[1]); t0=time.time(); scene(px); print('built',time.time()-t0); shoot(sys.argv[2],samples=int(sys.argv[3]) if len(sys.argv)>3 else 32); grade(sys.argv[2]); print('done',time.time()-t0)
