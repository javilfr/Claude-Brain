import re
P='/tmp/plants/art/make/'; t=open(P+'plants.py').read(); u=open(P+'phone.py').read()
def r(a,b):
    global t
    assert a in t,a[:70]; t=t.replace(a,b)
def q(a,b):
    global u
    assert a in u,a[:70]; u=u.replace(a,b)
r("prof[-1][0]*1.75,prof[-1][0]*1.4","prof[-1][0]*1.5,prof[-1][0]*1.3")
# aloe: broader, more of a living green
r("bot=(20,-52)","bot=(-6,-60)"); r("l=(35+i*.75","l=(40+i*.8"); r("5.4 if dry else 7.6","8.4 if dry else 10")
r("(('#6d4a45','#7c5b45','#8a7a4c'),('#a06a4c','#a98656','#a7a063'),('#d08f62','#d3b070','#cdc584'))","(('#5f5a3c','#6e5540','#586641'),('#94904f','#a5834f','#8a9a5a'),('#c9bd72','#d6aa6c','#bccb86'))")
# lemon tree: smaller pot, longer stem
r("r,h=29,44; tw,lf=[],[]","r,h=26,38; tw,lf=[],[]"); r("trunk=curve([(0,h),(2.5,62),(-1,82)])","trunk=curve([(0,h),(3,66),(-1,94)])")
r("((158,34,-1,80),(132,44,-1,82),(104,47,-1,82),(74,46,-1,82),(46,44,0,82),(20,33,0,80),(176,25,-1,76),(4,22,0,76))","((160,36,-1,92),(134,46,-1,94),(104,50,-1,94),(74,48,-1,94),(46,47,0,94),(20,36,0,92),(178,27,-1,88),(4,25,0,88))")
r("if R.random()<.8: q=way","if R.random()<.88: q=way"); r("sun(x,z-112,46,46)","sun(x,z-124,46,46)"); r("x,z=-19,79;","x,z=-17,83;"); r("bot=(-40,-42)","bot=(-42,-44)")
a=t.index("    s.area(f(curve([(x-6,z+1)"); b=t.index(",'#ffce1a',round=1"); t=t[:a]+"    s.area(f(np.array([(x,z)])+1.3*curve([(-6,1),(-4.4,6),(0,7.6),(4.6,6),(6,0),(4.4,-6),(1.2,-8.4),(0,-10.4),(-1.4,-8.4),(-4.8,-5.4)],4,True))"+t[b:]
r("s.line(f([(x+3,z+17),(x+1,z+11),(x,z+6)])","s.line(f([(x+3,z+19),(x+1,z+14),(x,z+9)])"); r("way(x+1,z+8,-25,10,.6)","way(x+1,z+10,-25,11,.6)")
# bird of paradise: upright paddles
r("r,h=22,30; L_=[]","r,h=18,27; L_=[]")
r("((128,46,40),(54,44,40),(117,62,44),(64,60,42),(107,74,46),(75,72,46),(97,84,44),(86,66,44))","((119,44,38),(60,48,40),(111,64,44),(68,64,44),(104,80,46),(77,80,46),(95,92,42),(88,62,42))"); r("14.5 if not dry else 9","16 if not dry else 10")
# the monstera leaf: a broad heart, five fingers a side, deep slits
a=t.index("def monstera_leaf"); b=t.index("def monstera(v"); t=t[:a]+'''def monstera_leaf(w,hang,turn,R):
    "a broad heart cut into fingers: deep slits that run in from the edge towards the rib"
    def side(sg):
        o=[(sg*.10,.16),(sg*.34,.20),(sg*.52,.06)]
        for i,(z,W) in enumerate(((-.02,.62),(-.22,.66),(-.43,.62),(-.64,.50),(-.83,.33))):
            o+=[(sg*W,z-.05),(sg*(W+.02),z-.13),(sg*(W-.07),z-.19)]
            if i<4: o+=[(sg*.17,z-.055),(sg*.16,z-.085)]
        return o
    q=np.array([(0,0)]+side(1)+[(0,-1.12)]+side(-1)[::-1])*w*(1-.12*hang,1); a=rad(turn); return q@np.array([[math.cos(a),math.sin(a)],[-math.sin(a),math.cos(a)]])
'''+t[b:]
r("((74,158,24,40,-30),(84,24,24,40,26),(104,150,30,44,-34),(118,32,26,43,30),(138,142,26,42,-22),(150,46,22,38,24),(164,112,22,36,-10))","((86,150,26,34,-34),(98,28,24,34,30),(122,152,30,38,-30),(140,30,27,38,32),(160,140,22,36,-24),(172,62,20,33,20))"); r("t*(.35 if dry else 1.6)","t*(.8 if dry else 1.7)"); r("new=i==6","new=i==5"); r("(3,168)]); s.line(f(st_)","(3,176)]); s.line(f(st_)"); r("(z0-h)/136","(z0-h)/144")
r("1.5 if dry else .5); s.line(f(q),1.8*m","1.2 if dry else .4); s.line(f(q),1.8*m"); r("k=len(g)//2; s.area(f(np.concatenate([[c0],g[k:]])),c[1]","k=len(g)//2; s.area(f(np.concatenate([[c0],g[k:]])),c[1],under=True")
r("u=c0*(1-j)+tip*j; s.area(f(ov(u[0]+3.4,u[1],1.1,1.9)),'#1f3b4e',gaps=0); s.area(f(ov(u[0]-3.4,u[1],1.1,1.9)),'#1f3b4e',gaps=0)","u=c0*(1-j)+tip*j; s.line(f([u,u+(9*(1-j*.6),-1.5)]),.7*m,'#b9d68c'); s.line(f([u,u+(-9*(1-j*.6),-1.5)]),.7*m,'#b9d68c')")
r("bot=(16,-22)","bot=(28,-45)")
# places
q("'strelitzia':(32,278,0),'geranium':(4,177,92),'lavender':(4,232,92)","'strelitzia':(37,282,0),'geranium':(-6,176,91),'lavender':(-6,231,91)"); q("'lemon':(150,232,0),'aloe':(236,186,16),'can':(200,128,16)","'lemon':(160,230,0),'aloe':(230,188,16),'can':(164,126,0)")
a=u.index("def man("); b=u.index("def sparrow"); u=u[:a]+'''def man(v,px,py,k=1.5):
    "his long shadow with hat and can; px, py: where the crown of the hat falls; he himself stands beyond the lower edge"
    U=lambda q:Polygon(curve(q,5,True)); r_=lambda q,a,b=None:Polygon(ribbon(curve(q),a,b))
    b=[U([(-15,20),(-15,95),(-19,136),(-9,147),(0,149),(9,147),(19,136),(15,95),(15,20)]),Polygon([(-5,144),(5,144),(5,158),(-5,158)]),U([(-8.5,156),(-9,166),(-7,174),(7,174),(9,166),(8.5,156)]),U([(-23,165),(-10,169),(10,169),(23,165),(20,163),(0,165),(-20,163)]),Polygon([(-10.5,167),(-8.5,181),(-3,183),(3,181.5),(8.5,181),(10.5,167)]),
       r_([(-16,140),(-34,124),(-46,108)],9,7),r_([(16,140),(32,120),(16,98)],9,7),Polygon([(-60,72),(-34,72),(-36,95),(-58,95)]),r_([(-57,94),(-54,109),(-40,109),(-37,94)],3),r_([(-59,77),(-70,85),(-80,101)],5,3.4),Polygon([(-85,97),(-77,105),(-74,101),(-82,93)])]
    P=unary_union([q.buffer(.3) for q in b]); d,n=v.d,v.n; X,Y,_=v.e.on(px,py); x,y=X-d[0]*183*k,Y-d[1]*183*k; f=lambda u,z:(x+n[0]*u*1.1+d[0]*z*k,y+n[1]*u*1.1+d[1]*z*k)
    Q=Polygon([f(*q) for q in P.exterior.coords]); H=[Polygon([f(*q) for q in h.coords]) for h in P.interiors]; Q=Q.difference(unary_union(H)) if H else Q
    v.flat(Q.intersection(B(0,20,STEP[0]-1,320)),'#74304f',.2,op=.78,size=3.5,along=-30)
'''+u[b:]
q("v.s.bird('sparrow',x,y,w*m)","v.s.bird('sparrow',x,y,w*m,flip=True)")
q("m=v.e.size(at); T=lambda q:np.asarray(q)@np","m=v.e.size(at); T=lambda q:.72*np.asarray(q)@np")
a=u.index("def tap("); b=u.index("def draw("); u=u[:a]+'''def tap(v,at,k=1.7):
    f0=v.at(at); f=lambda q:f0(np.asarray(q,float)*k); s=v.s; m=v.m*k; v.flat(Polygon(ov(at[0]+17,at[1]+2,20,15,3,.25)),'#6d2a2c',.1,op=.7)
    s.line(f([(6,-5),(15,-10)]),3*m,'#8d97d6'); s.line(f(curve([(-3,5),(4,5),(8,2),(8,-5)])),4*m,'#a8742c'); s.line(f(curve([(-3,6),(4,6),(7,3)])),1.4*m,'#f3d285'); s.line(f([(3,6),(3,11)]),2*m,'#a8742c'); s.line(f([(-2,11.5),(8,11.5)]),2.6*m,'#c5281f'); s.area(f(ov(-3,5,2,4)),'#8a5a26',gaps=0); s.area(f(ov(8,-9,1,1.7)),'#bfe4ff',gaps=0)
'''+u[b:]
q("tap(v,92,50); man(v,40,-86)","tap(v,(1,166,24)); man(v,112,712)")
q("shears(v,(262,112,16)); sparrow(v,(92,112,0),15)","shears(v,v.e.on(338,778,16)); sparrow(v,v.e.on(236,768,16),13)")
open(P+'plants.py','w').write(t); open(P+'phone.py','w').write(u)
