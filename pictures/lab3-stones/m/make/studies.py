"""Three small ones of the same request, px=1: there, from above, close by."""
import sys, os
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,'WORK/wt-studio/kits/look/hands')
from crayon import *; from people import figure; from PIL import Image
INK=['#f4bd3f','#c9523b','#8fd3da','#1f5f88','#b9a79f','#1d2239']
RED=('#e3a08a','#b4513f','#5e2833'); GRN=('#b9cfae','#5f9384','#244a4c'); BLU=('#a9c3cc','#5b7f98','#28405c'); TAN=('#efdcae','#cfa66a','#79634c'); WHT=('#f8f0de','#d9d0bd','#9a9a9c')
KIN=[RED,RED,GRN,GRN,BLU,TAN,RED,WHT,BLU]
V=(48.5292,-113.9935,22,60)
def bed(t,shape,size,dens,seed):
    r=np.random.default_rng(seed); p=np.float32(shape); lo,hi=p.min(0),p.max(0); L=[]
    n=int(dens*np.prod(hi-lo)/(np.mean(size)**2*1.6))
    P=np.stack([r.uniform(lo[0],hi[0],n),r.uniform(lo[1],hi[1],n)],1); P=P[inside(P,shape)]; P=P[np.argsort(P[:,1])]
    for x,y in P:
        k=(y-lo[1])/(hi[1]-lo[1]); q=(size[0]+(size[1]-size[0])*k)*min(1.8,max(.4,r.lognormal(-.2,.4)))
        t.stone('slate',x,y,q,q*r.uniform(.5,.75),r.normal(0,14),int(r.integers(1<<30)),r.uniform(2,3),colours=KIN[int(r.integers(len(KIN)))])
def there():
    s=Sheet(390,844,1,3,inks=INK)
    s.sky(0,330,'#5fb2cf','#e6ecdc'); s.cloud([(70,262,9),(100,254,13),(130,262,8)],flat=270); s.cloud([(300,236,9),(330,226,15),(362,236,10)],flat=246)
    s.hills(V,0,390,330,1.75,sun=(238,16),snow=1750,trees=1700,meadow='#8f8a62',share=.3)
    s.mirror(330,700,tint='#4aa3b0')
    edge=lambda x:610+22*math.sin(x/90)+x*.05
    def g(t): t.ground(box(0,430,390,420),'#a98f7c'); bed(t,box(0,470,390,380),(4,12),1.1,4)
    s.shallows(g,440,edge,tint='#5fb5b4')
    s.area([(-5,690),(395,664),(395,748),(-5,770)],'#cfc3b4',along=-4,round=9,edge=1)
    for i,(x,k) in enumerate(((78,RED),(195,GRN),(312,BLU))): s.stone('slate',x,706-i*7,50,25,-3,i+3,2.4,colours=k)
    s.person(figure('throw',118,600,176,clothes={'jacket':'#c9432f','jeans':'#2c4d70','beanie':'#e9b13c','boots':'#3b5a48'}))
    for i,(x,y) in enumerate(((222,470),(284,425),(322,397),(344,380))): s.rings(x,y,26-6*i,3)
    s.words('Stones','Federo',84,195,120,'#1d2e4a','middle'); s.words('Flick it low and flat.',('Josefin Sans',600),18,195,152,'#1d2e4a','middle'); return s
def above():
    s=Sheet(390,844,1,5,inks=INK)
    e=[(-5,560),(70,590),(150,640),(230,655),(310,715),(395,740)]
    s.water(box(0,0,390,844),'#1f7f92',wind=.2)
    def g(t): t.ground(box(0,0,390,844),'#a98f7c'); bed(t,box(0,330,390,514),(4,5),.9,4)
    s.shallows(g,330,lambda x:float(np.interp(x,*np.float32(e).T)),tint='#2f9aa2')
    P=[(150,600),(206,470),(244,372),(270,306),(288,262),(299,234),(306,216)]
    for i,(x,y) in enumerate(P[1:]): s.rings(x,y,30-4.4*i,3,flat=1)
    s.area(ribbon([(140,640),(190,700),(226,752)],9,16),'#2a3350',over=True,strength=.6)
    s.area(oval(132,640,17,12),'#c9432f',edge=.8); s.line([(140,632),(152,612),(172,604)],7,'#c9432f'); s.line([(124,646),(106,662),(92,660)],7,'#c9432f'); s.area(oval(134,636,7.5,8),'#e9b13c',edge=.7)
    s.area(ribbon([(38,300),(66,360),(82,430)],3,3,30),'#b13a30',edge=1); s.area(ribbon([(44,314),(66,360),(78,416)],1,1,21),'#d8a35c')
    for x,y,k in ((250,790,RED),(320,800,GRN),(180,770,BLU)): s.stone('slate',x,y,32,28,20,x,2.4,colours=k)
    s.words('Stones','Federo',84,195,120,'#f8f0de','middle'); s.words('Flick it low and flat.',('Josefin Sans',600),18,195,152,'#f8f0de','middle'); return s
def close():
    s=Sheet(390,844,1,7,inks=INK)
    s.sky(0,400,'#5fb2cf','#f0e6cf'); s.cloud([(300,236,14),(335,222,22),(372,236,14)],flat=252)
    s.hills((48.5292,-113.9935,34,56),0,390,400,1.5,sun=(238,16),snow=1750,trees=1700,meadow='#8f8a62',share=.3)
    s.stone('slate',190,420,150,40,-7,11,2.5,colours=RED,shadow=False)
    s.mirror(470,844,tint='#2f8a9c',still=.7)
    for i in range(3): s.rings(60+i*8,520+i*70,40+i*26,3)
    s.words('Stones','Federo',84,195,120,'#1d2e4a','middle'); s.words('Flick it low and flat.',('Josefin Sans',600),18,195,152,'#1d2e4a','middle'); return s
if __name__=='__main__':
    o=Image.new('RGB',(1210,844),'white')
    for i,f in enumerate((there,above,close)): o.paste(Image.fromarray(np.uint8(np.clip(f().pull(),0,1)*255)),(i*410,0))
    o.save(H+'/../studies.jpg',quality=92)
