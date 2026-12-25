"""The print in the cloth, drawn as a plan of the table: x to the right, y away from you, in metres. print_(view) writes tex/cloth_<view>.png and returns its box."""
import skia, math, numpy as np
from art import *
def on_arc(c,t,fn,size,E,paint,track=0,x0=0,widthk=1,stroke=None,tall=1):
    """words along the ellipse E=(cx,cy,a,b), its lower half, read from your seat; letters stand upright on it"""
    f,g,w=glyphs(t,fn); w=[k*size*widthk+track for k in w]; tot=sum(w)-track
    cx,cy,a,b=E; N=4000; th=np.linspace(math.pi,0,N); X=cx+a*np.cos(th); Y=cy+b*np.sin(th); S=np.r_[0,np.cumsum(np.hypot(np.diff(X),np.diff(Y)))]
    s=np.interp(cx+x0,X,S)-tot/2
    for q,k in zip(g,w):
        m=s+(k-track)/2; i=min(N-2,int(np.searchsorted(S,m))); ang=math.degrees(math.atan2(Y[i+1]-Y[i],X[i+1]-X[i])); p=f.getPath(q)
        if p is not None:
            c.save(); c.translate(float(X[i]),float(Y[i])); c.rotate(ang); c.translate(-(k-track)/2,0); c.scale(widthk*size/1000,tall*size/1000); 
            for pp in ([stroke] if stroke else [])+[paint]: c.drawPath(p,pp)
            c.restore()
        s+=k
    return tot
def print_(L,name):
    """L: box (x0,y0,x1,y1), k px per metre, sizes and places in metres"""
    x0,y0,x1,y1=L['box']; k=L['k']; s=surf((x1-x0)*k,(y1-y0)*k,L['ground']); c=s.getCanvas(); c.scale(k,k); c.translate(-x0,y1); c.scale(1,-1)
    def T(fn): # letters need y downwards
        c.save(); c.scale(1,-1); fn(); c.restore()
    gold,cream,dark=L['gold'],L['cream'],L['dark']
    cx,cy=L['centre']; rx,ry,ra,rb=L['rail']
    def ell(a,b): 
        r=skia.Path(); r.addOval(skia.Rect(cx-a,-cy-b,cx+a,-cy+b)); return r
    def E(d): return (cx,-cy,L['a']-d,L['b']-d)
    def draw():
        # border lines beside the rail
        for d,w in L['border']: 
            r_=skia.Path(); r_.addOval(skia.Rect(rx-ra+d,-ry-rb+d,rx+ra-d,-ry+rb-d)); c.drawPath(r_,P(gold,w))
        # the insurance band
        d0,d1=L['band']; e0,e1=E(d0),E(d1); p=ell(e0[2],e0[3]); q=ell(e1[2],e1[3]); p=skia.Op(p,q,skia.PathOp.kDifference_PathOp); c.drawPath(p,P(L['bandcol']))
        for d,w in ((d0,.0022),(d1,.0022),(d0+.0035,.0008),(d1-.0035,.0008)): e=E(d); c.drawPath(ell(e[2],e[3]),P(gold,w))
        for t,fn,size,d,col,tr,wk,out in L['arcs']:
            st=None
            if out: st=P(out,170)
            tot=on_arc(c,t,fn,size,E(d),P(col),track=tr,widthk=wk,stroke=st,tall=L.get('tall',1))
            for sg in L.get('suits',{}).get(t,()):
                pass
        for t,d,xs,r in L.get('marks',()):
            e=E(d)
            for x in xs:
                y=e[1]+e[3]*math.sqrt(1-((x-cx)/e[2])**2); c.save(); c.translate(x,y); c.rotate(-math.degrees(math.atan((e[3]*(x-cx)/e[2]**2)/math.sqrt(1-((x-cx)/e[2])**2)))); c.scale(r,r); c.drawPath(SUIT[t][0](),P(gold)); c.restore()
        # the name of the house
        n=L['name']; words(c,'By the Book','Elsie-Black',n['size'],n['x']+n['size']*.045,-n['y']+n['size']*.05,P(dark),tall=L.get('tall',1)); words(c,'By the Book','Elsie-Black',n['size'],n['x'],-n['y'],P(n.get('col',gold)),tall=L.get('tall',1))
        for sg in (-1,1):
            for i in range(2): pass
        ln=L['line']
        for i,t in enumerate(ln['text']):
            fn=ln.get('font','Elsie-Black'); yy=-ln['y']+i*ln['lead']; sz=ln['size']*(ln.get('k2',1) if i else 1)
            words(c,t,fn,sz,ln['x'],yy,P(cream),track=ln.get('track',0),tall=L.get('tall',1))
        # betting places
        for (x,y,ang,w,h,mine) in L['boxes']:
            c.save(); c.translate(x,-y); c.rotate(-ang); r=skia.Rect(-w/2,-h/2,w/2,h/2)
            c.drawRoundRect(r,.007,.007,P(gold,.0026 if mine else .002)); 
            if mine:
                c.drawRoundRect(r.makeInset(.0042,.0042),.004,.004,P(gold,.0008))
                for u in (-1,1):
                    for v in (-1,1): c.save(); c.translate(u*(w/2-.0098),v*(h/2-.0098)); c.scale(.0032,.0036); c.drawPath(SUIT[{(-1,-1):'s',(1,-1):'h',(-1,1):'d',(1,1):'c'}[(u,v)]][0](),P(gold)); c.restore()
            c.restore()
    T(draw); save(s,'cloth_'+name)
