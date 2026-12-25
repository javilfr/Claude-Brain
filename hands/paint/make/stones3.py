"""stones3.py: the three throwing stones of Buttermere. Skiddaw slate, Ennerdale granophyre, Borrowdale tuff"""
from scene import *
def slate_marks(V,a,sh,w,c,h):
    r=np.random.default_rng(3); d=np.array([math.cos(-.16),math.sin(-.16)]);n=np.array([-d[1],d[0]])
    for k,(t,b,col,dr) in enumerate(((-.30,.022,(.50,.57,.66),.5),(-.19,.008,(.62,.69,.76),.6),(.02,.030,(.25,.30,.40),.4),(.12,.007,(.60,.67,.75),.7),(.24,.012,(.22,.26,.35),.5))):
        p=c+n*t*h*1.05; lay(V,[p-d*w*.52,p-d*w*.15+n*r.normal(0,2),p+d*w*.2+n*r.normal(0,2),p+d*w*.52],w*b,col,clip=a,dry=dr)
    lay(V,[c+d*w*.20-n*h*.30,c+d*w*.27,c+d*w*.25+n*h*.4],w*.007,(.87,.87,.84),clip=a,dry=.35)
    for k in range(6): p=c-d*w*(.34-.02*k)+n*h*(-.02+.035*k); L=w*r.uniform(.02,.07); lay(V,[p-d*L,p+n*1.5,p+d*L],w*r.uniform(.004,.009),(.58,.42,.30),clip=a,dry=.8,op=.75)
def granite_marks(V,a,sh,w,c,h):
    r=np.random.default_rng(4)
    C=[(.46,.26,.27),(.97,.87,.79),(.30,.26,.30),(.93,.75,.65),(.70,.41,.37)]
    for k in range(230):
        u=r.normal(0,.36);v=r.normal(0,.34); x,y=c[0]+u*w*.85,c[1]+v*h; s=min(6.5,1.1+r.exponential(1.5))*w/320; t=r.uniform(-3.1,3.1); q=C[r.choice(5,p=[.16,.24,.12,.28,.20])]; m=.15 if s>2.6*w/320 else .45; q=np.array(q)*(1-m)+np.array((.80,.54,.47))*m
        P=[(x-s*math.cos(t),y-s*.7*math.sin(t)),(x+s*.3*math.sin(t),y+s*.3),(x+s*math.cos(t),y+s*.7*math.sin(t))]; lay(V,P,[s*.45,s*.8,s*.35],q,clip=a,rag=.1)
def tuff_marks(V,a,sh,w,c,h):
    L=lambda P,b,col,dr=.2: lay(V,[(c[0]+x*w/2,c[1]+y*h/2) for x,y in P],w*b,col,clip=a,dry=dr)
    L([(.52,-1.1),(.34,-.5),(.16,.1),(.10,.9)],.026,(.93,.91,.84),.12); L([(.30,-.36),(.02,-.22),(-.42,-.28),(-.9,-.1)],.011,(.90,.88,.80),.3); L([(.17,.08),(.5,.2),(.95,.1)],.006,(.86,.86,.77),.5); L([(.57,-1.0),(.39,-.45),(.21,.12)],.006,(.66,.70,.58),.4)
    r=np.random.default_rng(6)
    for k in range(34): x,y=r.uniform(-.8,.7),r.uniform(-.6,.4); L([(x,y),(x+r.uniform(.02,.05),y-.05),(x+r.uniform(.05,.12),y-.02)],r.uniform(.004,.015),[(.34,.43,.35),(.62,.68,.54),(.70,.74,.62)][r.integers(3)],.3)
O1=[(-1,.02),(-.86,-.24),(-.42,-.46),(.18,-.50),(.74,-.40),(1,-.14),(.94,.16),(.52,.36),(-.12,.44),(-.70,.36)]
O2=[(-.98,-.06),(-.74,-.40),(-.22,-.56),(.40,-.55),(.86,-.34),(1,.02),(.80,.36),(.28,.54),(-.36,.52),(-.84,.30)]
O3=[(-1,.10),(-.78,-.28),(-.30,-.50),(.30,-.56),(.72,-.48),(.98,-.12),(.92,.26),(.46,.50),(-.30,.48),(-.82,.38)]
def three(cv,ST):
    stone(cv,'src/cut/slate.png',*ST[0],O1,[(.12,.15,.23),(.20,.24,.34),(.30,.36,.47),(.40,.47,.58),(.51,.59,.68),(.69,.76,.82)],rot=-5,seed=1,accents=slate_marks,tex=.05,thick=.24)
    stone(cv,'src/cut/granite.png',*ST[1],O2,[(.38,.20,.23),(.55,.31,.31),(.72,.45,.41),(.83,.57,.50),(.91,.69,.60),(.98,.84,.75)],rot=4,seed=2,accents=granite_marks,tex=.05,thick=.20)
    stone(cv,'src/cut/tuff.png',*ST[2],O3,[(.14,.20,.18),(.23,.31,.26),(.35,.44,.36),(.46,.55,.44),(.58,.65,.52),(.77,.80,.67)],rot=3,seed=3,accents=tuff_marks,tex=.06,thick=.21,box=(.35,.15,.62,.6))
