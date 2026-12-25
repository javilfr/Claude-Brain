p='/tmp/plants/art/make/studies.py'; t=open(p).read()
def r(a,b,n=1):
    global t
    assert a in t,a[:60]; t=t.replace(a,b)
r("W=400.; T=380.","W=400.; T=322.")
r("def flat(v,P,c,z=0,**k):","def flat(v,P,c,z=0,**k):\n        k.setdefault('size',7)")
r("def wall(v,P,c,**k):","def wall(v,P,c,**k):\n        k.setdefault('size',7)")
# light through the bottle: clear, short, broken
a=t.index("        for a,w0,w1,c in ((78"); b=t.index("    def terrace"); t=t[:a]+"""        for a,w0,w1,c,op in ((64,8,12,'#3558d8',.62),(56,4,7,'#7fb0ff',.8),(30,1.5,3,'#f0f6ff',.9),(60,1.2,2.4,'#f0f6ff',.8)):
            q=[(x+d[0]*u+n[0]*w,y+d[1]*u+n[1]*w) for u,w in ((8,-w0),(a*.6,-w1),(a,-w1*.4),(a*.94,w1*.5),(a*.5,w1),(8,w0))]; v.flat(Polygon(q).intersection(B(-20,-300,500,W+70)),c,z,gaps=.02,op=op,size=3)
"""+t[b:]
# the room first, then the wall round the door
a=t.index("        s.area(p([(0,W,0),(420,W,0),(420,W,T),(0,W,T)])"); b=t.index("    def rail"); t=t[:a]+"""        s.area(p([(270,W,18),(384,W,18),(384,W,232),(270,W,232)]),'#2b4a63',size=14); s.area(p([(278,W,18),(376,W,18),(366,W+90,18),(290,W+90,18)]),'#a8623f',size=6)
        s.area(p([(286,W+60,120),(306,W+60,120),(306,W+60,212),(286,W+60,212)]),'#f6c878'); v.stand('monstera',(334,W+34,18),1,.92); v.glow((291,W+8,18)); v.stand('bottle',(291,W+8,18),0)
        for q in ([(0,0),(278,0),(278,T),(0,T)],[(278,226),(372,226),(372,T),(278,T)],[(372,0),(470,0),(470,T),(372,T)]): s.area(p([(x,W,z) for x,z in q]),WALL,size=16,tones=2,along=4,gaps=.0)
        s.line(p([(0,W,T+3),(470,W,T+3)]),6*e.size((200,W,T)),'#d9774a',smooth=False); s.area(p([(0,W,0),(274,W,0),(274,W,16),(0,W,16)]),'#d7a684')
        for q in ([(278,18),(278,228)],[(276,227),(374,227)],[(372,18),(372,228)]): s.line(p([(x,W,z) for x,z in q]),5*e.size((200,W,T)),'#2f7a68',smooth=False)
"""+t[b:]
r("(95,262,74,50),(180,284,86,42),(280,280,80,36),(352,262,50,40)","(80,262,76,54),(180,288,90,46),(280,290,84,38),(356,280,56,40)")
r("Eye((292,-95,190),(158,400,190),50,sun=(-122,17),mid=(195,372))","Eye((262,5,190),(178,400,190),54,sun=(-126,17),mid=(195,384))")
r("s.sky(0,330","s.sky(0,400"); r("v.rail(20)","v.rail(120)"); r("(150,-95,0),wall=None)\n    common(v,0); v.stand('monstera',PL['monstera'][:3],1); ","(84,62,0),wall=None)\n    common(v,0); ")
r("v.glow((BO['monstera'][0],W-2,18)); v.stand('bottle',BO['monstera'],0)","0")
r("'lemon':(132,268,0,1)","'lemon':(128,250,0,1)"); r("(('geranium',330),('lavender',268))","(('geranium',318),('lavender',262))")
r("(318,356,18),wall=None,zf=18); v.stand('aloe',(318,356,18),1); v.glow((284,336,0)); v.stand('bottle',(284,336,0),0)","(330,368,18),wall=None,zf=18); v.stand('aloe',(330,368,18),1); v.glow((298,330,0)); v.stand('bottle',(298,330,0),0)")
r("(250,300,0)); v.stand('can',(250,300,0),0)","(262,286,0)); v.stand('can',(262,286,0),0)")
# from above
r("cr=oval2(200,440,215,58,4,.2)","cr=oval2(200,452,225,50,4,.2)"); r("'strelitzia':(62,330),'aloe':(290,330)","'strelitzia':(60,290),'aloe':(300,318)"); r("'lemon':(130,150)","'lemon':(118,120)"); r("oval2(158,132,6,8","oval2(148,104,6,8"); r("((330,296),(180,122),(150,372),(352,372))","((338,286),(172,96),(150,384),(262,384))")
# kneeling
r("Eye((330,212,74),(150,400,74),62,sun=(-118,17),mid=(195,520))","Eye((300,150,78),(168,400,78),62,sun=(-118,17),mid=(195,560))"); r("v.terrace(262)","v.terrace(200)"); r("v.rail(235)","v.rail(215)")
r("def put","def put") if "def put" in t else 0
a=t.index("    put('can',316"); b=t.index("    [s.line(curve([(206+i*3,462"); t=t[:a]+"""    c_,s_=math.cos(.62),math.sin(.62); tl=lambda q:np.array(q)@np.array([[-c_,s_],[-s_,-c_]])*3.7+(338,560)
    for q,c in plant('can',0)[0]: s.area(tl(q),c,gaps=.02)
    h=tl([(0,40)])[0]; s.area(ribbon([(430,h[1]-62),h+(8,-4)],62,38),'#efe6cf',size=14); s.area(oval(h[0],h[1],27,19),'#d99a70'); [s.line([(h[0]-20+i*11,h[1]-12),(h[0]-22+i*11,h[1]+14)],10,('#e8b48c','#dfa57c')[i%2]) for i in range(4)]
"""+t[b:]
r("[s.line(curve([(206+i*3,462-i*2),(186+i*3,520),(176+i*3,640)]),2,'#d9efff') for i in range(6)]","k0=tl([(36,32)])[0]; [s.line(curve([k0+(i*4-10,i*2),k0+(i*4-26,46),(172+i*4,664)]),2.2,'#e4f4ff') for i in range(6)]")
open(p,'w').write(t)
