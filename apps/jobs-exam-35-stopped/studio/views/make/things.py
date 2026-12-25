"""What she carries, seen by the one who stands in the boots: from straight above, one low light (v.sun), long shadows to the other side.
Every thing takes (s, v, j, x, y, w, h[, tilt]); words are not drawn but told: v.say(name, ...), the page sets them."""
from kit import *
import kit
_ip=np.interp
def _quick(x,xp,fp,*a,**k):
    # over a whole sheet: looked up in a table of 8192 steps instead of searched for each point
    x=np.asarray(x)
    if x.size<200000 or a or k: return _ip(x,xp,fp,*a,**k)
    lo,hi=float(np.min(xp)),float(np.max(xp)); T=_ip(np.linspace(lo,hi,8193),xp,fp).astype(np.float32); return T[np.clip((x-lo)*(8192/max(hi-lo,1e-9))+.5,0,8192).astype(np.int32)]
np.interp=_quick
class S(Sheet):
    """a sheet that knows the evening: lamps and windows keep their light, the sun and its glitter are gone"""
    LIT={'#ffd061','#ffcf5a',GOLD.lower(),'#ffe08a','#ffc254','#ffd77a','#fff8df','#ffcf6a','#ffb050','#ffc25a','#ffe9a8'}
    GONE={'#ffdf7a','#fff0a0','#fff3c0','#ffe2a0','#eea05e','#f0a060','#fff6c8'}
    def area(s,shape,colour,*a,**k):
        if s.night and isinstance(colour,str):
            if colour.lower() in s.GONE: return
            if colour.lower() in s.LIT: k['glow']=True
        return super().area(shape,colour,*a,**k)
    def strokes(s,L,*a,**k):
        if s.night: L=[q for q in L if not(isinstance(q[2],str) and q[2].lower() in s.GONE)]
        return super().strokes(L,*a,**k) if L else None
def lamplit(s,k=.86):
    """what lies in the light of her lantern: nearly its own colours, a little warmer"""
    if s.night:
        s.lamped=True; o=type(s).dusk; s.dusk=lambda c:mix(o(s,c),mix(np.asarray(rgb(c) if isinstance(c,str) else c),rgb('#ffc98a'),.16),k)
class V2(V):
    def __init__(v,desk,night,sun,arr,H): 
        V.__init__(v,desk,sun); v.night=night; v.arr=arr; v.W={}; v.h=900 if desk else H; v.ground='turf'; v.cols=None; v.dry=False; v.dark=0
    def say(v,name,text,size,x,y,w,c=NAVY,lines=1,weight=900,font=FONT,align='left',lead=1.25,night=None): v.W[name]=dict(text=text,size=size,x=x,y=y,w=w,c=c,lines=lines,weight=weight,font=font,align=align,lead=lead,night=night or c)
def print_words(s,v):
    for n,q in v.W.items():
        f=(q['font'],q['weight']); y=q['y']; t=tidy(q['text']) if q['font']!=FONT else q['text']
        for l in wrap(t,f,q['size'],q['w']) if q['lines']>1 else [t]:
            s.words(l,f,q['size'],q['x']+(q['w'] if q['align']=='right' else q['w']/2 if q['align']=='center' else 0),y,q['night'] if v.night else q['c'],align=q['align']); y+=q['size']*q['lead']
SH='#27305e'
def flat(v,x,y,w,h,t=0): return lie(v,x,y,w,h,t,3200)
def thrown(s,v,q,d=8,k=.62): s.area([(a-v.sun*d,b+d*.55) for a,b in q],SH,strength=k,soft=1.6,over=True)
def long_(s,v,x,y,w,l,k=.55):
    """what stands up throws its shade far over the ground"""
    e=v.sun; s.area([(x-w/2,y-w*.2),(x+w/2,y+w*.25),(x-e*l+w*.4,y+l*.30+w*.35),(x-e*l-w*.4,y+l*.30)],SH,strength=k,soft=2,over=True)
def nibble(s,v,q,seed=1,n=1.):
    k=s.__dict__.pop('dusk',None); _nibble(s,v,q,seed,n)
    if k: s.dusk=k
def _nibble(s,v,q,seed=1,n=1.):
    """the ground comes over the edges of what lies on it"""
    r=random.Random(seed); g=v.ground; E=[(at(q,u,1),0) for u in np.linspace(.02,.98,int(26*n))]+[(at(q,0,u),1) for u in np.linspace(.1,.95,8)]+[(at(q,1,u),1) for u in np.linspace(.1,.95,8)]
    if g=='turf':
        L=[]
        for (x,y),side in E:
            if r.random()<.42: continue
            for i in range(r.randint(2,5)): a=r.uniform(-.5,.5); l=r.uniform(7,17); u=x+r.uniform(-4,4); L.append(([(u,y+4),(u+a*l*.3,y+4-l*.6),(u+a*l,y+4-l)],1.5,r.choice(v.cols),.25))
        s.strokes(L)
    elif g in('snow','sand','gravel'):
        c={'snow':('#e2edf5','#c3d7ea'),'sand':(v.cols or('#e0b482','#c99a68'))[:2],'gravel':(v.cols or('#e0c9a4','#c9ae88'))[:2]}[g]
        for (x,y),side in E:
            if r.random()<.62+.3*side: continue
            w=r.uniform(6,20); s.area(curve([(x-w,y+4),(x-w*.4,y-r.uniform(0,4)),(x+w*.5,y-r.uniform(1,5)),(x+w,y+4),(x,y+7),(x-w,y+4)],4),r.choice(c),rough=.35)
        for i in range(14): (x,y),_=r.choice(E); s.area(oval(x+r.uniform(-5,5),y-r.uniform(0,9),r.uniform(.6,1.4)),tone(c[1],-.35))
    elif g=='stones':
        for i in range(int(5*n)): (x,y),_=r.choice(E); a=r.uniform(4,8); s.stone(r.choice(('granite','slate','gneiss')),x,y+2,a,a*.7,r.uniform(-30,30),seed=r.randrange(99),shadow=False)
    else:
        (x,y),_=E[r.randrange(len(E))]; leaf_(s,v,x,y+1,13,r.uniform(0,360),r.choice(('#c9682f','#a8482f','#d99a3f')))
def leaf_(s,v,x,y,l,a,c='#c9682f'):
    c0,s0=math.cos(math.radians(a)),math.sin(math.radians(a)); m=lambda u,z:(x+(u*c0-z*s0)*l,y+(u*s0+z*c0)*l); s.area([(p[0]-v.sun*2.5,p[1]+2) for p in (m(-1,0),m(-.3,-.5),m(.6,-.35),m(1,0),m(.6,.35),m(-.3,.5))],SH,strength=.5,over=True)
    s.area(curve([m(-1,0),m(-.5,-.42),m(0,-.3),m(.3,-.45),m(1,0),m(.3,.45),m(0,.3),m(-.5,.42),m(-1,0)],4),c,edge=.5); s.line([m(-1.3,0),m(.9,0)],.8,tone(c,-.4))
def frosty(s,q): s.line([q[0],at(q,.5,-.004),q[1]],1.3,FROST)
def pebble_(s,v,x,y,a,kind='granite',seed=3): long_(s,v,x,y,a*1.3,a*3.2); s.stone(kind,x,y,a,a*.74,-12,seed=seed,shadow=False)
# ------------------------------------------------------------ the next step, under the view: the thing to pick up
KINDS=dict(letter='The letter',forms='The forms',laptop='The call',sketch='The schoolyard',phone='A line to Mette',pad='For now')
def kind_of(j): return 'forms' if j['id']=='stadt-luebeck-gruenflaechen' else 'laptop' if j['id']=='kystnaer' else 'sketch' if j['id']=='studio-weide' else 'phone' if j['id']=='nordhavn-studio' else 'letter' if j['st']=='worth' else 'pad'
def step_words(v,j,x,y,w,k,c=NAVY,hc='#b5402a'): v.say('do','The call, Tuesday 10:00' if k=='laptop' else KINDS[k],v(20,19),x,y,w,hc); v.say('step',j['step'],16,x,y+22,w,c,6,700,lead=1.22)
def n_letter(s,v,j,x,y,w,h,t=0):
    Q=flat(v,x,y,w,h,t); thrown(s,v,Q,9); s.area([(a,b+4) for a,b in Q],'#1d4a44',edge=.5); s.area(Q,'#2f6f66',along=1,edge=.8); s.line([at(Q,.02,.03),at(Q,.98,.03),at(Q,.98,.96),at(Q,.02,.96),at(Q,.02,.03)],.8,'#8fc0a8',smooth=False)
    L=[at(Q,.035,.045),at(Q,.955,.065),at(Q,.95,.95),at(Q,.03,.92)]; thrown(s,v,L,3); s.area(L,'#fdf4de',along=1,length=28,edge=.6); frosty(s,L)
    r=random.Random(len(j['id']))
    for i in range(1): a=.87; s.line([at(L,.08+.40*k/40,a+.016*math.sin(k*1.9)*(1 if k%7 else 0)) for k in range(41)],1,'#5d6f9c')
    a,b=np.array(at(L,.93,.70)),np.array(at(L,.52,.89)); d=(b-a)/np.hypot(*(b-a)); n=np.array([-d[1],d[0]]); l=np.hypot(*(b-a)); m=b-d*l*.16; f=lambda q:[tuple(k) for k in q]
    s.area(f([a+n*3-[v.sun*7,-5],m+n*3-[v.sun*7,-5],b-[v.sun*3,-2],m-n*3-[v.sun*7,-5],a-n*3-[v.sun*7,-5]]),SH,strength=.55,over=True); s.area(ribbon(f([a,a+d*l*.4,m]),7,7,10),'#23407c',edge=.7); s.line(f([a-n*1.4,m-n*1.4]),1.2,'#9fc4e6'); s.area(f([m+n*3.2,b,m-n*3.2]),'#f0c052',edge=.5); s.line(f([a+d*l*.43-n*4.6,a+d*l*.43+n*4.6]),2,GOLD)
    pebble_(s,v,*at(Q,.03 if v.sun>0 else .97,.97),11,seed=len(j['id'])); nibble(s,v,Q,3)
def n_forms(s,v,j,x,y,w,h,t=0):
    """forms, forms, forms: a stack as thick as a hand is broad"""
    r=random.Random(4); base=flat(v,x,y,w,h,t); thrown(s,v,base,24,.62); C=('#fff8e8','#f3dcd2','#dfeae6','#fdf0c8')
    for i in range(17): d=(16-i)*1.9; q=[(a+r.uniform(-4,4),b+d) for a,b in flat(v,x,y,w,h,t+r.uniform(-1.6,1.6))]; s.area(q,C[r.randrange(4)],along=1,edge=.55,edge_colour='#8a8088')
    s.area(base,'#fff8e8',along=1,length=28,edge=.8); frosty(s,base); u0=.70
    s.area([at(base,u0,.16),at(base,.94,.16),at(base,.94,.24),at(base,u0,.24)],'#4a5068')
    for i in range(6):
        b=.32+i*.105; s.line([at(base,u0,b),at(base,u0+.035,b),at(base,u0+.035,b+.055),at(base,u0,b+.055),at(base,u0,b)],1.1,'#c9432f',smooth=False); s.line([at(base,u0+.055,b+.05),at(base,(.94,.90,.86)[i%3],b+.05)],1,'#8a93a8')
    c=np.array(at(base,.42,-.02)); s.area([tuple(c+[-34,-7]),tuple(c+[34,-7]),tuple(c+[38,9]),tuple(c+[-38,9])],'#56648a',edge=.9); s.line([tuple(c+[-32,-4]),tuple(c+[32,-4])],1.6,'#dfe8f0'); s.area([oval(c[0]-14,c[1]-9,8,5),oval(c[0]-14,c[1]-9,5,2.6),oval(c[0]+14,c[1]-9,8,5),oval(c[0]+14,c[1]-9,5,2.6)],'#8fa3b8',edge=.6)
    nibble(s,v,[(a,b+32) for a,b in base],5)
def three(s,a,b,c,g):
    for i,(co,hd,sk) in enumerate((('#8a3340','#3a2433','#eab58c'),('#2f5a8a','#d9a05a','#f0c29a'),('#3f7a5a','#2a2338','#c98a64'))):
        X=a+c*(i+.5)/3; Y=b+g; z=g*.215; s.area(box(X-c/6+1.5,b+1.5,c/3-3,g-1.5),('#cfe3e6','#f3dcae','#bcd3b4')[i],along=88)
        s.area(curve([(X-z*1.9,Y),(X-z*1.5,Y-z*1.0),(X,Y-z*1.5),(X+z*1.5,Y-z*1.0),(X+z*1.9,Y)],5),co); s.area(oval(X,Y-z*2.4,z*.88,z*1.1),sk); s.area(curve([(X-z*1.05,Y-z*(2.0 if i!=1 else 1.1)),(X-z,Y-z*3.3),(X,Y-z*3.8),(X+z,Y-z*3.3),(X+z*1.05,Y-z*(2.4 if i!=1 else 1.1)),(X+z*.6,Y-z*2.9),(X-z*.4,Y-z*3.05)],4),hd)
        for u in(-.32,.32): s.area(oval(X+u*z,Y-z*2.35,.9),DARK)
        s.line([(X-z*.28,Y-z*1.8),(X,Y-z*1.7),(X+z*.28,Y-z*1.8)],.8,'#a8443a')
def n_laptop(s,v,j,x,y,w,h,t=0):
    """her own computer stands open on the ground, three behind its glass, the hour as words"""
    m=h*.76; q=[(x+7,y),(x+w-7,y),(x+w-1,y+m),(x+1,y+m)]; k=[(x+1,y+m),(x+w-1,y+m),(x+w+10,y+h),(x-10,y+h)]; thrown(s,v,[q[0],q[1],k[2],k[3]],22)
    s.area([(a,b+4) for a,b in k],'#5f7690'); s.area(k,'#b9cbd8',along=0,edge=.8); s.strokes([([(lerp(x+14,x+w-22,i/17)-a*1.6,y+m+6+a*7.4),(lerp(x+14,x+w-22,i/17)+9-a*1.6,y+m+6+a*7.4)],4,'#33405e',.9) for a in range(4) for i in range(18)])
    s.area(q,'#232a45',edge=1); a,b,c,d=x+13,y+6,w-26,m-11; s.area(box(a,b,c,d),'#fff3d2',along=0,glow=s.night); g=d*.36; three(s,a+c*.42,b,c*.58,g+6); s.line([(a+3,b+3),(a+c*.3,b+3)],1.4,'#ffffff'); nibble(s,v,[k[0],k[1],k[2],k[3]],6)
def n_sketch(s,v,j,x,y,w,h,t=0):
    """the schoolyard they asked for, half drawn: where they run, where they sit, where the rain goes"""
    Q=flat(v,x,y,w,h,t); thrown(s,v,Q,8); s.area([(a,b+3) for a,b in Q],'#a98a72'); s.area(Q,'#fdf6e4',along=1,edge=.7); frosty(s,Q); m=lambda a,b:at(Q,.67+.30*a,.08+.84*b)
    s.area([m(0,0),m(.8,0),m(.8,.2),m(.28,.2),m(.28,.55),m(0,.55)],'#d8795a',edge=.9); s.line(curve([m(.4,.35),m(.9,.3),m(.98,.6),m(.7,.75),m(.42,.6),m(.4,.35)],6),1.6,'#c9432f'); 
    for a,b,r in((.2,.75,9),(.42,.9,7),(.92,.12,8)): s.area(oval(*m(a,b),r),'#9dbb62',edge=.9,edge_colour='#2f5a3c')
    s.area(curve([m(.55,.86),m(.75,.8),m(.98,.88),m(.8,1),m(.55,.86)],5),'#8fc6da',edge=.8,edge_colour='#2f7ab0')
    for i in range(3): p=m(.5+i*.13,.47); s.line([p,(p[0]-3,p[1]+9)],1.3,'#4a5a80')
    a,b=at(Q,1.02,.95),at(Q,.80,.72); d=np.subtract(b,a)/np.hypot(*np.subtract(b,a)); n=np.array([-d[1],d[0]]); a=np.array(a); b=np.array(b); f=lambda L:[tuple(k) for k in L]
    s.area(f([a+n*4-[v.sun*6,-4],b-[v.sun*3,-2],a-n*4-[v.sun*6,-4]]),SH,strength=.5,over=True); s.area(f([a+n*3.4,b-d*11+n*3.4,b-d*11-n*3.4,a-n*3.4]),GOLD,edge=.7); s.area(f([b-d*11+n*3.4,b,b-d*11-n*3.4]),'#f0d2a8',edge=.5); s.area(f([b-d*3.5+n,b,b-d*3.5-n]),DARK); nibble(s,v,Q,7)
def n_phone(s,v,j,x,y,w,h,t=0):
    """her writing pad with the line to Mette begun, her telephone on it"""
    Q=flat(v,x,y,w,h,t); thrown(s,v,Q,9); s.area([(a,b+4) for a,b in Q],'#b08a5a'); s.area(Q,'#fff3d0',along=1,edge=.7); s.area([at(Q,0,0),at(Q,1,0),at(Q,1,.05),at(Q,0,.05)],'#c9432f')
    for i in range(5): s.line([at(Q,.03,.26+i*.15),at(Q,.72,.26+i*.15)],.5,'#a9c4cf')
    p=[at(Q,.77,.10),at(Q,.965,.13),at(Q,.95,.93),at(Q,.755,.90)]; thrown(s,v,p,6); s.area(p,'#232a45',edge=1); i_=[(lerp(a,np.mean([q[0] for q in p]),.10),lerp(b,np.mean([q[1] for q in p]),.08)) for a,b in p]; s.area(i_,'#bfe0ea',glow=s.night)
    for k,(u,z) in enumerate(((.08,.2),(.3,.42),(.08,.64))): a=at(i_,u,z); s.area([a,at(i_,u+.6,z),at(i_,u+.6,z+.15),at(i_,u,z+.15)],('#fdf6e4','#8fc49a','#fdf6e4')[k],edge=.4)
    nibble(s,v,Q,8)
def n_pad(s,v,j,x,y,w,h,t=0):
    """a leaf out of her field book, squared; a pencil across its corner"""
    r=random.Random(3); Q=flat(v,x,y,w,h,t); thrown(s,v,Q,6); top=[at(Q,u,(0 if i%2 else -.022)) for i,u in enumerate(np.linspace(0,1,29))]; s.area(top+[Q[2],Q[3]],'#fdf3d6',along=1,edge=.6); s.strokes([([at(Q,u,.03),at(Q,u,.98)],.4,'#a9c9d3',.9) for u in np.linspace(.03,.97,int(w/12))]+[([at(Q,.01,u),at(Q,.99,u)],.4,'#a9c9d3',.9) for u in np.linspace(.06,.97,int(h/12))])
    a,b=np.array(at(Q,.99,.62)),np.array(at(Q,.74,.98)); d=(b-a)/np.hypot(*(b-a)); n=np.array([-d[1],d[0]]); f=lambda L:[tuple(k) for k in L]; s.area(f([a+n*4-[v.sun*6,-4],b-[v.sun*3,-2],a-n*4-[v.sun*6,-4]]),SH,strength=.5,over=True); s.area(f([a+n*3.4,b-d*11+n*3.4,b-d*11-n*3.4,a-n*3.4]),'#2a62b0',edge=.7); s.area(f([b-d*11+n*3.4,b,b-d*11-n*3.4]),'#f0d2a8',edge=.5); s.area(f([b-d*3.5+n,b,b-d*3.5-n]),'#1f4f9a'); pebble_(s,v,*at(Q,.03,.04),9,'gneiss',5); nibble(s,v,Q,9)
NEXT=dict(letter=n_letter,forms=n_forms,laptop=n_laptop,sketch=n_sketch,phone=n_phone,pad=n_pad)
def next_words(v,j,x,y,w,h,t,k):
    if k=='laptop': a=x+22; v.say('do','The call,',20,a,y+30,w*.36,'#b5402a',1); v.say('when','Tuesday 10:00',17,a,y+50,w*.37,NAVY); v.say('step',j['step'],15.5,a,y+h*.76*.36+34,w-44,NAVY,5,700,lead=1.2); return
    n=dict(letter=.88,forms=.62,sketch=.62,phone=.70,pad=.90)[k]; step_words(v,j,x+24,y+31,w*n-24,k)
# ------------------------------------------------------------ pay, week, way, jar, note
def tape(s,v,f,t_,ry,ends=(1,1)):
    """red survey tape from the least to the most they pay, a knot at both ends"""
    Z=[(f,ry-8),(f+(t_-f)*.4,ry-9),(t_,ry-7.6),(t_+5,ry-2),(t_,ry+2.4),(f+(t_-f)*.5,ry+1.2),(f,ry+2.6),(f-4,ry-3)]; s.area([(a-v.sun*3,b+3) for a,b in Z],'#5a3a20',strength=.5,over=True); s.area(Z,'#e0452c',along=0,edge=.6); s.line([(f+2,ry-6),(f+(t_-f)*.4,ry-7),(t_-2,ry-5.6)],1.1,'#ff9a78')
def knot(s,v,x,ry): s.area(oval(x-v.sun*2.5,ry-.5,6,6.5),'#5a3a20',strength=.5,over=True); s.area(oval(x,ry-3,6,6.6),'#c9321d',edge=.9); s.line([(x-3,ry-6),(x+1,ry-7.4)],1.3,'#ffb08a'); s.line([(x,ry+3),(x,ry+9)],1.6,'#7a1f18')
def scale_of(v): x,y,w,h=M(v)['pay'][:4]; x0,x1=x+14,x+w-24; return x0+7,x1-7,y+h*.43       # where 40,000 and 100,000 lie, and the upper edge of the rule
def sheet_pay(s,v,j,x,y,w,h,t=0):
    q=flat(v,x,y,w,h,t); thrown(s,v,q,8); s.area(q,'#fbf3df',along=1,length=30,edge=.7,edge_colour='#8f7f78'); frosty(s,q)
    s.area([at(q,.955,0),at(q,.972,0),at(q,.972,1),at(q,.95,1)],'#8a7a80',strength=.5,over=True,soft=1); s.area([at(q,.97,-.03),at(q,1.02,-.03),at(q,1.02,1.03),at(q,.97,1.03)],'#efe0c0',along=88,edge=.7); s.line([at(q,.99,-.02),at(q,.99,1.02)],2,'#fffdf4'); s.area(oval(*at(q,.995,1.03),8,3.4),'#d9c49c',edge=.7)
    a,b=x+w-128,y+h*.72; d=h*.2                       # her plan runs on under the figures, thin
    for i in range(4): s.line(curve([(a-4+i*5,b+2+i*d*.28),(a+24,b+6+i*d*.26),(a+48,b+i*d*.33),(a+84,b+4+i*d*.25)],6),.7,'#7fa7bd')
    r=random.Random(len(j['id']))
    for i in range(7): u,z,g=a+8+r.random()*70,b+3+r.random()*d,r.uniform(3,6); s.area(oval(u,z,g),r.choice(('#a9c178','#c9a45a','#86a878')),edge=.55,edge_colour='#3f5f4a',strength=.85); s.line([(u-g*.7,z),(u+g*.7,z)],.4,'#3f5f4a'); s.line([(u,z-g*.7),(u,z+g*.7)],.4,'#3f5f4a')
    x0,x1=x+14,x+w-24; X=lambda n:x0+7+(n-40000)/60000*(x1-x0-14); ry=y+h*.43; rh=23; R=box(x0,ry,x1-x0,rh); thrown(s,v,R,5,.6); s.area([(a,b+2.5) for a,b in R],'#8a5a26'); s.area(R,'#f3b63c',along=0,length=26,edge=.8,edge_colour='#6b4326'); s.line([(x0+2,ry+1.2),(x1-2,ry+1.2)],1.3,'#ffe29a')
    for n in range(40,101): u=X(n*1000); l=9 if n%10==0 else 6.5 if n%5==0 else 4; s.line([(u,ry+rh-1),(u,ry+rh-l)],1 if n%5==0 else .65,DARK,smooth=False)
    for n in range(45,100,10): s.area(oval(X(n*1000),ry+7,2.7),'#c98a3a',edge=.7,edge_colour='#6b4326'); s.area(oval(X(n*1000)+.7,ry+6.4,1),'#fff0c0')
    f,t_=X(j['from']),X(j['to']); 
    for n in range(40,101,10): s.words(str(n),B9,11,X(n*1000)+(4 if n==40 else -4 if n==100 else 0),ry+rh-9.8,DARK,align='left' if n==40 else 'right' if n==100 else 'center')
    if j['id']!='new': tape(s,v,f,t_,ry)
    u=X(j['now']); p0=np.array((u,ry+rh+1.)); p1=np.array((u+12,ry+rh+h*.27)); d=(p1-p0)/np.hypot(*(p1-p0)); n=np.array((-d[1],d[0])); Pt=lambda a,b:tuple(p0+d*a+n*b); L=np.hypot(*(p1-p0))
    s.area([Pt(9,3.1),Pt(L,3.1),Pt(L-4,-3-v.sun*5),Pt(9,-3-v.sun*4)],SH,strength=.35,over=True); s.area([Pt(0,0),Pt(8,3.2),Pt(8,-3.2)],'#f0cfa0',edge=.4); s.area([Pt(0,0),Pt(3,1.3),Pt(3,-1.3)],'#1f4f9a'); s.area([Pt(8,3.2),Pt(L,3.2),Pt(L,-3.2),Pt(8,-3.2)],'#2a62b0',edge=.5); s.line([Pt(9,-1),Pt(L-1,-1)],1.1,'#8fbbe6'); nibble(s,v,q,11)
    k=lambda a:f'{round(a/100)*100:,}'; z=v(26,28); v.say('pay',f'{k(j["from"])} to {k(j["to"])}',z,x+24,ry-15,205 if z<27 else 222); v.say('unit','euros a year',14,x+24+v(206,222),ry-15,86,'#5a4a5a',weight=700); v.say('now',f'yours now, {k(j["now"])}',14.5,u+20,ry+rh+h*.23,130,'#1f4f8a',weight=700)
def key(s,v,u,t,l):
    """her front door key: round bow with its hole, a long shaft, two teeth; a small red house for a tag"""
    o=[(u-2.7,t+12),(u-2.7,t+l),(u+2.7,t+l),(u+2.7,t+l-3),(u+9.5,t+l-3),(u+9.5,t+l-7.4),(u+5.6,t+l-7.4),(u+5.6,t+l-10),(u+9.5,t+l-10),(u+9.5,t+l-14.5),(u+2.7,t+l-14.5),(u+2.7,t+12)]
    s.area([[(a-v.sun*4,b+3) for a,b in oval(u,t+4,11,10.4)],[(a-v.sun*4,b+3) for a,b in o]],'#16264a',strength=.6,over=True); s.area(o,'#d9dde4',along=88,edge=.9); s.area([oval(u,t+3,11,10),oval(u,t+1.6,4.6,4)],'#d9dde4',edge=1); s.line([(u-1,t+14),(u-1,t+l-2)],1.2,'#ffffff'); s.line([(u-8,t-1),(u-3,t-5)],1.4,'#ffffff')
    s.line(curve([(u-2,t),(u-9,t+3),(u-12,t+11)],5),1.1,'#8a93a8'); a,b=u-13,t+17; s.area([(a-6,b+8),(a-6,b-1),(a,b-7),(a+6,b-1),(a+6,b+8)],'#d23c2c',edge=.7); s.area(box(a-1.8,b+2,3.6,6),'#ffe6a0')
def days(s,v,x,y,w,h,t,H):
    """the five in their loops: pencils for the days at a desk there, keys for the days at home, the last H"""
    r=random.Random(5); p=(w-34)/5; my=y+h*.42; q=flat(v,x,y,w-14,h,t); C=('#d9482f','#e9a732','#3f8a6a','#7fb7d2','#c9703a'); bot=y+h*.70
    for i in range(5):
        u=x+13+p*(i+.5)
        if i<5-H:
            t_=y+5+r.uniform(-2,4); a=r.uniform(-3,3); c=C[i]; s.area([(u+a-5-v.sun*5,t_+15),(u+a+5-v.sun*5,t_+15),(u+5-v.sun*5,bot),(u-5-v.sun*5,bot)],'#16264a',strength=.6,over=True)
            s.area([(u-5.2+a,t_+15),(u+5.2+a,t_+15),(u+5,bot),(u-5,bot)],c,along=88,edge=.7); s.line([(u-1.6+a,t_+16),(u-1.6,bot-1)],1.5,tone(c,.5)); s.area([(u-5.2+a,t_+15),(u-1.8+a,t_+4),(u+1.8+a,t_+4),(u+5.2+a,t_+15)],'#f1d0a0',edge=.5); s.area([(u-1.8+a,t_+4.4),(u+a,t_-2),(u+1.8+a,t_+4.4)],c); s.area(box(u-5,bot-4,10,4),'#f0b8a8',edge=.5)
        else: key(s,v,u,y+11,h*.62)
    s.area([at(q,.004,.43),at(q,.996,.43),at(q,.996,.55),at(q,.004,.55)],'#c9a06a',along=1,edge=.7); s.line([at(q,.01,.45),at(q,.99,.45)],1,'#f3dcae')
    for i in range(6):
        u=x+13+p*i
        for d in(0,3): s.line([(u-3,my+2+d*2),(u+3,my+5+d*2)],1,'#7a4a34',smooth=False)
def tools(s,v,j,x,y,w,h,t=0):
    """her pencil roll, five loops, five days: a pencil for a day at a desk there, her front door key for a day at home"""
    H=j['homeDays']; q=flat(v,x,y,w-14,h,t); thrown(s,v,q,8); s.area([(a,b+3) for a,b in q],'#1c3052'); s.area(q,'#355c86',along=2,length=14,edge=.8); r=random.Random(5); p=(w-34)/5; my=y+h*.42; frosty(s,q); C=('#d9482f','#e9a732','#3f8a6a','#7fb7d2','#c9703a'); bot=y+h*.70
    if j['id']!='new': days(s,v,x,y,w,h,t,H)
    s.area(curve([(x+w-20,y-3),(x+w-6,y-4),(x+w-3,y+h*.5),(x+w-5,y+h+4),(x+w-20,y+h+3),(x+w-22,y+h*.5),(x+w-20,y-3)],4),'#2f5480',along=88,edge=.8); s.line([(x+w-14,y),(x+w-13,y+h)],2.4,'#7fa6cc'); s.area(oval(x+w-12,y+h+2,8,3.4),'#23406a',edge=.7); nibble(s,v,q,12)
    if j['id']=='new': H=2
    n=5-H; v.say('desk',f'{n} days at a desk there' if 1<n<5 else 'All 5 days at a desk there',15.5,x+14,y+h-8,190,'#fff6e0',weight=700)
    if H: v.say('home',f'{H} at home',16,x+w-124,y+h-8,92,'#ffd98a',align='right')
def ticket(s,v,j,x,y,w,h,t=0):
    q=flat(v,x,y,w,h,t); thrown(s,v,q,6); home=j['city']=='Bremen'; s.area([(a,b+2) for a,b in q],'#7f8a84'); s.area(q,'#d7e8da' if not home else '#f6d6cb',along=1,edge=.7,edge_colour='#6f7f78'); s.area([at(q,0,.02),at(q,1,.02),at(q,1,.15),at(q,0,.15)],'#2f7a6a' if not home else '#c9432f',along=1)
    for i in range(7): s.area(oval(*at(q,.012,.2+i*.12),2.1),'#6f6a68',strength=.7)
    ly=y+h*.5; a,b=x+18,x+w-18
    if home:
        for i in range(3):
            u=a+6+i*(b-a-12)/3; e=(b-a-12)/3-2; s.area([(u+(5 if i==0 else 0),ly-16),(u+e-(5 if i==2 else 0),ly-16),(u+e,ly-5),(u+e,ly+3),(u,ly+3),(u,ly-5)],'#fdf6e8',edge=.7); s.area(box(u+1,ly-3,e-2,5),'#d23c2c')
            for g in range(4): s.area(box(u+6+g*(e-10)/4,ly-13,(e-10)/4-2,7.5),'#32496e')
            for g in(.25,.75): s.area(oval(u+e*g,ly+4,2.6),DARK)
        s.line([(a-6,ly-24),(b+6,ly-24)],.8,DARK); s.line([(a+60,ly-16),(a+68,ly-20),(a+61,ly-24)],1,DARK,smooth=False); s.line([(a-6,ly+7),(b+6,ly+7.5)],1.6,'#6a4a4a'); v.say('way','Same tram as now' if j['id']=='blau-gruen-partner' else 'You are there already',15.5,x+16,y+h-10,w-30)
    else:
        a,b=x+30,x+w-30; X=lambda t_:lerp(a,b,t_/28); s.strokes([([(X(i),ly-(5 if i%5==0 else 2.5)),(X(i),ly+(5 if i%5==0 else 2.5))],1.0,'#8fa79c',.9) for i in range(29)]); s.words('28 h',B7,11,b-1,ly+18,'#6f8a80',align='center')     # one scale on all 34: a mark for each hour, a long one every five
        s.area([(a-20,ly+7),(a-20,ly-3),(a-13.5,ly-9),(a-7,ly-3),(a-7,ly+7)],'#c8402c',edge=.8); s.area(box(a-15.5,ly,4,7),'#ffd061',edge=.4)                                                                                                       # Bremen
        if j['id']!='new':
            H=j['where']['train_hours']; e=X(H); s.line([(a-3,ly-2.8),(e+3,ly-2.4)],1.8,'#3a3a50'); s.line([(a-3,ly+2.8),(e+3,ly+3.2)],1.8,'#3a3a50'); n=max(1,round(H*1.6))
            for i in range(n+1): u=lerp(a,e,i/n); s.line([(u,ly-5),(u,ly+5.6)],2.2,'#8a5a42',smooth=False)
            c=j['where'].get('changes') or 0
            for i in range(c): u=lerp(a,e,(i+1)/(c+1)); s.area([oval(u,ly+.2,4.6),oval(u,ly+.2,1.9)],'#d9482f',edge=.5)
            u=a-2; s.area([(u,ly-15),(u+17,ly-15),(u+24,ly-9.5),(u+24,ly-5),(u,ly-5)],'#fdf6e8',edge=.8); s.area(box(u+2.5,ly-12.8,15,3.8),'#32496e'); s.area(box(u+1,ly-7.6,22,1.8),'#2f86a8')
            s.line([(e+4,ly+6),(e+4,ly-17)],1.8,'#5a4034'); s.area([(e+4,ly-17),(e+16,ly-13),(e+4,ly-9)],'#e2472c',edge=.6); v.say('way',hours(H)+' by train',16,x+16,y+h-10,w-60)
        else: v.say('way','5 h by train',16,x+16,y+h-10,w-60)
    nibble(s,v,q,13)
HOLDS={'stadt-luebeck-gruenflaechen':('leaves','street trees'),'bygd':('moss','moss'),'groenn-by':('leaves','green'),'studio-weide':('twigs','willow'),'kante-landskab':('grass','grass'),'nordhavn-studio':('grass','beach grass'),'broen':('twigs','oak'),'atelier-loop':('grains','seeds'),'ooststroom':('moss','sedum'),'gruen-hoch-drei':('grass','green'),'municipality-of-ghent':('sand','play sand'),'parkwerk':('gravel','gravel'),'skov-studio':('acorns','acorns'),'lindholm-ko':('moss','moss'),'freie-flaeche':('grains','seeds'),'bolig-nord':('leaves','garden'),'haus-der-gaerten':('leaves','old gardens'),'fold':('gravel','gravel'),'stadtgruen-kiel':('leaves','city green'),'groenbedrijf-zuid':('grass','green'),'alster-plan':('leaves','leaves'),'rand':('gravel','gravel'),'tuin-tijd':('grains','old seeds'),'city-of-vejle':('sand','soil'),'terra-nord':('sand','soil'),'studio-mol':('gravel','setts')}
def glass(s,v,j,x,y,w,h,t=0):
    """the jar she takes samples in, on its side: water where the job is water, else what that job does hold"""
    r=random.Random(len(j['id'])); W=j.get('water'); k,l=('water',W) if W else HOLDS.get(j['id'],('sand','')); long_(s,v,x+w*.5,y+h*.6,w*.8,34,.5); b=lambda x0,x1,y0,y1,q=6:curve([(x0+q,y0),(x1-q,y0),(x1,y0+q),(x1,y1-q),(x1-q,y1),(x0+q,y1),(x0,y1-q),(x0,y0+q),(x0+q,y0)],3)
    s.area(b(x+w*.13,x+w,y,y+h,9),'#d3e8ea',edge=1.1); x0,x1,y0,y1=x+w*.2,x+w*.965,y+h*.08,y+h*.92
    if k=='water': s.area(b(x0,x1,y0,y1),lambda X,Y:mix('#7fc0d8','#2a6796',np.clip((Y-y0)/(y1-y0),0,1)),along=0); [s.line(curve([(x0+6+i*9,y1-3),(x0+13+i*10,y1-13-i%2*8),(x0+20+i*11,y1-20-i%3*5)],4),1.7,'#3f7a46',end=.5) for i in range(5)]; [s.area(oval(r.uniform(x0+6,x1-6),r.uniform(y0+4,y0+16),r.uniform(1,2.2)),'#e6f6f8') for i in range(7)]
    else:
        base=dict(leaves='#8f5a34',moss='#5f7a34',grass='#7a8a44',twigs='#b98a5a',grains='#c9a05a',sand='#dcb47e',gravel='#a89a94',acorns='#9a6a3a')[k]; s.area(b(x0,x1,y0,y1),base)
        N=dict(leaves=13,moss=120,grass=80,twigs=26,grains=120,sand=110,gravel=60,acorns=14)[k]
        for i in range(N):
            a,c=r.uniform(x0+5,x1-5),r.uniform(y0+4,y1-4)
            if k=='leaves': d=r.uniform(0,6.3); s.area(curve([(a-7*math.cos(d),c-5*math.sin(d)),(a+3*math.sin(d),c-3*math.cos(d)),(a+7*math.cos(d),c+5*math.sin(d)),(a-3*math.sin(d),c+3*math.cos(d)),(a-7*math.cos(d),c-5*math.sin(d))],3),r.choice(('#d98a3a','#c9562f','#8fa04a','#e9b64a','#a8482f')),edge=.4)
            elif k in('moss','grass'): s.line([(a,c),(a+r.uniform(-4,4),c-r.uniform(3,8 if k=='moss' else 14))],1.2,r.choice(('#8fb04a','#4f7a34','#b9c860','#3f6a3c') if k=='moss' else ('#c9b25a','#8fa04a','#e6cf7a','#5f7a3a')))
            elif k=='twigs': d=r.uniform(-.5,.5); s.line([(a-12,c-12*d),(a+12,c+12*d)],2,r.choice(('#c9682f','#8a4a34','#e0a25a')))
            elif k=='acorns': s.area(oval(a,c,5.4,3.9),'#c98a42',edge=.6); s.area(oval(a-4,c,2.8,4.1),'#6d4a34',edge=.5)
            else: s.area(oval(a,c,*((2.7,2.1) if k=='gravel' else (1.1,.9))),r.choice(('#6f6a74','#d9cfc4','#b58a6a','#8f8a94') if k=='gravel' else ('#8a5a34','#f0d6a0','#b98448')))
    s.area(b(x,x+w*.155,y+h*.03,y+h*.97,3),'#c9682f',along=88,edge=.9)
    for i in range(6): a=y+h*(.12+.15*i); s.line([(x+2,a),(x+w*.14,a)],.9,'#8a3f2c')
    s.line([(x+w*.24,y+h*.14),(x+w*.88,y+h*.14)],2.2,'#ffffff',end=.5); z=min(14.5,(w*.62)/wide(l or 'wetlands',B9,1)); a,c=x+w*.24,y+h*.33; s.area([(a,c),(x+w*.93,c+.6),(x+w*.93,c+h*.38),(a,c+h*.37)],'#fdf6e4',edge=.6,edge_colour='#8f7f78'); v.say('water',l,round(z,1),a,c+h*.19+z*.33,w*.69,'#1f4f8a',align='center'); nibble(s,v,[(x,y),(x+w,y),(x+w,y+h),(x,y+h)],14,.6)
def torn(s,v,j,x,y,w,h,t=0):
    r=random.Random(len(j['id'])); q=flat(v,x,y,w,h,t); e=[at(q,i/16,r.uniform(-.02,.03)) for i in range(17)]+[q[2],at(q,.4,1.02),q[3]]; thrown(s,v,e,6); s.area(e,'#ffe9a6',along=2,edge=.6,edge_colour='#9a7f58')
    for i in range(1,int(h/21)+1): s.line([at(q,.02,i*21/h-.06),at(q,.98,i*21/h-.06)],.45,'#9ab6c4')
    pebble_(s,v,x+13,y+11,12,seed=len(j['id'])); nibble(s,v,q,15)
def note_words(v,j,x,y,w,h): n=len(wrap(tidy(j['note'] or 'x'),HANDW,21,w-46)); v.say('note',j['note'] or '',21,x+32,y+(h-(n-1)*20)/2+6,w-46,'#253f7a',3,HANDW[1],HANDW[0],lead=.96)
# ------------------------------------------------------------ reasons as she would draw them: a box of 300 x 100, y up, all out of the facts
class Pen(kit.Pen):
    def o(p,x,y,rx,ry,c,e=.9): p.s.area(oval(p.x+x*p.k,p.y-y*p.k,rx*p.k,ry*p.k),c,edge=e,edge_colour='#4a5478')
    def g(p,pts,c,e=.9): p.s.area([(p.x+a*p.k,p.y-b*p.k) for a,b in pts],c,edge=e,edge_colour='#4a5478',rough=.2)
    def t(p,txt,x,y,size=17,c=NAVY,align='center'): p.s.words(txt,B9,size*p.k,p.x+x*p.k,p.y-y*p.k,c,align=align)
def r_years(p,j):
    """a slice of her own tree: six rings, the asked ones in orange; a ring too few stays dotted"""
    n=j['years'] or 0; p.o(64,50,50,46,'#8a5a3c')
    for i in range(6,0,-1): p.o(64,50,7.2*i,6.6*i,('#f0a552' if i<=n else '#a9c878') if i%2 else ('#f6c98a' if i<=n else '#c9dc9a'),.8)
    for i in range(7,n+1): p.l([(64+54*math.cos(a),50+49*math.sin(a)) for a in np.linspace(0,6.3,40)],1.6,'#c9432f')
    for i in range(n): p.g([(142+i*20,8),(142+i*20,44),(149+i*20,54),(156+i*20,44),(156+i*20,8)],'#f0a552' if i<6 else '#fff8e6')
    for i in range(6): p.g([(142+i*20,60),(142+i*20,82),(149+i*20,92),(156+i*20,82),(156+i*20,60)],'#a9c878')
    p.t('6',290,68,24,'#4f7a34'); p.t(str(n),290,20,24,'#c96a1f')
LV=['A1','A2','B1','B2','C1','C2']
def r_language(p,j):
    """six steps; the orange flag stands where they ask, her blue one where she is"""
    L=j['language']; import re; m=re.search(r'\b([ABC][12])\b',L['asks'] or ''); a=LV.index(m[1]) if m else 2 if 'fine' in (L['asks'] or '') else 3; h=L['has']; b=6 if h=='native' else LV.index(h) if h in LV else -1
    for i in range(6): p.g([(40+i*36,4),(40+i*36,14+i*8),(76+i*36,14+i*8),(76+i*36,4)],('#f6dca6','#f3c98a','#cfd89a','#a9c878','#8fc6b0','#8fb9d2')[i]); p.t(LV[i],58+i*36,7,12,'#4a4a68')
    f=lambda i,c,d:(p.l([(58+i*36+d,14+i*8),(58+i*36+d,48+i*8)],1.6),p.g([(58+i*36+d,48+i*8),(82+i*36+d,42+i*8),(58+i*36+d,34+i*8)],c))
    f(a,'#f08a3a',-9)
    if b==6: p.l([(256,54),(282,54)],1.6); p.l([(268,54),(268,94)],1.6); p.g([(268,94),(294,87),(268,78)],'#2a62b0')
    elif b<0: p.l([(4,4),(40,4)],1.2); p.l([(16,4),(16,40)],1.6); p.g([(16,40),(38,34),(16,26)],'#2a62b0')
    else: f(b,'#2a62b0',7)
def r_licence(p,j):
    p.g([(20,10),(20,90),(150,90),(150,10)],'#f3c9cf'); p.g([(30,24),(30,76),(66,76),(66,24)],'#cfe3e6'); p.o(48,56,9,11,'#eab58c',.7); p.g([(34,26),(38,40),(58,40),(62,26)],'#c8402f'); p.g([(38,60),(40,72),(56,72),(58,60),(50,67)],'#6b3a2a',.5)
    for i,w in enumerate((60,44,52,36)): p.l([(76,74-i*13),(76+w,74-i*13)],1.6,'#8a6a80')
    p.g([(180,22),(182,42),(200,46),(212,66),(252,66),(266,46),(286,42),(288,22)],'#2f86a8'); p.g([(206,47),(215,61),(230,61),(230,47)],'#eef6f6'); p.g([(236,47),(236,61),(250,61),(259,47)],'#eef6f6'); [ (p.o(x,20,11,11,'#33304a'),p.o(x,20,4.5,4.5,'#dfe6e6')) for x in(206,262)]; p.l([(168,9),(298,9)],1.2)
def r_station(p,j):
    """the train stops beside the town"""
    p.l([(0,16),(300,16)],1.6); [p.l([(8+i*15,16),(5+i*15,9)],1.4,'#8a5a42') for i in range(20)]
    for x,h,c in((168,24,'#e9b77c'),(192,30,'#d9774a'),(214,22,'#f1dcbc'),(262,26,'#d9774a'),(280,20,'#e9b77c')): p.g([(x,16),(x,16+h),(x+11,28+h),(x+22,16+h),(x+22,16)],c,.7)
    p.g([(238,16),(238,86),(256,86),(256,16)],'#a5412c'); p.g([(236,86),(258,86),(258,90),(236,90)],'#5a463f'); p.g([(14,18),(14,48),(118,48),(138,32),(138,18)],'#fdf6e8'); p.g([(22,34),(22,44),(112,44),(122,34)],'#32496e',.5); p.g([(14,23),(14,27),(138,27),(138,23)],'#2f86a8',.4); [p.o(x,17,5,5,'#33304a') for x in(34,56,100,122)]
def daylight(lat): d=math.radians(-23.44); a=math.radians(lat); return 2*math.degrees(math.acos((math.sin(math.radians(-.833))-math.sin(a)*math.sin(d))/(math.cos(a)*math.cos(d))))/15
def r_light(p,j):
    """twenty-four hours of the shortest day: the lit ones yellow; under it Bremen's"""
    for y,lat,c in((58,j['where']['lat'],None),(12,53.08,None)):
        h=daylight(lat); a=12.4-h/2
        for i in range(24): l=max(0,min(1,min(i+1,a+h)-max(i,a))); p.g([(6+i*10.4,y),(6+i*10.4,y+28),(15+i*10.4,y+28),(15+i*10.4,y)],'#27396b',.4); (p.g([(6+i*10.4,y),(6+i*10.4,y+28*l),(15+i*10.4,y+28*l),(15+i*10.4,y)],GOLD,.2) if l>.05 else None)
        p.t(f'{h:.0f} h',280,y+8,19,'#a8620f')
def r_visa(p,j):
    p.g([(30,6),(30,94),(104,94),(104,6)],'#7a2f45'); p.o(67,60,17,17,'#e9b64a'); p.g([(46,22),(46,28),(88,28),(88,22)],'#e9b64a',.4); p.g([(130,10),(130,90),(272,90),(272,10)],'#eef3e6'); p.l([(200,10),(200,90)],.8); p.l([(144,24),(144,76),(190,76),(190,24),(144,24)],1.6,'#c9432f'); [p.l([(212,74-i*14),(258-i%2*14,74-i*14)],1.3,'#9aa2ae') for i in range(4)]
def r_van(p,j):
    p.g([(60,18),(60,88),(190,88),(190,18)],'#e9a732'); p.g([(190,18),(190,68),(222,68),(240,44),(240,18)],'#d9482f'); p.g([(198,44),(198,62),(218,62),(230,44)],'#dff0f2',.6); [ (p.o(x,16,12,12,'#33304a'),p.o(x,16,5,5,'#dfe6e6')) for x in(90,212)]
    p.g([(76,34),(76,58),(98,68),(120,58),(120,34)],'#fdf6e8'); p.g([(92,34),(92,48),(104,48),(104,34)],'#2f7a6a',.5); p.l([(14,4),(290,4)],1.2); p.tree(270,4,40)
def r_street(p,j):
    """her door and theirs, in one street"""
    for x,c,h in((12,'#e9b77c',58),(62,'#d9774a',66),(112,'#f1dcbc',56),(162,'#c9432f',64),(212,'#e9c79e',58)):
        p.g([(x,8),(x,h),(x+24,h+22),(x+48,h),(x+48,8)],c); [p.g([(x+a,h-18),(x+a,h-6),(x+a+10,h-6),(x+a+10,h-18)],'#cfe3e6',.5) for a in(8,30)]
    p.g([(28,8),(28,32),(42,32),(42,8)],'#2a62b0'); p.g([(178,8),(178,32),(192,32),(192,8)],'#f08a3a'); p.l([(2,8),(280,8)],1.4); p.l(curve([(36,2),(90,-3),(150,-3),(184,2)],5),1.6,'#c9432f')
def r_friend(p,j):
    """two cups at one table: Mette's and hers"""
    p.g([(20,14),(20,22),(280,22),(280,14)],'#b98a5a')
    for x,c,d in((74,'#d9482f',-1),(196,'#2a62b0',1)): p.g([(x,22),(x-4,62),(x+34,62),(x+30,22)],c); p.o(x+15,62,19,5,'#5a3a34',.8); p.l(curve([(x+(-3 if d<0 else 33),54),(x+(-18 if d<0 else 48),48),(x+(0 if d<0 else 30),32)],5),2.6,c); [p.l(curve([(x+8+i*12,70),(x+4+i*12,80),(x+11+i*12,92)],4),1.1,'#9aa8bd') for i in(0,1)]
def r_rain(p,j): d_bremen(p)
def r_wet(p,j): d_marsk(p)
def r_dunes(p,j): W_dunes(p)
def reasons(j):
    """which reasons are true and say most, the first two are drawn"""
    a=j['asks']; w=[]; id=j['id']
    if id=='new': return []
    w+={'marsk':[r_station],'fjord-falk':[],'nordhavn-studio':[],'gruen-hoch-drei':[],'terra-nord':[r_van],'tidewater-partners':[r_visa],'bygd':[r_light],'groenn-by':[r_light]}.get(id,[])
    if 'licence' in a: w.append(r_licence)
    if j['years'] and j['years']!=2 or id in('terra-nord','freie-flaeche'): w.append(r_years)
    if j['language'].get('asks'): w.append(r_language)
    w.append(r_station) if j['city']!='Bremen' and r_station not in w else None; return w[:2] if len(w)>1 else (w+[r_licence if 'licence' in a else r_language])[:1]
# ------------------------------------------------------------ the field book, the advertisement
def fieldbook(s,v,j,x,y,w,h,t=0):
    cov=flat(v,x-6,y-6,w+12,h+12,t); thrown(s,v,cov,14); s.area([(a,b+5) for a,b in cov],'#6f2c34'); s.area(cov,'#b5502f',along=2,edge=.9)
    P=((x,y,w/2-3,h),(x+w/2+3,y,w/2-3,h)) if v.desk else ((x,y,w,h*.55),(x,y+h*.55+6,w,h*.45-6))
    for a,b,c,d in P:
        for e in(3.4,1.7): s.area(quad(a+e*.6,b+e,c,d,.6),'#e6d6b4',edge=.4,edge_colour='#9a8670')
        s.area(flat(v,a,b,c,d),'#fff8e6',along=1,length=30,edge=.6,edge_colour='#9a8670'); s.strokes([([(a+12+m*13,b+12+n*13),(a+12.8+m*13,b+12+n*13)],.75,'#b9c9cc',.7) for m in range(int((c-18)/13)) for n in range(int((d-16)/13))])
    if v.desk:
        for i in range(int(h/17)): b=y+11+i*17; s.line([(x+w/2-8,b),(x+w/2-5,b-4.5),(x+w/2+5,b-4.5),(x+w/2+8,b)],1.7,'#4a5672')
    else:
        b=y+h*.55+3
        for i in range(int(w/17)): a=x+10+i*17; s.line([(a,b-8),(a-4,b-5),(a-4,b+5),(a,b+8)],1.7,'#4a5672')
    z=15.5; R=reasons(j); nibble(s,v,cov,16,1.4); why=' '.join(j['why']); (a,b,c,d)=P[0]; n=len(wrap(why,B7,z,c-32)); v.say('why.head','Why',20,a+17,b+28,c-32,'#b5402a'); v.say('why',why,z,a+17,b+50,c-32,NAVY,9,700,lead=1.27)
    def f(r,a,b,c,d):
        t=TOLD.get(r); u=0
        if t:                                            # what the drawing means, in words of the page above it
            name,text=t[0],t[1](j); two=name=='tongue' and v.desk; u=v(22,40 if two else 22); v.say(name,text,v(15,14.5),a+v(17,24 if a<v.w/2-60 else 18),b+13,c-32,'#6a3f26',2 if two else 1,700,lead=1.16)
        d-=u; r(Pen(s,a+(c-min(c-34,d*3))/2,b+u,min(c-34,d*3),min(d,(c-34)/3)),j)
    up=lambda r:(v(22,40 if r is r_language else 22) if r in TOLD else 0); hi=(c-34)/3
    e=b+50+(n-1)*z*1.27+12; g=b+d-e-10
    if R and g>30: k=min(g,hi+up(R[0])); f(R[0],a,e+max(0,(g-k)/2),c,k)
    if j['id']=='new': v.say('years','they ask 5, you have 6',15,a+v(17,24),e+18,c-32,'#6a3f26',1,700); v.say('tongue','Danish B2 asked, you have B2',v(15,14.5),a+v(17,24),e+42,c-32,'#6a3f26',2,700,lead=1.16)
    (a,b,c,d)=P[1]; m=len(wrap(j['watch'],B7,z,c-34)); v.say('watch.head','Watch out',20,a+18,b+28,c-34,'#8a5a1a'); v.say('watch',j['watch'],z,a+18,b+50,c-34,NAVY,5,700,lead=1.27); e=b+50+(m-1)*z*1.27+12; g=b+d-e-10
    if len(R)>1 and g>30: k=min(g,hi+up(R[1])); f(R[1],a,e+max(0,(g-k)/2),c,k)
def tongue_says(j): L=j['language']; import re; m=re.search(r'\b([ABC][12])\b',L['asks'] or ''); a=(L['name']+(' '+m[1] if m else '')) if L.get('name') and not(' or ' in (L['asks'] or '')) else L['asks']; h=L['has']; return ('English is fine, you have C1' if 'fine' in (L['asks'] or '') else f"{a} asked, "+('yours is native' if h=='native' else 'you have none' if h in('none','') else f"you have {h}"))
TOLD={r_years:('years',lambda j:f"they ask {j['years'] or 0}, you have 6"),r_language:('tongue',tongue_says),r_light:('light',lambda j:f"daylight: {j['city']} {daylight(j['where']['lat']):.0f} h, Bremen {daylight(53.08):.0f} h")}
def W_park(p): p.l(curve([(0,24),(80,40),(170,20),(300,38)],6),1.2); p.f([(0,4),(0,24),(80,40),(170,20),(300,38),(300,4)],'#c9dc9a'); [p.tree(x,y,h) for x,y,h in((34,30,56),(74,38,44),(150,24,62),(236,30,50),(272,34,40))]; p.g([(100,30),(100,36),(128,36),(128,30)],'#b98a5a')
def W_street(p): 
    for x,c,h in((0,'#e9b77c',62),(150,'#d9774a',70),(240,'#e9c79e',60)): p.g([(x,12),(x,h),(x+28,h+20),(x+56,h),(x+56,12)],c)
    p.l([(0,12),(300,12)],1.6); [p.tree(x,12,72) for x in(80,122,222)]
def W_dunes(p): p.f([(0,8),(40,40),(90,22),(150,70),(210,26),(300,14),(300,4),(0,4)],'#f0cf94'); p.l(curve([(0,8),(40,40),(90,22),(150,70),(210,26),(300,14)],7),1.4); [p.tuft(x,y,26,8) for x,y in((38,38),(52,34),(140,62),(152,68),(166,58),(200,30))]; p.tide(236,300,14)
def W_yard(p): p.g([(0,10),(0,92),(90,92),(90,60),(40,60),(40,10)],'#d8795a'); p.l(curve([(70,40),(130,60),(210,50),(230,24),(150,10),(80,16),(70,40)],7),2,'#c9432f'); [p.o(x,y,14,14,'#9dbb62') for x,y in((130,78),(260,72),(280,34),(110,34))]; p.o(180,34,30,12,'#a9d3e2')
def W_house(p): 
    for x in(6,86,166): p.g([(x,12),(x,72),(x+58,72),(x+58,12)],('#e9b77c','#f1dcbc','#d9774a')[x//80]); [p.g([(x+a,b),(x+a,b+11),(x+a+11,b+11),(x+a+11,b)],'#cfe3e6',.5) for a in(8,24,40) for b in(20,38,56)]
    p.tree(74,12,46); p.tree(244,12,58); p.tree(276,12,40); p.l([(0,12),(300,12)],1.4)
def W_river(p): p.f([(0,34),(110,60),(200,44),(300,66),(300,40),(200,18),(110,34),(0,8)],'#a9d3e2'); p.l(curve([(0,34),(110,60),(200,44),(300,66)],7),1.3,'#2f7ab0'); p.l(curve([(0,8),(110,34),(200,18),(300,40)],7),1.3,'#2f7ab0'); p.f(curve([(120,46),(160,52),(210,34),(160,30),(120,46)],5),'#c9dc9a'); [p.tree(x,y,34) for x,y in((30,44),(70,58),(250,62))]; [p.tuft(x,y,20) for x,y in((40,4),(90,18),(240,10))]
def W_bridge(p): p.tide(0,300,14); p.l(curve([(10,30),(150,64),(290,30)],9),4,'#a8623c'); p.l(curve([(10,46),(150,80),(290,46)],9),1.6); [p.l([(10+i*28,30+34*math.sin(math.pi*i/10)),(10+i*28,46+34*math.sin(math.pi*i/10))],1) for i in range(11)]; [p.l([(x,8),(x,52)],2.6) for x in(96,204)]; p.f([(0,4),(0,30),(24,30),(40,4)],'#c9dc9a'); p.f([(300,4),(300,30),(276,30),(260,4)],'#c9dc9a')
def W_roof(p): p.g([(20,6),(20,56),(280,56),(280,6)],'#e9b77c'); [p.g([(34+i*34,18),(34+i*34,42),(52+i*34,42),(52+i*34,18)],'#cfe3e6',.6) for i in range(7)]; p.g([(14,56),(14,66),(286,66),(286,56)],'#7a5a48'); [p.tuft(22+i*13,66,24,7) for i in range(20)]
def W_play(p): p.f([(0,4),(0,16),(300,16),(300,4)],'#f0cf94'); p.l([(30,16),(52,84),(74,16)],2,'#c9432f'); p.l([(110,16),(132,84),(154,16)],2,'#c9432f'); p.l([(52,84),(132,84)],2.2,'#c9432f'); p.l([(80,84),(74,34)],1); p.l([(98,84),(92,34)],1); p.g([(70,30),(70,34),(96,34),(96,30)],'#2a62b0'); p.l([(190,16),(190,70),(210,70),(270,18)],3,'#2f86a8'); p.tree(286,16,60)
def W_wood(p): [p.tree(12+i*24+(i*7)%9,8+(i*5)%12,54+(i*17)%34) for i in range(12)]; p.l([(0,8),(300,10)],1.2)
def W_coast(p): p.tide(0,170,20); p.f([(150,4),(160,24),(188,30),(200,64),(240,72),(300,76),(300,4)],'#d9b98a'); p.l([(150,8),(160,24),(188,30),(200,64),(240,72),(300,76)],1.5); [p.tuft(x,70+(x-220)*.06,16) for x in(220,244,268,288)]; p.l(curve([(20,30),(34,38),(48,30),(62,38),(76,30)],5),1.1,'#2f7ab0'); [p.o(x,12,7,5,'#c0b4b0') for x in(152,140,128)]
def W_garden(p):
    p.f([(0,2),(300,2),(260,96),(40,96)],'#e9d3a4'); [p.g([(150+d*a,8),(150+d*(a+44),8),(150+d*(a+38)*.8,46),(150+d*a*.8,46)],'#8fae5a') for d in(-1,1) for a in(14,72)]; [p.g([(150+d*a,54),(150+d*(a+36),54),(150+d*(a+30)*.8,90),(150+d*a*.8,90)],'#8fae5a') for d in(-1,1) for a in(14,62)]; p.o(150,50,15,9,'#a9d3e2'); p.l([(150,50),(150,94)],1.4,'#2f7ab0'); [p.g([(150+d*62,46),(150+d*68,66),(150+d*74,46)],'#4f7a44') for d in(-1,1)]
def W_square(p): [p.l([(10+i*32,6),(50+i*24,60)],.8) for i in range(9)]; [p.l([(10+i*13,6+i*18),(270-i*8,6+i*18)],.8) for i in range(4)]; [p.tree(x,40,56) for x in(70,130,196)]; p.g([(96,16),(96,22),(150,22),(150,16)],'#b98a5a'); p.g([(230,40),(230,80),(290,80),(290,40)],'#d9774a')
def W_site(p): p.f([(0,4),(0,14),(110,14),(140,30),(180,12),(300,12),(300,4)],'#c98a5a'); p.g([(30,20),(30,44),(82,44),(82,20)],'#f3b63c'); p.g([(50,44),(54,68),(80,68),(80,44)],'#dff0f2'); [p.o(x,18,10,10,'#33304a') for x in(40,72)]; p.l([(82,40),(120,84),(160,58)],5,'#f3b63c'); p.g([(152,60),(168,60),(176,40),(158,44)],'#5a5a6e'); [p.l([(220+i*22,12),(220+i*22,40)],2,'#c9432f') for i in range(4)]; p.l([(220,36),(286,36)],1.4,'#c9432f')
def W_model(p): p.g([(10,6),(60,34),(290,34),(260,6)],'#f0dcb4'); [p.g([(x,y),(x,y+h),(x+26,y+h),(x+26,y)],'#fffaf0') for x,y,h in((70,20,36),(110,24,22),(220,18,46))]; [p.o(x,y+12,8,8,'#9dbb62') for x,y in((150,14),(172,20),(196,12),(60,12))]; [p.l([(x,y),(x,y+8)],1) for x,y in((150,10),(172,16),(196,8),(60,8))]
def W_dyke(p): d_marsk(p)
WORK={'marsk':W_dyke,'blau-gruen-partner':lambda p:d_bremen(p),'stadt-luebeck-gruenflaechen':W_street,'kystnaer':lambda p:d_bergen(p),'fjord-falk':lambda p:d_aarhus(p),'bygd':lambda p:d_trondheim(p),'groenn-by':W_street,'studio-weide':W_yard,'polder-office':W_river,'kante-landskab':W_square,'nordhavn-studio':W_coast,'broen':W_bridge,'atelier-loop':W_park,'ooststroom':W_roof,'hav-hede':W_dunes,'gruen-hoch-drei':W_park,'municipality-of-ghent':W_play,'parkwerk':W_site,'skov-studio':W_wood,'tidewater-partners':W_coast,'lindholm-ko':W_park,'freie-flaeche':W_model,'waterlinie':W_river,'bolig-nord':W_house,'haus-der-gaerten':W_garden,'fold':W_model,'stadtgruen-kiel':W_street,'groenbedrijf-zuid':W_square,'alster-plan':W_park,'rand':W_square,'tuin-tijd':W_garden,'city-of-vejle':W_dyke,'terra-nord':W_park,'studio-mol':W_square}
def printed(s,v,j,x,y,w,h,t=0):
    """their own advertisement: a band in their colour, their name and the role as words, a small print of what they do"""
    n=sum(map(ord,j['id'])); c=('#2f7a6a','#c9562f','#2a62a0','#8a3f58','#b9862f','#4f7a44')[n%6]; q=flat(v,x,y,w,h,t); thrown(s,v,q,6); s.area([(a,b+2) for a,b in q],'#9a9a94'); s.area(q,('#f6f3e6','#eef3f0','#fbf0dc')[n%3],along=1,edge=.7,edge_colour='#7a8088'); s.area([at(q,0,0),at(q,1,0),at(q,1,.055),at(q,0,.055)],c); s.line([at(q,.5,.06),at(q,.505,.99)],.5,'#c2cacc')
    g=h-66; WORK.get(j['id'],W_coast)(Pen(s,x+14,y+58,w-28,g)); nibble(s,v,q,17); z=min(17,(w-26)/wide(j['company'],B9,1)); v.say('ad.office',j['company'],round(z,1),x+13,y+25,w-24,c); v.say('ad.role',j['role'],min(13,round((w-26)/wide(j['role'],B7,1),1)),x+13,y+42,w-24,'#4a4a5e',weight=700)
# ------------------------------------------------------------ what she has of this job alone, and what lies about there
def find(s,v,k,x,y,w,h,seed=1):
    cx,cy=x+w/2,y+h/2; r=random.Random(seed)
    if k=='shell':
        for a,b,z in((cx-14,cy+4,15),(cx+16,cy-8,11)): long_(s,v,a,b+3,z,z*1.6,.45); F=[(a+z*math.cos(t),b+4-z*.95*math.sin(t)) for t in np.linspace(-.25,3.4,16)]; s.area(F+[(a,b+z*.7)],'#f6e3cc',edge=.8); [s.line([(a,b+z*.6),(a+z*.9*math.cos(t),b+4-z*.85*math.sin(t))],.8,'#c98a6a') for t in np.linspace(.1,3.0,9)]
    if k=='mussel':
        for a,b,d in((cx-15,cy,.3),(cx+13,cy+8,-.6),(cx+10,cy-14,1.8)): f=lambda u,z:(a+u*math.cos(d)-z*math.sin(d),b+u*math.sin(d)+z*math.cos(d)); long_(s,v,a,b+2,16,16,.4); s.area(curve([f(-15,0),f(-4,-7),f(12,-6),f(16,1),f(6,7),f(-15,0)],5),'#33426f',edge=.8); s.line(curve([f(-11,-1),f(2,-4),f(12,-3)],5),1.6,'#9fb4dc')
    if k=='leaves': [leaf_(s,v,cx+a,cy+b,l,d,c) for a,b,l,d,c in((-16,6,17,20,'#c9682f'),(14,-8,14,140,'#e0a23a'),(12,14,11,250,'#a8482f'))]
    if k=='cone':
        long_(s,v,cx,cy+8,20,36); s.area(oval(cx,cy,13,19),'#6d4632',edge=.8); [s.area(oval(cx-9+q*6+(i%2)*3,cy-14+i*5.4,4.4,3.2),('#b98058','#96603f')[(i+q)%2],edge=.5) for i in range(6) for q in range(4) if abs(-9+q*6+(i%2)*3)<13-abs(i-2.4)*2]; [s.line([(cx+20+i*3,cy+16-i*2),(cx+34+i*4,cy-10+i*7)],1.1,'#4f7a44') for i in range(4)]
    if k=='feather': feather_(s,v,cx-20,cy+16)
    if k=='twig': s.line(curve([(cx-36+v.sun*-5,cy+18),(cx+36,cy-10)],5),2.4,SH); s.line(curve([(cx-36,cy+12),(cx-6,cy-1),(cx+38,cy-15)],6),2.6,'#7a4a3a'); [s.line([(cx-20+i*15,cy+4-i*6),(cx-14+i*17,cy-12-i*5)],1.4,'#7a4a3a') for i in range(4)]; [s.area(oval(cx-13+i*17,cy-13-i*5,2.8,4),'#a9b060',edge=.5) for i in range(4)]
    if k=='stones': [pebble_(s,v,cx+a,cy+b,z,c,i) for i,(a,b,z,c) in enumerate(((-18,8,13,'granite'),(12,-6,10,'ochre'),(18,14,7,'slate')))]
    if k=='chalk': [ (s.area([(cx-24+i*4-v.sun*4,cy-10+i*13),(cx+18+i*2-v.sun*4,cy-14+i*15),(cx+18+i*2-v.sun*4,cy-6+i*15),(cx-24+i*4-v.sun*4,cy-2+i*13)],SH,strength=.5,over=True),s.area([(cx-24+i*4,cy-14+i*13),(cx+18+i*2,cy-18+i*15),(cx+18+i*2,cy-10+i*15),(cx-24+i*4,cy-6+i*13)],c,edge=.7)) for i,c in enumerate(('#fdf6e8','#8fc6da','#f0a552'))]
def feather_(s,v,x,y): s.area([(x-v.sun*4,y+4),(x+26,y-20),(x+22,y-2)],SH,strength=.4,over=True); feather0(s,x,y)
def feather0(s,x,y): s.area(curve([(x,y),(x+14,y-18),(x+38,y-32),(x+34,y-14),(x+14,y-1),(x,y)],6),'#f8f2ea',edge=.6); s.area(curve([(x+19,y-18),(x+38,y-32),(x+34,y-14),(x+22,y-6),(x+19,y-18)],5),'#2f3550'); s.line([(x-6,y+6),(x+17,y-11),(x+37,y-31)],1.1,'#c98a5a')
def o_bridge(s,v,j,x,y,w,h):
    """the footbridge drawings, a set of them"""
    for i in(2,1,0): q=flat(v,x+i*5,y+i*5,w-10,h-10,2+i*2); thrown(s,v,q,4); s.area(q,'#d3e4ee' if i else '#e6f0f4',edge=.7)
    W_bridge(Pen(s,x+8,y+h*.12,w-28,h*.4)); a=y+h*.68; s.line([(x+12,a),(x+w-22,a)],1,'#33507a'); [s.line([(x+12+i*(w-34)/6,a-5),(x+12+i*(w-34)/6,a+5)],1,'#33507a') for i in range(7)]
def o_tray(s,v,j,x,y,w,h):
    r=random.Random(3); q=flat(v,x+4,y+6,w-8,h-14,2); thrown(s,v,q,10); s.area([(a,b+6) for a,b in q],'#4a3440'); s.area(q,'#6a4a40',edge=.9)
    for i in range(110): a,b=at(q,r.uniform(.05,.95),r.uniform(.08,.94)); s.area(oval(a,b,r.uniform(2,4)),r.choice(('#8fae4c','#c9562f','#5f8a44','#d9a04a','#b9c860')),edge=.3)
def o_pass(s,v,j,x,y,w,h):
    q=flat(v,x+w*.2,y+4,w*.56,h-8,-6); thrown(s,v,q,6); s.area([(a+2,b+3) for a,b in q],'#4a1f30'); s.area(q,'#7a2f45',edge=.9); c=at(q,.5,.42); s.area([oval(*c,12),oval(*c,8)],'#e9b64a'); s.area(oval(*c,4),'#e9b64a'); s.area([at(q,.22,.74),at(q,.78,.74),at(q,.78,.79),at(q,.22,.79)],'#e9b64a')
def o_photo(s,v,j,x,y,w,h):
    """the photograph of the bath that she keeps: high summer, the white triangle in the blue"""
    q=turned(x+4,y+4,w-10,h-8,5); thrown(s,v,q,8); s.area(q,'#fffaf0',edge=.7); m=lambda u,z:at([at(q,.06,.06),at(q,.94,.06),at(q,.94,.84),at(q,.06,.84)],(u+1)/2,(z+1)/2); k=w/120
    s.area([m(-1,-1),m(1,-1),m(1,1),m(-1,1)],'#2f9ab8',along=2); s.area([m(-1,-1),m(1,-1),m(1,-.7),m(-1,-.62)],'#7fa05a'); s.area([m(.6,-.7),m(1,-.7),m(1,1),m(.25,1)],'#e0cdb0'); s.area([m(-.95,-.15),m(-.62,-.48),m(.62,-.42),m(.3,.92)],'#a8623c'); s.area([m(-.88,-.17),m(-.6,-.44),m(.6,-.39),m(.28,.82)],'#fffaf0',edge=.6); s.area([m(.1,-.06),m(.46,-.06),m(.22,.46),m(-.1,.24)],'#1f6a9a',edge=.6); s.area(oval(*m(-.42,-.24),9*k,4.4*k),'#1f6a9a',edge=.6); s.area([m(-.12,-.26),m(.1,-.25),m(.06,-.12),m(-.17,-.13)],'#6fc0b0',edge=.5); r=random.Random(2)
    for i in range(46): u=r.uniform(-.55,.5); s.area(oval(*m(u,r.uniform(-.36,-.08)+max(0,u+.2)*.5),1.3*k),r.choice((RED,'#e9a732','#3f8a6a','#e8a07a','#8a3f58')))
    s.area([m(.44,-.3),m(.54,-.3),m(.54,-.02),m(.44,-.02)],'#c9382a',edge=.4)
def o_auger(s,v,j,x,y,w,h):
    a,b=x+8,y+h-8; s.area([(a-v.sun*8,b+3),(a+60-v.sun*8,b-46),(a+66-v.sun*8,b-38),(a+4-v.sun*8,b+9)],SH,strength=.5,over=True); s.area([(a,b-6),(a+58,b-54),(a+63,b-47),(a+4,b+1)],'#8fa3b8',edge=.8); s.area([(a+5,b-7),(a+52,b-46),(a+55,b-43),(a+8,b-3)],'#5a4a48'); s.area([(a+5,b-7),(a+24,b-23),(a+27,b-19),(a+8,b-3)],'#4a7a8a'); s.line([(a+58,b-50),(a+76,b-64)],4.4,'#8fa3b8'); s.line([(a+66,b-76),(a+86,b-52)],6,'#b9743a'); feather_(s,v,x+w-50,y+h-6)
def o_sedge(s,v,j,x,y,w,h):
    """a sedge in its pot: it stands wet and it stands dry"""
    a,b=x+w*.5,y+h*.62; r=random.Random(3); long_(s,v,a,b+6,38,60); s.area(oval(a,b,22,18),'#cf6a3c',edge=.9); s.area(oval(a,b,18,14),'#4a3034'); L=[]
    for i in range(90): t=r.uniform(0,6.28); l=r.uniform(20,44); L.append(([(a+t%1*3,b),(a+l*.6*math.cos(t),b-6+l*.5*math.sin(t)),(a+l*math.cos(t),b+l*.72*math.sin(t))],1.8,r.choice(('#4f8a44','#8fb04a','#c9a850','#2f6a40',FROST)),.25))
    s.strokes(L)
def o_torch(s,v,j,x,y,w,h): 
    a,b=x+w*.5,y+h*.6; s.area(oval(a,b,w*.6,h*.55),'#ffd98a',soft=14,strength=.55,over=True); thrown(s,v,oval(a,b+6,30,14),6,.5); s.line(curve([(a-14,b+4),(a-42,b-6),(a-28,b-34),(a+10,b-40),(a+42,b-26),(a+38,b),(a+14,b+4)],8),6.5,'#c9432f'); s.line(curve([(a-14,b+3),(a-40,b-6),(a-28,b-32),(a+10,b-38)],8),1.2,'#ffb08a'); s.area(quad(a-18,b-10,36,24),'#33405e',edge=1); s.area(oval(a,b+2,10.5),'#fff3b8',edge=1.4,glow=True); s.area(oval(a,b+2,5),'#ffffff',glow=True)
def o_marram(s,v,j,x,y,w,h):
    r=random.Random(6); a,b=x+w*.4,y+h*.8; s.strokes([([(a,b),(a+(w*.5)*u*.4,b-h*.5),(a+w*.55*u,b-h*r.uniform(.5,.95))],1.7,r.choice(('#c9b25a','#8fa04a','#e6cf7a')),.3) for u in [r.uniform(-.5,1) for _ in range(34)]]); s.line([(a-8,b-6),(a+10,b-9)],3,'#c9432f'); find(s,v,'shell',x+w*.4,y+h*.35,w*.6,h*.6)
def o_letters(s,v,j,x,y,w,h):
    """the form letter, folded in three, as it came"""
    q=flat(v,x+8,y+6,w-18,h-14,5); thrown(s,v,q,6); s.area(q,'#f3f1ea',edge=.7); [s.line([at(q,0,a),at(q,1,a)],1.1,'#b9bcc4') for a in(.33,.66)]; [s.line([at(q,.12,.12+i*.09),at(q,(.86,.8,.88,.5)[i%4],.12+i*.09)],1,'#8a93a8') for i in range(9)]
OWN={'marsk':o_auger,'blau-gruen-partner':o_sedge,'fjord-falk':o_photo,'bygd':o_torch,'broen':o_bridge,'ooststroom':o_tray,'tidewater-partners':o_pass,'hav-hede':o_marram,'atelier-loop':o_letters,'stadt-luebeck-gruenflaechen':'feather','kystnaer':'mussel','groenn-by':'stones','studio-weide':'chalk','polder-office':'chalk','kante-landskab':'shell','nordhavn-studio':'shell','gruen-hoch-drei':'twig','municipality-of-ghent':'chalk','parkwerk':'leaves','skov-studio':'cone','lindholm-ko':'mussel','freie-flaeche':'stones','waterlinie':'mussel','bolig-nord':'stones','haus-der-gaerten':'leaves','fold':'shell','stadtgruen-kiel':'feather','groenbedrijf-zuid':'leaves','alster-plan':'leaves','rand':'stones','tuin-tijd':'cone','city-of-vejle':'stones','terra-nord':'shell','studio-mol':'leaves'}
SMALL_={'marsk':'feather','blau-gruen-partner':'leaves','fjord-falk':'mussel','broen':'twig','hav-hede':'shell','new':'mussel'}
def own_(s,v,j,x,y,w,h,t=0): f=SMALL_.get(j['id'],OWN.get(j['id'],'shell')) if v.big or j['id']=='new' else OWN[j['id']]; find(s,v,f,x,y,w,h,len(j['id'])) if isinstance(f,str) else f(s,v,j,x,y,w,h)
def wellies(s,v,x,y,k=1.08):
    for m in(-1,1): X=x+m*28*k; e=v.sun; s.area([(X-20*k,y+10),(X+20*k,y+34),(X-e*230+24,y+150),(X-e*250-24,y+118)],'#232a55',strength=.5,over=True,soft=3)
    boots(s,v,x,y,k)
# ------------------------------------------------------------ five ways to lay it out (phone), three on the computer; chosen by what there is
B=(20,350)
PH=[dict(next=(18,650,354,166,-1),pay=(14,836,362,128,.4),week=(12,984,336,98,-.6),way=(146,1104,230,82,1.4),jar=(20,1116,108,58),note=(14,1206,234,80,-1.4),own=(262,1198,114,94),book=(20,1310,350,430),advert=(20,1764,212,124,-1.6),boots=(195,1916),H=1996),
    dict(next=(12,650,238,196,-1.6),own=(236,646,148,152),pay=(14,866,362,128,-.4),note=(18,1012,234,80,1),jar=(268,1024,106,58),week=(42,1112,336,98,.7),way=(14,1230,232,82,-1.4),book=(20,1336,350,430),advert=(166,1792,212,124,1.8),boots=(195,1944),H=2024),
    dict(next=(20,656,316,172,-.8),pay=(14,888,362,128,.3),way=(14,1036,232,82,1.2),jar=(264,1050,110,58),week=(44,1138,336,98,.6),own=(12,1252,108,90),note=(138,1258,236,80,1.6),book=(20,1362,350,430),advert=(16,1816,212,124,-2),boots=(195,1968),H=2048),
    dict(next=(28,654,334,232,0),pay=(14,910,362,128,-.4),note=(14,1058,234,80,-1.6),own=(262,1050,112,92),way=(144,1158,232,82,1.2),jar=(18,1170,108,58),week=(12,1262,336,98,-.6),book=(20,1386,350,430),advert=(162,1842,212,124,1.6),boots=(195,1994),H=2074),
    dict(next=(56,654,280,150,1),pay=(14,824,362,128,-.3),week=(40,972,336,98,.5),jar=(18,1100,108,58),way=(144,1090,232,82,-1.2),own=(14,1186,110,90),note=(138,1192,236,80,1.4),book=(20,1296,350,410),advert=(90,1730,212,124,-1.4),boots=(195,1882),H=1962)]
def mirror_(d): 
    o={}
    for n,q in d.items(): o[n]=(1440-q[0]-q[2],)+tuple(q[1:4])+tuple(-a for a in q[4:]) if n not in('book','boots') else q
    return o
D0=dict(next=(40,500,344,168,-1),own=(388,516,82,86),pay=(36,682,432,140,.4),book=(486,498,468,326),week=(986,502,396,104,.5),way=(984,624,222,84,-1),jar=(996,722,118,60),note=(1136,738,244,82,1),advert=(1218,614,204,114,1.4),boots=(720,862))
D1=dict(D0,next=(40,500,286,176,-1.4),own=(318,496,156,160),pay=(36,690,432,136,.4))
D2=dict(D0,next=(44,498,340,214,0),pay=(36,724,432,118,.3),own=(394,520,76,86))
for q in PH: q['boots']=(195,q['boots'][1]+34); q['H']+=34
DK=[D0,mirror_(D1),D0|dict(next=(44,502,330,158,-.8),pay=(36,696,432,130,.4)),D2,mirror_(D0|dict(next=(90,504,300,160,1),own=(396,520,80,90)))]
def arrangement(j): k=kind_of(j); return {'forms':2,'laptop':3,'sketch':2}.get(k) if k in('forms','laptop','sketch') else 1 if j['id'] in('fjord-falk','broen','hav-hede') else 4 if j['st'] in('over','no') else 0
def far_row(v):
    for n in v.W: pass
INS=(974,1326,1026,1250,962); EXTRA=v_extra=(208,184)      # where the large thing is let in on the phone, and how much longer the page gets: phone, computer
def with_large(desk,arr):
    m=dict((DK if desk else PH)[arr])
    if not desk:
        i=INS[arr]; m={k:((q[0],q[1]+EXTRA[0])+tuple(q[2:]) if k!='H' and q[1]>=i else q) for k,q in m.items()}; m['large']=(18,i+8,354,184); m['H']=PH[arr]['H']+EXTRA[0]; return m
    flip=arr in(1,4); n=m['next']; h=min(n[3],176); b=dict(next=(40,500,430,max(h,160))+tuple(n[4:]),pay=(36,688,432,136,.4),large=(46,846,420,180),book=(486,498,468,330),week=(986,502,396,104,.5),way=(984,624,250,86,-1),jar=(1256,636,120,62),note=(1010,740,262,84,1),own=(1296,734,84,86),advert=(1100,852,236,136,1.4)); b.update(dict(next=(40,498,430,206,0),pay=(36,722,432,118,.3),large=(46,862,420,170)) if arr==3 else {}); b=mirror_(b) if flip else b; b["boots"]=(720,1046); return b
def M(v): return with_large(v.desk,v.arr) if getattr(v,'big',False) else (DK if v.desk else PH)[v.arr]
def fixed(s,v,j):
    import large
    m=M(v); lamplit(s) 
    if s.night: s.lamp(v.w/2,v(1300,690),v(330,640),'#ffb45a',.34,v(2.0,.42)); 
    sheet_pay(s,v,j,*m['pay']); tools(s,v,j,*m['week']); ticket(s,v,j,*m['way']); glass(s,v,j,*m['jar']); (large.LARGE[j['id']](s,v,*m['large']) if v.big else None); own_(s,v,j,*m['own'][:4]); fieldbook(s,v,j,*m['book'])
    if not j.get('note'): n=m['note']; find(s,v,'leaves' if v.ground in('turf','setts','slabs') else 'shell' if v.ground=='sand' else 'twig',n[0]+60,n[1]+6,90,64,7)
    x,y=m['boots']; c='#fff6e0' if not v.dark else NAVY
    if not v.dark or s.night: s.area(box(-60,y-v(34,12),v.w+120,240),'#1f2748',soft=v(30,20),strength=.62,over=True); c='#fff6e0'
    wellies(s,v,x,y); z=v(18,20)
    v.say('today','Today',18,*v((215,y-16,115),(1080,y+22,90)),c,align=v('center','left'))
    if v.desk: v.say('prev','',z,x-330,y+22,270,c,align='right',lead=1.1); v.say('following','',z,x+60,y+22,270,c,lead=1.1); v.say('all','All 34',18,x-300+540,y+22,90,c,align='right')
    else: v.say('prev','',z,20,y+30,112,c,3,lead=1.1); v.say('following','',z,258,y+30,112,c,3,align='right',lead=1.1); v.say('all','All 34',18,60,y-16,115,c,align='center')
def header(v,j):
    c=v.sky; n=j['company']; m=v(350,760); z=v(46,64); x=v(20,64); two=wide(n,B9,z)>m
    if two:
        z2=z*m/wide(n,B9,z)
        if z2>=v(38,46): z=z2; two=False
    if two: a=n.split(' '); k=min(range(1,len(a)),key=lambda i:abs(len(' '.join(a[:i]))-len(' '.join(a[i:])))); z=min(v(44,56),z*min(m/wide(l,B9,z) for l in(' '.join(a[:k]),' '.join(a[k:]))))
    y=v(98,104) if not two else v(86,84); v.say('office',n,round(z,1),x,y,m,c,2 if two else 1,lead=1.0); y+=(z*1.0 if two else 0)+v(33,38); v.say('role',j['role'],v(18.5,23),x,y,m,c,weight=700); y+=v(23,29); v.say('city',j['city'],v(18.5,23),x,y,m,'#ffd98a',weight=700); y+=v(32,40); v.say('verdict',j['head'],v(22,29),x,y,getattr(v,'narrow',v(338,620)),c,3,lead=1.14)
    a,b=v((20,588),(64,434)); v.say('state',STATE[j['st']],25,a,b,220,'#ffd98a'); v.say('days',says(j),18,a,b+23,250,'#fff6e0',weight=700)
def hush(s,v,c='#143a70'):
    x,y=v((110,592),(170,440)); s.area(curve([(x-190,y+10),(x-120,y-46),(x+60,y-44),(x+130,y+2),(x+60,y+44),(x-120,y+44),(x-190,y+10)],6),c,soft=v(17,19),strength=.74)
def rod(s,x,y,K,H,wide_,lean_,seed,broken):
    """on dry ground no mooring pile: a tall peg of hers, square, planed, its head and one band painted red and white, driven into the ground"""
    w=.125*K; h=H*K; t=y-h; P=[(x-w/2,y+2),(x-w/2,t+(6 if broken else 0)),(x-w*.12,t-w*.3),(x+w/2,t+(14 if broken else 0)),(x+w/2,y+2)]; s.area(P,'#e2b077',along=88,edge=.8); s.area([(x+w*.16,y+2),(x+w*.16,t+(7 if broken else -w*.1)),(x+w/2,t+(14 if broken else 0)),(x+w/2,y+2)],'#a8683c',along=88)
    if not broken:
        for i,c in enumerate(('#d23c2c','#fdf6e8','#d23c2c')): a=t+i*w*1.05; s.area([(x-w/2,a),(x+w/2,a),(x+w/2,a+w*1.05),(x-w/2,a+w*1.05)],c,edge=.4)
        s.area([(x-w/2,t),(x-w*.12,t-w*.3),(x+w/2,t)],'#f0e6d6',edge=.5)
    s.line([(x-w*.34,t+w*3.6),(x-w*.34,y-6)],1.2,'#ffe0b0'); [s.area(curve([(x+a*w-5,y+4),(x+a*w,y-3-b),(x+a*w+6,y+4)],4),'#8a6a4a',rough=.4) for a,b in((-.7,2),(.1,0),(.8,3))]
def stake_piece(s,v,st):
    import scene; x,y,K=v((338,612,92),(330,470,92)); w0,r0=scene.back,scene.ripple
    if v.dry: scene.back=scene.ripple=lambda *a,**k:None
    s.area([(x-6,y+1),(x+8,y+2),(x-v.sun*92,y+20),(x-v.sun*102,y+15)],SH,strength=.5,over=True,soft=1.5)
    H=dict(worth=1.3,perhaps=1.15,no=.95,sent=1.2,talking=1.25,over=.5)[st]; (rod if v.dry else stake)(s,x,y,K,H,.19,0,5,st=='over'); t=y-H*K; w=.19*K
    if st=='worth': (s.area(oval(x,t-20,70),'#ffb13f',soft=26,strength=.45,over=True,glow=True) if s.night else None); lantern(s,x,t-2,40)
    if st=='talking': gull(s,x,t-2,38)
    if st=='sent':
        for i in range(4): s.line([(x-w*.6,t+16+i*4.4),(x,t+18.4+i*4.4),(x+w*.6,t+16+i*4.4)],3.4,('#f3dcae','#fff3d6','#d9b57c','#f3dcae')[i])
        s.line(curve([(x+w*.5,t+24),(x+w*1.2,t+38),(x+w*.9,t+66),(x+w*1.3,t+84)],6),3,'#f3dcae')
    scene.back,scene.ripple=w0,r0

def lean(v,k):
    """on the wide picture the sheets draw in with the distance: their words go with them"""
    if not v.desk: return
    m=M(v)
    for thing,names in dict(next=() if k=='laptop' else ('do','step'),pay=('pay','unit'),advert=('ad.office','ad.role')).items():
        x,y,w,h=m[thing][:4]
        for n in names:
            q=v.W[n]; f=1-max(0,q['y']-q['size']-y)/h; g=lambda a:(v.w/2-a)*h/3200*f; a,b=g(x),g(x+w)
            q['x']+=a+(4 if a>0 else 0); q['w']+=b-a-(4 if a>0 else 0)
            if n.startswith('ad.'): q['size']=round(max(11.5,min(q['size'],q['size']*q['w']/max(1,wide(q['text'],(q['font'],q['weight']),q['size'])))),1)
    for n in('why','why.head'): v.W[n]['x']+=7; v.W[n]['w']-=7
