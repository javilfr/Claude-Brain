"""The wide one: the same table, the same evening, one chair further back; for somebody who sits and has minutes."""
import sys; sys.path.insert(0,'/tmp/cards/one/make')
import phone as ph
from phone import *
W_,H_=1440,900
PITCH,HOR=66,-2000; F=(450-HOR)/math.tan(math.radians(PITCH)); HI=(450-HOR)*math.cos(math.radians(PITCH))/2.14
E=Eye(1440,900,PITCH,F,HI); VC=E.at(720,330)[1]+900
R=lambda y,x=720:VC-E.at(x,y)[1]
def onarc(xs,ys):
    """ys counts where that arc crosses the middle of the picture"""
    r=R(ys); q=math.degrees(math.asin(E.at(xs,ys)[0]/r)); return r*math.sin(math.radians(q)),VC-r*math.cos(math.radians(q)),q
AY=722
ANS=dict(double=dict(at=(214,AY),w=52,h=31,size=8.0,letter='#1a0c02'),split=dict(at=(350,AY),w=52,h=31,size=8.8,groove=True,rest=4.3),
 hit=dict(at=(502,AY),w=64,h=36,size=17.5,tr=1.0),stand=dict(at=(778,AY),w=64,h=36,size=12.8,sx=.88,tr=.3),surrender=dict(at=(930,AY),w=52,h=31,size=5.9,sx=.86,tr=.2))
KEY=dict(hit='H',stand='S',double='D',split='P',surrender='R')
BET=(640,AY+4); CHIPS=.98; STACK=(82,626); RACK=(505,92,0,.98); SHOE=(1204,292,-91,1.02); GRID=(1148,674,-4,1.42); TRAY=(812,120); SIGN=(196,296,8)
def printing(c):
    G,W=flat.GOLDINK,flat.CREAM; cy=-VC; b=R
    x,v=E.at(54,112); text(c,'Third Base',T('Besley',800,30),x,-v,P(W),'l',-.2)
    arctext(c,'BLACKJACK PAYS 3 TO 2',T('Besley',900,22.5),0,cy,b(357),90,P(G),2.2)
    arctext(c,'Dealer must stand on all 17s',T('Besley',600,11.5,it=True),0,cy,b(384),90,P(W),.8)
    for y in (394,421): r=b(y); c.drawArc(skia.Rect.MakeLTRB(-r,cy-r,r,cy+r),40,100,False,P(W,1,.85))
    for m in (62,76,90,104,118): arctext(c,'INSURANCE PAYS 2 TO 1',T('Besley',800,8.6),0,cy,b(413.5),m,P(W),2.0)
    for n,q in ANS.items():
        X,V,tu=onarc(*q['at']); c.save(); c.translate(X,-V); c.rotate(-tu)
        if n!='split': outline(c,q['w']+3.6,q['h']+3.4)
        else:
            for s_ in (-1,1): c.save(); c.translate(s_*(q['w']/2-8.2),0); outline(c,17.6,25.2,1.9,.75); outline(c,15.2,22.8,1.3,.22); c.restore()
        c.translate(0,q['h']/2+6.6); outline(c,6.2,6.2,1.4,.3,.75); text(c,KEY[n],T('Besley',700,4.6),0,1.65,P(W,.9),'m'); c.restore()
    x,v=E.at(*BET); c.drawCircle(x,-v,21.6,P(W,1,1)); c.drawCircle(x,-v,23,P(W,1,.3))
    for xs in (-38,1478): X,V,tu=onarc(xs,560); c.drawCircle(X,-V,21.6,P(W,.85,1)); c.drawCircle(X,-V,23,P(W,.85,.3))
    for xs in (84,1356): X,V,tu=onarc(xs,AY-120); 
all5=ph.all5; PASSES=ph.PASSES; RUN=ph.RUN; REST=ph.REST
def sign(x,v,turn):
    """the table's sign: a printed card in a clear stand, leaning back"""
    def d(c):
        c.drawRect(skia.Rect.MakeLTRB(-46,-30,46,30),P('#fbf4e0')); c.drawRect(skia.Rect.MakeLTRB(-44,-28,44,28),P('#1a2142',1,.5)); c.drawRect(skia.Rect.MakeLTRB(-43,-27,43,27),P('#1a2142',1,.2))
        for i,(s,z,co) in enumerate((('SIX DECKS',12.4,'#a3301f'),('DEALER STANDS ON 17',5.2,'#1a2142'),('DOUBLE AFTER SPLIT',5.2,'#1a2142'),('LATE SURRENDER',5.2,'#1a2142'))): text(c,s,T('Besley',800,z),0,(-11.5,-.5,9,18.5)[i],P(co),'m',.25)
    m=mat('sign',tex=img('sign',flat.words(d,92,60,px=12,worn=0)[...,:3]),rough=.5); a=math.radians(38); co,si=math.cos(a),math.sin(a); q=lambda u,w,t:(u,w*co-t*si,w*si+t*co+1)
    obs=[body('signcard',[q(-46,0,0),q(46,0,0),q(46,60,0),q(-46,60,0)],[(0,1,2,3)],m,[[(0,0),(1,0),(1,1),(0,1)]])]
    V=[q(u,w,t) for t in (-2.2,-.2) for u,w in ((-48,-2),(48,-2),(48,62),(-48,62))]; obs.append(body('signback',V,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],ACRYL(),which=[0,0,1,1,1,1]))
    V=[(u,y,z) for u in (-48,48) for y,z in ((62*co,62*si-1),(62*co+2,62*si-1),(62*co+16,0),(62*co+14,0))]; obs.append(body('signleg',V,[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],ACRYL(),which=[1]*6))
    return group(obs,x,v,turn,.88)
def lathe(name,prof,m,x,v,z=0,n=96):
    V=[(r*math.cos(2*math.pi*i/n),r*math.sin(2*math.pi*i/n),h) for r,h in prof for i in range(n)]; F_=[(j*n+i,(j+1)*n+i,(j+1)*n+(i+1)%n,j*n+(i+1)%n) for j in range(len(prof)-1) for i in range(n)]
    return body(name,V,F_,m,smooth=True,at=(x,v,z))
def hole(o,x,v,r):
    """a round hole in the padding for the drink holder"""
    bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm,geom=[f for f in bm.faces if math.hypot(f.calc_center_median().x/U-x,f.calc_center_median().y/U-v)<r],context='FACES'); bm.to_mesh(o.data); bm.free()
def glass(x,v,z):
    """a tumbler of whisky on ice in the brass cup of the rail"""
    br=mat('brass','#c9973e',rough=.25,metal=1); gl=mat('glass','#ffffff',rough=.0,trans=1,ior=1.45); wh=mat('whisky','#c4720f',rough=.04,spec=.6,coat=.6,emit=.2); ice=mat('ice','#f2f7fa',rough=.12,trans=1,ior=1.3); dk=mat('well2','#e0a550',rough=.45,emit=.35)
    o=[lathe('cup',[(38,-44),(39,.5),(40.5,2.2),(45,2.4),(47,1.2),(47.5,-1)],br,x,v,z),lathe('cupin',[(.1,-44),(38,-44)],dk,x,v,z)]
    o.append(lathe('glass',[(.1,-42),(31,-42),(33,-40),(36,16),(35.7,17),(34.7,17),(34.2,16),(31.4,-32),(29,-34),(.1,-34)],gl,x,v,z)); o.append(lathe('drink',[(.1,-33.6),(29,-33.6),(31.6,-30),(33.2,-8),(32.4,-7.6),(.1,-7.6)],wh,x,v,z))
    for dx,dy,t,h in ((-9,5,20,7),(11,-6,55,5.5)): b=boxm('ice',-10,10,-10,10,-9,9,ice,2.5); b.location=((x+dx)*U,(v+dy)*U,(z+h-15)*U); b.rotation_euler=(.18,-.12,math.radians(t)); o.append(b)
    return o
def base():
    a0=E.at(-40,-40); c=flat.Cloth(a0[0]-10,-a0[0]+10,E.at(720,930)[1]-30,E.at(720,-60)[1]+20,px=5); at=E.at; s0=at(1190,330)
    arr=cloth_of('desk',c,printing=printing,centre=(0,VC),slides=((s0,at(1000,360),at(720,230),60,16,.012),(s0,at(1050,520),at(660,540),70,22,.012),(s0,at(700,480),at(60,560),60,14,.010),(at(300,620),at(700,650),at(1150,620),40,14,.010)),
        wear=((*at(690,650),120,18,0,.12),(*at(502,AY),38,24,4,.2),(*at(778,AY),38,22,0,.2)))
    cloth(c,arr); rail((VC,R(822)),a0=50,a1=130,wide=110,N=640); tray(*at(*TRAY),0,[(1,34),(1,38),(5,36),(5,38),(5,30),(25,38),(25,36),(25,27),(100,34),(100,22)],scale=.92,z=-26)
    sign(*at(*SIGN[:2]),SIGN[2]); g=at(1366,842,14); hole([q for q in t.sc.objects if q.name.startswith('rail')][0],g[0],g[1],42); glass(g[0],g[1],21)
    X,V,_=onarc(16,572); pile([5,5,5],X,V,seed=21,scale=CHIPS)
def shoe_(n,owed=None): return shoe(*E.at(*SHOE[:2]),SHOE[2],scale=SHOE[3],waiting=n,owed=owed)
def pocket(n,count=False): return paper('chart%d'%n,flat.chart(n,count=count),flat.CARDW*GRID[3],flat.CARDH*GRID[3],*E.at(*GRID[:2]),GRID[2],r=3.6,bend=.35,rough=.25)
def things(st):
    at=E.at; o={}
    for n in ANS:
        if n in st: o[n]=answer(n,st[n],where=onarc,A=ANS)
    if 'bet' in st: o['bet']=bets(st['bet'],*at(*BET),s=CHIPS)
    if st.get('stack'): o['stack']=pile(RUN[:st['stack']],*at(*STACK),seed=9,turn=-12,scale=CHIPS,loose=.35,lean=(1.5,-1.1))
    if 'rack' in st: o['rack']=rack(*at(*RACK[:2]),RACK[2],n=[0,20,45,80,120][st['rack']],scale=RACK[3])
    if st.get('chart')=='rest': o['chart']=pocket(0)
    if 'cuts' in st: o['cuts']=shoe_(st['cuts'],st.get('owed'))
    return o
HOLE,UP,MINE=(652,205,1.5,.92),(726,203,-1,.92),((566,540,2.2,1.07),(624,524,-1.6,1.07))
def dealt():
    a=E.at; playing('back','',*a(*HOLE[:2]),HOLE[2],scale=HOLE[3]); playing('T','C',*a(*UP[:2]),UP[2],z=.5,scale=UP[3])
    playing('J','D',*a(*MINE[0][:2]),MINE[0][2],scale=MINE[0][3]); playing('6','S',*a(*MINE[1][:2]),MINE[1][2],z=.75,scale=MINE[1][3])
def lights(k=1.):
    lamp(-15,315,385,170,140,14800*k,colour=(1,.79,.53),aim=(0,170),spread=150)
    l=lamp(-10,190,430,700,60,420*k,colour=(1,.86,.66),aim=(-10,60)); g=bpy.data.collections.new('shine')
    for o in t.sc.objects:
        if o.get('plaque'): g.objects.link(o)
    l.light_linking.receiver_collection=g
    lamp(60,-700,900,900,500,900*k,colour=(.74,.83,1),aim=(0,150)); air('#7f7a86',.5*k)
def live():
    def put(n,s,f,x,y,al='l',w=170):
        X,V=E.at(x,y); decal(n,flat.words(lambda c:text(c,s,f,0 if al=='m' else -w/2,3,P(flat.CREAM),al),w,18,worn=0),w,18,X+(0 if al=='m' else w/2),V+3,0,z=.15)
    put('line','78 days to the table.',T('Besley',500,10.6),56,142); put('say','Hard 16 against a 10',T('Besley',600,13.4),920,520)
def scene(px):
    t.reset(); E.put(px); base(); st=dict(REST); st['chart']=None; st['owed']='3 to come back'; things(st); pocket(41,True); dealt(); live(); lights()
if __name__=='__main__':
    px=float(sys.argv[1]); t0=time.time(); scene(px); print('built',time.time()-t0); shoot(sys.argv[2],samples=int(sys.argv[3]) if len(sys.argv)>3 else 32); grade(sys.argv[2]); print('done',time.time()-t0)
