"""The first screen, phone and desk, day and night.
  python3 first.py 2 out.png [night] [desk]              the whole picture
  python3 first.py 1 --all <folder> phone desk-night ... whole, ground and every piece, as LOOK/scene.py wants them (no form named: all four)"""
import sys, os, json; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
from beach import *
INK='#33213f'
KINDS=(('worth','oak pine birch willow chestnut larch linden hedge'),('way','alder birch apple ash rowan'),('over','poplar oak thorn apple rowan'),('maybe','clump spruce poplar oak willow linden'),('left','dot ring cross star three leaf spiral'))
# every place is in points. words: x, top, width, size
PHONE=dict(w=390,h=844,
  tide=[(-40,379),(10,399),(40,445),(62,493),(104,521),(142,551),(140,581),(112,611),(100,661),(118,707),(164,749),(216,786),(276,826),(400,882)],
  name=(195,97,57),first=(208,444,141),second=(71,206,65),third=(318,197,65),lamp=(351,541,34,300),lantern=(352,561,1.05),
  row=[(122,421,.94),(170,424,.98),(226,422,1.0),(287,422,.98)],turns=(-6,-9,3,6),
  nora=(181,660),way=(.06,-1),nk=.96,twig=-25,
  rake=((349,475),(398,299)),rs=1.,sheet=(325,629.5,122,117,1.),sk=1.,roll=(307,705,156,33,-.7),gull=(334,786,80),run=[(24,351,-160),(56,363,-172),(20,377,-150)],rl=24,gt=-128,
  lines=[([(-10,328),(34,322),(78,329),(104,351)],3,((.36,'bladder',26,-150),(.72,'mussel',7,20))),([(130,246),(176,254),(222,271),(276,281),(336,281),(400,272)],6,((.10,'razor',15,20),(.36,'bladder',30,10),(.62,'mussel',8,-20),(.80,'cockle',6,10)))],
  steps=[[(262,236),(214,232),(144,214)],[(98,268),(112,290),(124,316)]],stray=((razor,365,405,70,15),(mussel,372,437,30,7),(cockle,374,832,20,7),(bladder,362,818,-160,34),(razor,232,772,-20,17)),
  flask=None,birdwalk=[(388,758),(340,764),(300,756),(262,766),(232,757)],field=(10,130,380,405),R=dict(worth=14.4,maybe=11,left=4.2,way=9,over=9),over=(8,266,140,322),
  still=[(20,30,350,110)],
  words=dict(line=(16,109,358,18),**{'first-town':(98,450,220,43),'first-town-long':(98,456,220,35),'first-day':(118,499,180,22),'second-town':(13,198,116,17.5),'second-day':(13,221,116,16),'third-town':(260,189,116,17.5),'third-day':(260,212,116,16),'task':(275,606,104,16)}),keep=[39,739])
DESK=dict(w=1440,h=900,
  tide=[(-40,452),(60,470),(130,512),(200,576),(300,622),(384,650),(398,694),(362,742),(380,796),(452,838),(540,866),(620,930)],
  name=(74,150,100),first=(494,488,212),second=(884,196,104),third=(1296,208,104),lamp=(812,556,46,520),lantern=(812,590,1.6),
  row=[(362,452,1.38),(436,456,1.46),(521,452,1.52),(612,453,1.46)],turns=(-6,-9,3,6),
  nora=(640,782),way=(-.34,-.94),nk=1.34,twig=-38,
  rake=((694,560),(762,300)),rs=1.5,sheet=(968,634,196,202,1.4),sk=1.62,roll=(1236,766,300,74,-2),gull=(1236,592,122),run=[(66,400,-15),(112,430,12),(158,474,25),(30,424,-30)],rl=30,gt=-140,
  lines=[([(-10,366),(90,352),(190,364),(282,402)],3,((.30,'bladder',34,-150),(.55,'mussel',11,20),(.8,'razor',24,30))),([(700,-10),(738,120),(742,250),(800,344),(930,390),(1080,404),(1240,388),(1450,404)],6,((.16,'bladder',34,80),(.34,'razor',25,60),(.47,'mussel',12,-20),(.60,'bladder',38,10),(.76,'cockle',9,10),(.9,'mussel',11,40)))],
  steps=[[(1180,240),(1100,268),(1000,250)],[(800,268),(740,320),(680,360)]],stray=((razor,1050,850,70,24),(mussel,1090,866,30,11),(bladder,1010,850,-160,40),(razor,1404,470,-60,24),(cockle,560,40,10,9)),
  flask=(876,806,-24,1.7),birdwalk=[(1420,660),(1360,672),(1300,660),(1240,680),(1170,668),(1110,684)],field=(770,40,1420,580),R=dict(worth=31,maybe=24,left=10,way=17,over=21),over=(20,240,300,350),
  still=[(60,60,640,150)],
  words=dict(line=(77,176,620,26),**{'first-town':(314,498,360,62),'first-town-long':(324,504,340,52),'first-day':(364,568,260,30),'second-town':(792,186,184,27),'second-day':(792,220,184,22),'third-town':(1204,198,184,27),'third-day':(1204,232,184,22),'task':(884,600,166,24)}),keep=[56,838])
TEXT={'line':'Lübeck first. It closes on Sunday.','first-town':'Lübeck','first-day':'by Sunday','second-town':'Hamburg','second-day':'by Monday','third-town':'Bremen','third-day':'by Tuesday','task':'Fill in the forms for Lübeck.'}
STYLE={'first-town-long':(700,'middle'),'line':(700,'middle'),'first-town':(700,'middle'),'first-day':(700,'middle'),'second-town':(700,'middle'),'second-day':(600,'middle'),'third-town':(700,'middle'),'third-day':(600,'middle'),'task':(700,'left')}
NIGHTINK='#ffeecb'; DARKWORDS=('first-town','first-town-long','first-day','task')        # these lie in the lantern's light and stay dark
ALL=dict(name='there',first='there',second='there',third='there',home='yes',money='yes',ticket='yes',sheet='form',all='there',nora='rest',gull='fly',sanderlings='run')
FIND=dict(water=lavender,home=key,money=rule,ticket=ticket)

def boxes(D):
    S,R,l,(nx,ny,nz)=D['sheet'],D['roll'],D['lantern'],D['name']; q=.55 if D['w']>500 else .5
    return [(S[0]-S[2]/2,S[1]-S[3]/2,S[0]+S[2]/2,S[1]+S[3]/2),(R[0]-R[2]/2,R[1]-R[3]/2,R[0]+R[2]/2,R[1]+R[3]/2),(l[0]-20*l[2],l[1]-68*l[2],l[0]+20*l[2],l[1]+8*l[2]),((16,50,374,130) if D['w']<500 else (60,50,730,230)),(D['gull'][0]-D['gull'][2]*.8,D['gull'][1]-D['gull'][2]*.5,D['gull'][0]+D['gull'][2]*.5,D['gull'][1]+D['gull'][2]*.5)]
def field(D):
    """where the thirty-one stand: found once, kept in a file, so that every print of a form agrees"""
    f=os.path.join(HERE,f"field-{D['w']}.json")
    if os.path.exists(f): return json.load(open(f))
    u=D['w']/390 if D['w']<500 else 1.75; big=[D['first'],D['second'],D['third']]+[(x-D['rl']*.3,y+D['rl']*.3,D['rl']*.95) for x,y,_ in D['run']]; lines=[np.float32(curve(p,10)) for p,_,_ in D['lines']]+[np.float32(curve(p,10)) for p in D['steps']]; hx,hy=D['rake']; lines.append(np.linspace(hx,hy,20)); pts=[]; tide=np.float32(curve(D['tide'],10))
    X0,Y0,X1,Y1=D['field']; best=None; bx=boxes(D)
    for att in range(700):
        rnd=random.Random(100+att); pts=[]; miss=0
        for kd,names in KINDS:
            for i,nm in enumerate(names.split()):
                r=D['R'][kd]*rnd.uniform(.86,1.16); r=r*1.15 if nm=='hedge' else r; got=None
                for _ in range(1500):
                    x0,y0,x1,y1=D['over'] if kd=='over' else (X0,Y0,X1,Y1); x,y=rnd.uniform(x0+r,x1-r),rnd.uniform(y0+r,y1-r)
                    ex=r*1.1 if kd=='way' else 0
                    if any(math.hypot(x-a,y-c)<r+q*1.0+(6*u if q>40 else 4*u) for a,c,q in big) or any(math.hypot(x-p[0],y-p[1])<r+p[2]+3.4*u or (p[4]=='way' and p[0]-p[2]*5.5<x+r and x-r<p[0] and abs(y-p[1]-p[2]*.5)<r+p[2]*.6) or (kd=='way' and x-r*5.5<p[0]+p[2] and p[0]-p[2]<x and abs(p[1]-y-r*.5)<p[2]+r*.6) for p in pts): continue
                    if kd=='way' and (x-r*5.5<X0-r or any(math.hypot(x-r*g-a,y+r*g*.16-c)<q+3 for a,c,q in big for g in (1.5,3,4.5,5.5,6.8))): continue
                    if any(np.hypot(*(l-np.float32([x,y])).T).min()<r+5.5*u for l in lines[:3]) or any(np.hypot(*(l-np.float32([x,y])).T).min()<r+8*u for l in lines[2:]) or np.hypot(*(tide-np.float32([x,y])).T).min()<r+(14 if kd=='over' else 34)*u*.8: continue
                    if any(X-r-6*u<x<A+r+6*u and Y-r-6*u<y-(r if kd=='way' else 0)<C+r+6*u+(r if kd=='way' else 0) for X,Y,A,C in bx): continue
                    got=[x,y,r,nm,kd]; break
                if got: pts.append(got)
                else: miss+=1
        if best is None or miss<best[0]: best=(miss,pts)
        if miss==0: break
    print(D['w'],'trees',len(best[1]),'missing',best[0],'try',att); json.dump(best[1],open(f,'w')); return best[1]

def her_at(D):
    '''where her body lies, without drawing it'''
    (ax,ay),w,k=D['nora'],D['way'],D['nk']; n=math.hypot(*w); f=(w[0]/n,w[1]/n); r=(-f[1],f[0]); return (lambda a,s_,z=0:(ax+(f[0]*a+r[0]*s_)*k,ay+(f[1]*a+r[1]*s_-LEAN*z)*k)),k,f,None,(lambda a,s_,z:(a,s_,z))
def picture(form,night=False,px=1,show=ALL,words=True,move=(0,0,0)):
    """-> the print as an array. show: which living things are there, in which state; move: which print of nora, gull, sanderlings"""
    D=PHONE if form=='phone' else DESK; W=D['words']; k=1 if form=='phone' else 1.62; has=show.get; J=lambda w:('Josefin Sans',w)
    b=Beach(D['w'],D['h'],px,lamp=D['lamp'] if night else None); b.tide(D['tide'],last=34*min(k,1.4))
    for i,(x,y,r,nm,kd) in enumerate(field(D)): tree(b,x,y,r,nm,kd,200+i)
    for i,(p,sd,bg) in enumerate(D['lines']): wrack(b,None,p,sd,k**.6,1,bg)
    for p in D['steps']: prints(b,p,24*k,.80*k,7.5*k)
    tracks(b,D['birdwalk'],11*k**.7,k=k**.7)
    if has('first'): crown_big(b,*D['first'],11,True,a0=124,a1=374)
    if has('second'): crown_big(b,*D['second'],22)
    if has('third'): crown_big(b,*D['third'],31)
    if has('name'): x,y,z=D['name']; b.carve("Nora's search",J(700),z,x,y,d=4.2*k**.5,align='middle' if form=='phone' else 'left')
    if has('nora') and has('first'):                               # the lines her twig has just drawn
        q_=type('q',(),{})(); q_.her=her_at(D); t=her_twig(q_,D['twig'],D['nk'])[0]; x,y,r=D['first']; a=math.degrees(math.atan2(t[1]-y,t[0]-x)); b.groove([lobed(x,y,r,11,9,.085,a+(i*2),130,off=-i*4.2*k) for i in range(4)],.95*k**.7,2.2)
    b.ripple(D['still'],8.5*k**.7)
    rake(b,*D['rake'],half=12*D['rs'],size=D['rs']); lantern(b,D['lantern'][0],D['lantern'][1],D['lantern'][2])
    for f,x,y,a,l in D['stray']: f(b,None,x,y,a,l)
    if D['flask']: flask(b,None,*D['flask'])
    for i,n in enumerate(FIND):
        if has(n): x,y,z=D['row'][i]; FIND[n](b,None,x,y,D['turns'][i],z)
    S=D['sheet']; sk=D['sk']
    if has('sheet'): clipboard(b,None,*S,sk)
    if has('all'): roll(b,None,*D['roll'])
    if has('nora'): 
        nora(b,D['nora'],D['way'],D['nk'],move[0]); mv=(0,-3.2,3.0)[move[0]]
        tip,tail=her_twig(b,D['twig']+mv*.5,D['nk']); lies(b,ribbon([tip,tail],2.6*k,1*k),1.5*k)
    if has('gull'): fl=(.0,.55,-.5)[move[1]]; x,y,z=D['gull']; gull(b,None,x,y,z,D['gt'],fl,38*k)
    if has('sanderlings'):
        run=[(x+(0,7,-5)[(move[2]+i)%3]*k,y+(0,2.5,-3)[(move[2]+i)%3]*k,a+(0,10,-14)[(move[2]+i)%3]) for i,(x,y,a) in enumerate(D['run'])]
        for q in run: sanderling(b,None,q[0],q[1],D['rl'],q[2])
    s=Lit(D['w'],D['h'],px=px,seed=3,inks=INKS if not night else NIGHTINKS,light=(1,-.16)); s.n=0; b.paint(s)
    N=lambda i: setattr(s,'n',1000*i)                              # each thing keeps its own chances, whatever else is there
    N(1)
    for i,(p,sd,bg) in enumerate(D['lines']): wrack(b,s,p,sd,k**.6,1,bg)
    for f,x,y,a,l in D['stray']: f(b,s,x,y,a,l)
    N(2)
    for x,y,h,q in getattr(b,'twigs',[]): s.at(b,x,y,.03); twig(b,s,x,y,h,q)
    s.at(None); N(3)
    if D['flask']: s.at(b,D['flask'][0],D['flask'][1]); flask(b,s,*D['flask']); s.at(None)
    for i,n in enumerate(FIND):
        N(10+i)
        if has(n): x,y,z=D['row'][i]; s.at(b,x,y); FIND[n](b,s,x,y,D['turns'][i],z); s.at(None)
    N(20)
    if has('sheet'): clipboard(b,s,*S,sk); paper(s,has('sheet'),S[0],S[1],S[4],S[2],S[3],sk,b); clip(b,s,*S,sk)
    N(30)
    if has('all'): roll(b,s,*D['roll'])
    N(40)
    if has('nora'): nora_lines(b,s,tip,tail)
    N(50); lantern_top(s,D['lantern'][0],D['lantern'][1],night,0,D['lantern'][2],b)
    N(60)
    if has('sanderlings'):
        for i,q in enumerate(run): sanderling(b,s,q[0],q[1],D['rl'],q[2],(move[2]+i)%2)
    N(70)
    if has('gull'): gull(b,s,x_:=D['gull'][0],D['gull'][1],D['gull'][2],D['gt'],fl)
    N(80)
    if has('name'): x,y,z=D['name']; s.words("Nora's search",J(700),z,x,y,'#3a2450' if not night else '#ffe3a8','middle' if form=='phone' else 'left')
    if words:
        for n,(x,y,w,z) in W.items():
            if n not in TEXT: continue
            wt,al=STYLE[n]; al='left' if form!='phone' and n=='line' else al; c=INK if not night or n in DARKWORDS else NIGHTINK; rows=['']
            for u in TEXT[n].split():
                if n=='task' and rows[-1] and ImageFont.truetype(font('Josefin Sans',wt),200).getlength(rows[-1]+' '+u)*z/200>w: rows.append('')
                rows[-1]=(rows[-1]+' '+u).strip()
            for i,l in enumerate(rows): s.words(l,J(wt),z,x+(w/2 if al=='middle' else 0),y+z*(.875+i*(1.12 if n=='task' else 1.25)),c,al)
    return s.pull()

if __name__=='__main__':
    t0=time.time(); px=int(sys.argv[1]) if len(sys.argv)>1 else 1
    if '--all' in sys.argv: import pieces; pieces.make(sys.argv[3],px,sys.argv[4:] or ['phone','desk','phone-night','desk-night'])
    else: im=picture('desk' if 'desk' in sys.argv else 'phone','night' in sys.argv,px); cv2.imwrite(sys.argv[2],(im[...,::-1]*255+.5).astype(np.uint8)); print(sys.argv[2],round(time.time()-t0,1),'s')
