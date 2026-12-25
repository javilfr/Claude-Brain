"""The map, drawn so that a thumb hits every town: the true coast, let out like a cloth where the towns stand close (each town keeps its place on its coast); far Norway and Scotland on a small true chart laid on the sea."""
from places2 import *
from PIL import Image
import cv2, functools
BASE='/tmp/nora/views/where/base/map.'
JOBS=[FACTS[i] for i in ORDER]
PT=json.load(open(BASE+'json'))['point']
def raw(la,lo):
    p=PT; a,b,a0,b0=map(math.radians,(la,lo,p['lat0'],p['lon0'])); k=p['k']*p['R']*math.sqrt(2/(1+math.sin(a0)*math.sin(a)+math.cos(a0)*math.cos(a)*math.cos(b-b0))); return p['x0']+k*math.cos(a)*math.sin(b-b0),p['y0']-k*(math.cos(a0)*math.sin(a)-math.sin(a0)*math.cos(a)*math.cos(b-b0))
def slug(t): return t.lower().replace('ö','oe').replace('ü','ue').replace(' ','-')
def towns():
    T={}
    for j in JOBS: T.setdefault(j['city'],[]).append(j)
    return {c:dict(raw=raw(J[0]['where']['lat'],J[0]['where']['lon']),jobs=J) for c,J in T.items()}
FAR=('Trondheim','Bergen','Oslo','Edinburgh')
SECOND=('Rotterdam','Ghent','Antwerp','Amsterdam','Utrecht','Apeldoorn','Eindhoven','Nijmegen','Leipzig','Berlin','Potsdam','Hannover')
LEFT=dict(phone={'Aarhus':0,'Ribe':1,'Esbjerg':1,'Kiel':0,'Rotterdam':1,'Ghent':1,'Antwerp':0,'Amsterdam':1,'Utrecht':0,'Apeldoorn':0,'Eindhoven':0,'Nijmegen':0,'Leipzig':1,'Berlin':1,'Potsdam':1,'Rostock':1,'Malmö':0,'Copenhagen':0,'Hannover':1,'Gothenburg':1,'Aalborg':1,'Vejle':0,'Hamburg':0},
 desk={'Ribe':1,'Esbjerg':1,'Aalborg':1,'Rotterdam':1,'Ghent':1,'Amsterdam':1,'Copenhagen':0,'Vejle':1,'Potsdam':1,'Gothenburg':0,'Utrecht':0,'Berlin':0,'Leipzig':0})
def tag_size(v,c,J):
    """the paper a town's words stand on: width, height"""
    if not v.desk: return max(wide(c,B9,16)+18,72,132 if c=='Bremen' else 0,max([wide(hours(j['where']['train_hours']),B7,13.5) for j in J if j['where'].get('train_hours')] or [0])+18),39
    return max(max(wide(j['company'],B9,15),wide(c+', '+(hours(j['where']['train_hours']) if j['where'].get('train_hours') else 'home'),B7,13)) for j in J)+24,38
def box_of(v,c,t):
    """what one town takes round its spot: x0, y0, x1, y1"""
    w,h=t['tag']; n=len(t['jobs']); L=t['left']
    if not v.desk:
        if n==1: a,b,q,d=-16,-34,16+w,20
        else: W=max(w,44*n); a,b,q,d=-16,-34,W-12,55
    else: a,b,q,d=-15,-45,18+w,-27+41*n+4
    if c=='Bremen' and v.desk: b-=30
    return (-q,b,-a,d) if L else (a,b,q,d)
@functools.lru_cache(4)
def layout(key):
    """key: desk, or one of the two sheets of the phone, p1 the Danish and north German coast, p2 Holland and inland. Gives towns, names, the cloth, how well it went"""
    desk=key=='desk'; v=V(desk); T=towns(); N=[c for c in T if c not in FAR and (desk or (c in SECOND)==(key=='p2'))]
    A,(sx,sy),(ox,oy),top,bot,lim=dict(desk=((1235,800),(1.10,.98),(560,6),20,884,(470,1434)),p1=((1500,830),(1.03,1.22),(4,158),124,822,(5,385)),p2=((1240,1350),(.50,1.62),(50,30),14,462,(14,376)))[key]; S0={c:((T[c]['raw'][0]-A[0])*sx+ox,(T[c]['raw'][1]-A[1])*sy+oy) for c in N}
    if key=='p2': S0={c:(np.interp(T[c]['raw'][0],[1240,1480,1640,1960],[56,240,300,384]),y) for c,(x,y) in S0.items()}
    for c in T: T[c]['left']=bool(LEFT[v('phone','desk')].get(c,0)); T[c]['tag']=tag_size(v,c,T[c]['jobs'])
    P={c:list(p) for c,p in S0.items()}
    E=[(a,b) for a in N for b in N if a<b]; near={(a,b) for a,b in E if math.dist(S0[a],S0[b])<v(150,260)}
    for it in range(4000):
        g=.02 if it<3200 else .0
        for a,b in near:                                    # what lies north stays north, what lies east stays east
            dx,dy=S0[b][0]-S0[a][0],S0[b][1]-S0[a][1]; ex,ey=(P[b][0]-P[a][0])-dx,(P[b][1]-P[a][1])-dy
            for i,e in((0,ex),(1,ey)): P[a][i]+=e*g*.35; P[b][i]-=e*g*.35
            for i,q in((0,dx),(1,dy)):                      # never past one another
                m=math.copysign(min(abs(q),v(8,14)),q)-(P[b][i]-P[a][i])
                if abs(q)>v(3,6) and m*q>0: P[a][i]-=m*.4; P[b][i]+=m*.4
        for a,b in E:
            A_,B_=box_of(v,a,T[a]),box_of(v,b,T[b]); m=v(3,5); ox=min(P[a][0]+A_[2],P[b][0]+B_[2])-max(P[a][0]+A_[0],P[b][0]+B_[0])+m; oy=min(P[a][1]+A_[3],P[b][1]+B_[3])-max(P[a][1]+A_[1],P[b][1]+B_[1])+m
            if ox>0 and oy>0:
                ca=[P[a][0]+(A_[0]+A_[2])/2,P[a][1]+(A_[1]+A_[3])/2]; cb=[P[b][0]+(B_[0]+B_[2])/2,P[b][1]+(B_[1]+B_[3])/2]
                if ox<oy*v(.7,1): d=ox*.3*(1 if S0[b][0]+cb[0]-P[b][0]>=S0[a][0]+ca[0]-P[a][0] else -1); P[a][0]-=d; P[b][0]+=d
                else: d=oy*.3*(1 if S0[b][1]>=S0[a][1] else -1); P[a][1]-=d; P[b][1]+=d
        for c in N:
            b=box_of(v,c,T[c]); P[c][0]=min(max(P[c][0],lim[0]-b[0]),lim[1]-b[2]); P[c][1]=min(max(P[c][1],top-b[1]),bot-b[3])
    bad=[(a,b) for a,b in E for A_,B_ in((box_of(v,a,T[a]),box_of(v,b,T[b])),) if min(P[a][0]+A_[2],P[b][0]+B_[2])-max(P[a][0]+A_[0],P[b][0]+B_[0])>1 and min(P[a][1]+A_[3],P[b][1]+B_[3])-max(P[a][1]+A_[1],P[b][1]+B_[1])>1]
    for c in N: T[c]['at']=tuple(P[c])
    src=np.array([T[c]['raw'] for c in N]); dst=np.array([P[c] for c in N]); X0,X1,Y0,Y1=src[:,0].min()-150,src[:,0].max()+140,src[:,1].min()-150,src[:,1].max()+150
    # the cloth: an even stretch, and the pull of each town on what lies round it
    M=np.c_[src,np.ones(len(src))]; aff=np.linalg.lstsq(M,dst,rcond=None)[0]; far=[]
    for t in np.linspace(0,1,9): far+=[(X0-160,lerp(Y0,Y1,t)),(X1+160,lerp(Y0,Y1,t)),(lerp(X0,X1,t),Y0-160),(lerp(X0,X1,t),Y1+160)]
    c_=np.vstack([src,far]); r=np.vstack([dst-M@aff,np.zeros((len(far),2))]); U=lambda d:d*d*np.log(d+1e-6)
    D=np.linalg.norm(c_[:,None]-c_[None],axis=2); n=len(c_); Q=np.zeros((n+3,n+3)); Q[:n,:n]=U(D)+np.eye(n)*v(60,60); Q[:n,n:]=np.c_[c_/1000,np.ones(n)]; Q[n:,:n]=Q[:n,n:].T; w=np.linalg.solve(Q,np.vstack([r,np.zeros((3,2))]))
    def warp(p): p=np.atleast_2d(np.asarray(p,float)); q=np.c_[p,np.ones(len(p))]@aff; d=np.linalg.norm(p[:,None]-c_[None],axis=2); return q+U(d)@w[:n]+np.c_[p/1000,np.ones(len(p))]@w[n:]
    G=np.stack(np.meshgrid(np.linspace(X0,X1,50),np.linspace(Y0,Y1,50)),-1); W=warp(G.reshape(-1,2)).reshape(50,50,2); a_,b_=np.diff(W,axis=1)[:-1],np.diff(W,axis=0)[:,:-1]; J=a_[...,0]*b_[...,1]-a_[...,1]*b_[...,0]
    for c in N: T[c]['dot']=tuple(warp(T[c]['raw'])[0])
    return T,N,warp,dict(bad=bad,fold=float((J<0).mean()),off=max(math.dist(T[c]['dot'],T[c]['at']) for c in N))
@functools.lru_cache(1)
def rings():
    m=np.asarray(Image.open(BASE+'png').convert('RGB'))[...,0]>127; m=cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_OPEN,np.ones((2,2),np.uint8)); C,hi=cv2.findContours(m,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE); L,H=[],[]
    for c,h in zip(C,hi[0]):
        if cv2.contourArea(c)<14: continue
        p=c[:,0].astype(float); n=len(p); 
        if n>12: k=2; p=sum(np.roll(p,i,0) for i in range(-k,k+1))/(2*k+1); p=p[::3 if n>60 else 2]
        (L if h[3]<0 else H).append(p)
    return m,L,H
# ------------------------------------------------------------ where the sheets lie
def sheets(v):                     # key -> x, y, width, height of the map itself
    return dict(far=(26,1358,338,288),p1=(0,112,390,724),p2=(9,866,372,470)) if not v.desk else dict(far=(40,176,414,350),desk=(0,0,1440,900))
def farpt(v,la,lo): x,y,w,h=sheets(v)['far']; X,Y=raw(la,lo); q=w/1190; return x+(X-790)*q,y+(Y-105)*q
def places(v):
    """every town: where its spot is, its paper, its posts, whether its words lie on the left"""
    O={}
    for key in(('desk',) if v.desk else ('p1','p2')):
        T,N,warp,_=layout(key); dx,dy=(0,0) if key!='p2' else (sheets(v)['p2'][0]-9,sheets(v)['p2'][1])
        for c in N: O[c]=dict(T[c],at=(T[c]['at'][0]+dx,T[c]['at'][1]+dy),sheet=key)
    T=towns()
    for c in FAR: O[c]=dict(T[c],at=farpt(v,T[c]['jobs'][0]['where']['lat'],T[c]['jobs'][0]['where']['lon']),left=c=='Bergen',tag=tag_size(v,c,T[c]['jobs']),sheet='far')
    for c,t in O.items():
        x,y=t['at']; b=box_of(v,c,t); w,h=t['tag']; n=len(t['jobs']); e=-1 if t['left'] else 1; t['tap']=[round(x+b[0],1),round(y+b[1],1),round(b[2]-b[0],1),round(b[3]-b[1],1)]
        if v.desk: t['posts']=[(x,y+41*i) for i in range(n)]; t['tags']=[(x+14 if e>0 else x-14-w,y-21+41*i,w,h) for i in range(n)]; t['home']=(x,y-34)
        elif c=='Bremen': t['posts']=[(x+46,y+2),(x+92,y+2)]; t['tags']=[(x-14,y+14,132,h)]; t['home']=(x,y)
        elif n>1: t['posts']=[(x+e*44*i,y+2) for i in range(n)]; t['tags']=[(x-14,y+14,max(w,44*n-12),h)]
        else: t['posts']=[(x,y+4)]; t['tags']=[(x+13 if e>0 else x-13-w,y-18,w,h)]
    return O
def pour(s,L,H,f,bound,v,seed,north,clear=()):
    """sea, coast, land and what grows on it. f: map points to the sheet; bound: x0,y0,x1,y1 of what is seen"""
    x0,y0,x1,y1=bound; r=random.Random(seed); inn=lambda q:q[:,0].max()>x0-20 and q[:,0].min()<x1+20 and q[:,1].max()>y0-20 and q[:,1].min()<y1+20
    s.area(box(x0,y0,x1-x0,y1-y0),lambda x,y:mix('#2a6aa4','#174a88',np.clip((y-y0)/(y1-y0)+.2*np.sin(x/80+y/110),0,1)),along=0,length=30); A=[q for q in (f(p) for p in L) if inn(q)]; B=[q for q in (f(p) for p in H) if inn(q)]
    rs=[]
    for i in range(int((x1-x0)*(y1-y0)/650)): x,y=r.uniform(x0,x1),r.uniform(y0,y1); w=r.uniform(5,16); rs.append(([(x-w,y),(x,y-1),(x+w,y+.6)],1.1,r.choice(('#6fa8cf','#3b7fb6','#174a80')),.3))
    s.strokes(rs); C=lambda q:[tuple(a) for a in q]
    for w,c in((15,'#3a86b8'),(8,'#74b9d6'),(3.4,'#cdeaf0')): [s.line(C(q)+[tuple(q[0])],w,c,smooth=False) for q in A]
    top,bot=north
    for q in A: s.area([(a+2,b+3) for a,b in q],'#123a6e',strength=.7); s.area(C(q),lambda x,y:mix(mix('#eef3ee','#b7cf96',np.clip((y-top)/(bot-top)*2,0,1)),'#ecd596',np.clip((y-top)/(bot-top)*2-.9+.2*np.sin(x/37+y/29),0,1)),along=-20,length=22,edge=.9,edge_colour='#2f5a5a')
    [s.area(C(q),'#4f9cc4',edge=.5,edge_colour='#2f6a8a') for q in B if len(q)>5]
def grow(s,m,f,n,bound,win,hills,clear,seed=4,k=1.):
    r=random.Random(seed); X=np.array([(r.uniform(win[0],win[2]),r.uniform(win[1],win[3])) for _ in range(n)]); ok=np.array([all(0<=int(a)+i<m.shape[1] and 0<=int(b)+j<m.shape[0] and m[int(b)+j,int(a)+i] for i in(-7,0,7) for j in(-7,0,4)) for a,b in X]); X=X[ok]; W=f(X); x0,y0,x1,y1=bound
    for (a,b),(x,y) in sorted(zip(X.tolist(),W.tolist()),key=lambda q:q[1][1]):
        if not(x0+4<x<x1-4 and y0+8<y<y1-3) or any(c-7<x<c+w+7 and d-6<y<d+h+9 for c,d,w,h in clear): continue
        h=9*k*r.uniform(.7,1.2); up=hills(a,b)
        if up==2 and r.random()<.75: s.area([(x-h*1.1,y+h*.5),(x-h*.2,y-h),(x+h*1.1,y+h*.5)],'#8fa6c0',edge=.5); s.area([(x-h*.55,y-h*.3),(x-h*.2,y-h),(x+h*.38,y-h*.2),(x,y-h*.35)],'#ffffff')
        elif up and r.random()<.6: s.area([(x-h*.32,y+h*.4),(x,y-h*.75),(x+h*.32,y+h*.4)],r.choice(('#4f7a5a','#6f9a5a','#3f6a58')),rough=.2); s.line([(x,y+h*.4),(x,y+h*.6)],1.1,'#5a4034')
        elif r.random()<.5: s.strokes([([(x-h*.5+i*3,y),(x+h*.4+i*3,y-1)],1.1,r.choice(('#b9a04e','#8fae5c','#c98a4a')),.3) for i in range(2)])
        elif r.random()<.5: s.area(oval(x,y-h*.4,h*.36,h*.34),r.choice(('#8fb05a','#6f9a52','#a9b85a')),edge=.4); s.line([(x,y-h*.1),(x,y+h*.3)],1.1,'#5a4034')
def paper_edge(s,x,y,w,h,d=6): s.area([(x-7-3,y-7+d),(x+w+7+d*1.4,y-7+d),(x+w+7+d*1.4,y+h+7+d),(x-7,y+h+7+d)],SH,soft=2.4,strength=.62,over=True); s.area(quad(x-7,y-7,w+14,h+14,1.2),'#fff6e2',along=1,edge=.8,edge_colour='#8f7f68')
def creases(s,x,y,w,h,nx,ny):
    for i in range(1,nx): a=x+w*i/nx; s.area(box(a,y,w/nx*.28,h),'#16305e' if i%2 else '#fff3d6',strength=.17,soft=4,over=True); s.line([(a,y),(a+.6,y+h*.5),(a,y+h)],1.2,'#f6eccf' if i%2 else '#3a5a7a',smooth=False)
    for i in range(1,ny): b=y+h*i/ny; s.line([(x,b),(x+w*.5,b+.6),(x+w,b)],1.1,'#f6eccf',smooth=False)
def house(s,x,y,k): s.area(oval(x,y-4,24*k,22*k),'#ffcf5a',soft=9,strength=.75,over=True,glow=s.night); s.area([(x-9*k,y+8*k),(x-9*k,y-6*k),(x,y-15*k),(x+9*k,y-6*k),(x+9*k,y+8*k)],'#c8402c',edge=1); s.line([(x-11*k,y-4*k),(x,y-16*k),(x+11*k,y-4*k)],2.6*k,'#fdf6ea',smooth=False); s.area(box(x-3*k,y-2*k,6*k,10*k),'#ffd061',edge=.6)
def put(s,f,x,y,w,h):              # one map cut to its sheet
    Q=[(x,y),(x+w,y),(x+w,y+h),(x,y+h)]; s.onto(Q,f,w,h)
def ground(s,v):
    m,L,H=rings(); O=places(v); S=sheets(v); tags=[t for o in O.values() for t in o['tags']]; near=lambda pad:tags+[(o['at'][0]-16,o['at'][1]-28,32,40) for o in O.values()]; hill=lambda a,b:2 if b<790 and a<1720 else 1 if b<1010 and a>1700 or b<900 else 0
    if v.desk:
        T,N,warp,_=layout('desk'); pour(s,[p for p in L if p[:,1].max()>640],[p for p in H if p[:,1].max()>640],warp,(0,0,1440,900),v,3,(20,560)); grow(s,m,warp,3600,(0,0,1440,900),(700,760,2020,1660),lambda a,b:1 if b<1010 and a>1700 else 0,near(0)+[(0,0,480,560)])
        s.area([(-5,-5),(476,-5),(474,122),(-5,122)],'#17407a',along=0,edge=.8); s.area([(-5,122),(474,122),(486,130),(-5,130)],SH,soft=3,strength=.5,over=True); s.line([(-5,112),(465,112),(465,-5)],1.6,'#e9c98a',smooth=False); boat(s,560,470,54); gulls(s,v,((700,330,10),(740,318,8),(600,240,9)))
    else:
        boards(s,v,812,('#93604c','#a56e50','#865a50','#b07c5c','#8c625a'),5,(40,52),frost=1.1,nails=(16,))
        x,y,w,h=S['p1']; s.area([(-5,y+h),(395,y+h-2),(395,y+h+14),(-5,y+h+13)],SH,soft=3,strength=.7,over=True); s.area([(-5,-5),(395,-5),(395,y+h+6),(-5,y+h+7)],'#fff6e2',edge=.8,edge_colour='#8f7f68')
        T,N,warp,_=layout('p1'); f=lambda p:warp(p)-np.array([x,y]); loc=lambda q:[(a-x,b-y,c,d) for a,b,c,d in q]; put(s,lambda t:(pour(t,L,H,f,(0,0,w,h),v,3,(-40,520)),grow(t,m,f,1100,(0,0,w,h),(1450,780,1960,1480),lambda a,b:1 if b<1010 and a>1700 else 0,loc(near(0)))),x,y,w,h); creases(s,x,y,w,h,3,3)
        s.area([(-5,-5),(395,-5),(395,y-3),(-5,y-2)],'#17407a',along=0); s.line([(-5,y-9),(395,y-9)],1.5,'#e9c98a'); s.area(box(-5,y-2,400,8),SH,soft=3,strength=.45,over=True); s.line([(-5,y-2),(395,y-2.5)],1.3,'#fff3d6')
        x2,y2,w2,h2=S['p2']; paper_edge(s,x2,y2,w2,h2); T,N,warp2,_=layout('p2'); g=lambda p:warp2(p)-np.array([9,0]); loc2=lambda q:[(a-x2,b-y2,c,d) for a,b,c,d in q]; put(s,lambda t:(pour(t,L,H,g,(0,0,w2,h2),v,5,(-300,360)),grow(t,m,g,900,(0,0,w2,h2),(1200,1330,1980,1640),lambda a,b:0,loc2(near(0)))),x2,y2,w2,h2); creases(s,x2,y2,w2,h2,3,2)
    x,y,w,h=S['far']; paper_edge(s,x,y,w,h); q=w/1190; e=lambda p:(np.atleast_2d(np.asarray(p,float))-np.array([790,105]))*q; put(s,lambda t:(pour(t,[p for p in L if len(p)>9],[p for p in H if len(p)>30],e,(0,0,w,h),v,8,(0,h*1.15)),grow(t,m,e,v(330,420),(0,0,w,h),(800,110,1970,1120),hill,[(a-x,b-y,c,d) for a,b,c,d in near(0)],k=.8)),x,y,w,h); creases(s,x,y,w,h,2,2)
    if not v.desk: boat(s,40,300,30); gulls(s,v,((52,500,7),(70,490,6))); boat(s,x+70,y+196,24)
    v.say('far','the far ones, drawn smaller',v(14,15),v(38,54),v(1376,198),190,'#fff6e0',weight=700)
    for c,o in O.items():
        X,Y=o['at']; s.area(oval(X,Y+2,v(4,4.6)),'#e2472c',edge=1,edge_colour='#fdf6ea')
        for n,(a,b,w_,h_) in enumerate(o['tags']):
            k=type(s).dusk; lamplit(s,.7); r=random.Random(len(c)+n); q=[(a+r.uniform(-.6,.6),b+r.uniform(-.8,.8)),(a+w_,b+r.uniform(-.8,.8)),(a+w_+r.uniform(-.6,.6),b+h_),(a,b+h_+r.uniform(-.8,.8))]; s.area([(u+2.5,z+3) for u,z in q],SH,strength=.55,over=True,soft=1); s.area(q,'#fdf4de',along=1,edge=.7,edge_colour='#7a6a5a'); s.__dict__.pop('dusk',None)
        if c=='Bremen': house(s,*o['home'],v(1.05,1.0))
    c='#fff6e0'; v.say('title','Where they are',v(33,40),v(20,64),v(62,66),v(270,400),c); v.say('under','from Bremen, by train',v(18,20),v(20,66),v(90,96),v(250,390),c,weight=700)
    if not v.desk:
        lamplit(s,.7); q=quad(20,1672,350,72,1.5); s.area([(a+5,b+5) for a,b in q],SH,strength=.55,soft=1.6,over=True); s.area(q,'#fdf4de',along=1,edge=.8); pebble_(s,v,24,1678,11); s.__dict__.pop('dusk',None); v.say('chosen','Marsk, Ribe',20,38,1702,316,NAVY); v.say('hours','5 h 15 min by train',16,38,1726,316,'#a8361f',weight=700)
def words(v):
    O=places(v); out=[]
    for c,o in O.items():
        for n,(j,p) in enumerate(zip(o['jobs'],o['posts'])):
            out.append((f"pile.{j['st']}",(p[0],p[1]+4)))
            if v.desk: a,b,w,h=o['tags'][n]; hrs=hours(j['where']['train_hours']) if j['where'].get('train_hours') else 'home'; v.say('name.'+j['id'],j['company'],15,a+8,b+17,w-10,NAVY); v.say('hours.'+j['id'],c+', '+hrs,13,a+8,b+32,w-10,'#a8361f',weight=700)
        if not v.desk:
            a,b,w,h=o['tags'][0]; j=o['jobs'][0]; v.say('town.'+slug(c),c,16,a+7,b+17,w-9,NAVY); v.say('hours.'+slug(c),hours(j['where']['train_hours']) if j['where'].get('train_hours') else 'home',13.5,a+7,b+33,w-9,'#a8361f',weight=700)
    out.sort(key=lambda q:q[1][1])
    pl=dict(jobs={},towns={},home=[round(a,1) for a in O['Bremen']['home']])
    for c,o in O.items():
        pl['towns'][slug(c)]=dict(name=c,at=[round(a,1) for a in o['at']],tap=o['tap'],jobs=[j['id'] for j in o['jobs']],sheet=o['sheet'])
        for n,(j,p) in enumerate(zip(o['jobs'],o['posts'])):
            a,b,w,h=o['tags'][n if v.desk else 0]; tap=[round(q,1) for q in ((min(a,p[0]-15),b-3,max(a+w,p[0]+15)-min(a,p[0]-15),max(h+4,44 if not v.desk else 40)) if v.desk or len(o['jobs'])==1 else (p[0]-22,p[1]-30,44,44))]; pl['jobs'][j['id']]=dict(pile=[round(p[0],1),round(p[1]+4,1)],town=[round(q,1) for q in o['at']],tap=tap)
    return out,pl
