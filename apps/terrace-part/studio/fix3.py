P='/tmp/plants/art/make/'; t=open(P+'plants.py').read(); u=open(P+'phone.py').read()
def r(a,b):
    global t
    assert a in t,a[:70]; t=t.replace(a,b)
def q(a,b):
    global u
    assert a in u,a[:70]; u=u.replace(a,b)
# two passes: 'shade' lays only what lies on floor and wall, 'body' only what stands, 'all' both (for a piece)
r("class View:\n    def __init__(v,s,e):\n        v.s,v.e=s,e;","""class Nothing:
    def __getattr__(o,k): return lambda *a,**b:None
class View:
    def __init__(v,s,e,mode='all'):
        v.s,v.e,v.mode,v.real=(Nothing() if mode=='shade' else s),e,mode,s;""")
r("        for g in getattr(P,'geoms',[P]):\n            if g.geom_type=='Polygon' and g.area>3: v.s.area","        if v.mode=='body': return\n        for g in getattr(P,'geoms',[P]):\n            if g.geom_type=='Polygon' and g.area>3: v.real.area")
# the light through the bottle has the bottle's own shape
a=t.index("        lim=B(-20"); b=t.index("    f=v.at(at); K=lambda"); t=t[:a]+"""        lim=B(-20,-60,420,WALL_Y-1) if at[1]<WALL_Y else B(-20,-60,420,WALL_Y+60); g=lambda q:Polygon([(x+n[0]*-u*k+d[0]*w*k*1.55,y+n[1]*-u*k+d[1]*w*k*1.55) for u,w in q]).buffer(.3).intersection(lim)
        for q,c,op in ((curve([(-9,-1),(9,-1),(10.5,6),(10,17),(6,23),(3,27),(3,38),(-3,38),(-3,27),(-6,23),(-10,17),(-10.5,6)],5,True),'#2c50de',.78),(curve([(-5,4),(4,3),(6,10),(5,17),(1,24),(-4,20),(-7,12)],5,True),'#5c98ff',.85),(curve([(-3,6),(0,6),(2,12),(1,19),(-2,17),(-4,11)],5,True),'#d9efff',.95),(curve([(-.9,26),(.9,26),(.8,35),(-.8,35)],4,True),'#a5d0ff',.9)): v.flat(g(q),c,z+.2,op=op,size=2.6)
"""+t[b:]
r(",saucer=20,bloom=True)",",saucer=20)"); r("(sg*(W-.07),z-.19)","(sg*(W-.15),z-.165)")
# petals first, then its bottle
a=t.index("    if dry: bottle(v,(X+bot[0]"); b=t.index("\n",a)+1; bot=t[a:b].replace("1.05)","1.3)"); t=t[:a]+t[b:]; r("R.uniform(-30,30,k))\n","R.uniform(-30,30,k))\n"+bot); r("def star(","\ndef star(")
r("bot=(28,-45)","bot=(24,-48)")
a=u.index("    b=[U([(-15,20)"); b=u.index("    P=unary_union([q.buffer(.3) for q in b])"); u=u[:a]+'''    b=[U([(-13,20),(-14,95),(-18,134),(-9,146),(0,148),(9,146),(18,134),(14,95),(13,20)]),Polygon([(-4.5,144),(4.5,144),(4.5,160),(-4.5,160)]),U([(-8,158),(-9,167),(-6,174),(6,174),(9,167),(8,158),(0,154)]),U([(-25,168),(-10,170),(10,170),(25,168),(20,165),(0,166),(-20,165)]),Polygon([(-10.5,168),(-9,183),(-3,185),(3,183.5),(9,183),(10.5,168)]),
       r_([(-14,139),(-28,133),(-45,142)],9,6),r_([(14,140),(28,122),(14,102)],8.5,6),Polygon([(-58,104),(-34,104),(-36,125),(-56,125)]),r_([(-55,124),(-52,139),(-45,142),(-39,138),(-37,124)],2.8),r_([(-57,109),(-67,116),(-76,130)],4.6,3.2),Polygon([(-81,127),(-74,134),(-71,130),(-78,123)])]
'''+u[b:]
q("def man(v,px,py,k=1.5)","def man(v,px,py,k=.92,w=.74)"); q("n[0]*u*1.1","n[0]*u*w"); q("n[1]*u*1.1","n[1]*u*w"); q("size=3.5,along=-30","size=2.5,along=-30"); q("man(v,112,712)","man(v,142,716)")
q("    for k in ORDER: draw(v,k)\n","    v1,v2=View(s,v.e,'shade'),View(s,v.e,'body')\n    for w in (v1,v2):\n        for k in ORDER: draw(w,k)\n")
open(P+'plants.py','w').write(t); open(P+'phone.py','w').write(u)
