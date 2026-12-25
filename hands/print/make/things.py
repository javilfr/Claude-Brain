"""How each thing is cut: reference colours -> inks and tones.  thing(name, S, ...) gives blocks, edge."""
from engine import *
K=dict(
 woman=dict(kinds=[((170,20,45),[('gold',0),('red',9),('night',.30)]),((85,105,135),[('pale',9),('blue',.62),('night',.30)]),((35,30,32),[('blue',9),('night',.74)],1),((225,185,165),[('gold',.62),('red',.28),('night',.12)],1)],amp=.10,gap=1.5,length=9,least=1.0,facet=.2,calm=.8),
 goos=dict(kinds=[((130,62,40),[('gold',.95),('red',.80),('night',.22)]),((210,60,60),[('red',9)]),((225,215,225),[('pale',.55),('stone',.42)]),((140,138,155),[('pale',.9),('stone',.66),('blue',.42),('night',.27)]),((60,50,55),[('stone',9),('night',.5)])],amp=.13,gap=1.3,length=8,least=.7,facet=.18,calm=.8),
 hut=dict(kinds=[((45,45,48),[('stone',9),('blue',.86),('night',.40)],1),((150,130,110),[('gold',.98),('red',.52),('night',.26)])],amp=.12,gap=1.2,length=9,least=.6,facet=.15,calm=.5,smooth=.25),
 st_red=dict(kinds=[((95,55,50),[('gold',.86),('red',.74),('night',.26)]),((215,200,195),[])],amp=.22,gap=1.9,length=18,least=1.2,facet=.25,calm=.7,form=9,shade=.2),
 st_slate=dict(kinds=[(None,[('pale',.93),('blue',.63),('night',.2)])],amp=.2,gap=1.9,length=20,least=1.2,facet=.25,calm=.7,form=9,shade=.2),
 st_granite=dict(kinds=[((215,175,140),[('gold',.75),('red',.2)]),((200,200,200),[('pale',.80),('stone',.56),('night',.10)]),((50,50,50),[('stone',9),('night',.5)])],amp=.16,gap=1.8,length=10,least=1.3,facet=.3,calm=1.1,form=9,shade=.6),
 st_serp=dict(kinds=[(None,[('pale',.90),('green',.64),('night',.20)])],amp=.18,gap=1.9,length=18,least=1.2,facet=.25,calm=.7,form=9,shade=.35),
 st_quartz=dict(kinds=[(None,[('gold',.5),('red',.22),('night',.08)])],amp=.2,gap=1.9,length=18,least=1.2,facet=.25,calm=1),
 larch=dict(kinds=[((215,160,60),[('gold',9),('red',.36),('night',.12)]),((60,48,35),[('red',9),('night',.55)])],amp=.12,gap=1.3,length=6,least=.8,facet=.2,calm=.5,smooth=.28),
 dark=dict(kinds=[(None,[('green',9),('night',.50)])],amp=.16,gap=1.3,length=7,least=.8,facet=.2,calm=.6,smooth=.28),
 birch=dict(kinds=[((225,170,60),[('gold',9),('red',.25)]),((60,50,45),[('night',9)])],amp=.14,gap=1.2,length=5,least=.7,facet=.2,calm=.5,smooth=.28),
 twig=dict(kinds=[((235,180,60),[('gold',9),('red',.42),('night',.10)]),((190,100,60),[('gold',9),('red',.75),('night',.2)]),((60,40,25),[('red',9),('night',.8)])],amp=.1,gap=1.2,length=9,least=.35,facet=.1,calm=.15,smooth=.12),
 cloud=dict(kinds=[(None,[('pale',.52),('stone',.2)])],amp=.17,gap=2.2,length=22,least=6,facet=.5,calm=1.6,smooth=.9,form=8,along=(1,0),pull=.5),
 margna=dict(kinds=[((60,60,85),[('pale',.95),('stone',.62),('blue',.42),('night',.17)]),((225,235,250),[('pale',.45)]),((205,140,75),[('gold',9),('red',.42),('night',.12)])],amp=.13,gap=1.7,length=12,least=2.2,facet=.3,calm=.9,smooth=.4),
 slope=dict(kinds=[(None,[('gold',9),('red',.66),('night',.13)])],amp=.12,gap=1.5,length=7,least=2.2,facet=.3,calm=1.0,smooth=.45,along=(0,1),pull=.5),
 mt2=dict(kinds=[((175,190,215),[('pale',.62),('stone',.36),('blue',.24)]),((95,90,115),[('pale',9),('stone',.86),('blue',.50),('night',.09)]),((140,95,95),[('pale',9),('stone',9),('red',.40),('night',.10)])],amp=.15,gap=1.7,length=13,least=2.2,facet=.3,calm=1.0,smooth=.42),
 chaste=dict(kinds=[((150,92,45),[('gold',9),('red',.46),('night',.16)],1),((62,56,48),[('red',9),('green',.70),('night',.25)],1),((28,24,38),[('green',9),('night',.27)],1)],amp=.20,gap=1.6,length=9,least=1.0,facet=.2,calm=.6,smooth=.3,along=(0,1),pull=.4,stretch=(1,99)),
 ridge=dict(kinds=[(None,[('pale',9),('stone',.45)])],amp=.2,gap=2,length=14,least=4,facet=.5,calm=1.5,smooth=.7),
)
def thing(name,kind,S,width=None,height=None,**k):
    rgb,m=cut(name,width,height,S,**k); return block_cut(rgb,m,S=S,**K[kind])
if __name__=='__main__':
    import sys,time
    S=float(sys.argv[1]); t0=time.time(); p=Press(780,560,S); p.P['blue'][:]=1
    x=y=5
    for spec in sys.argv[2:]:
        n,k,wd=spec.split(':'); b,e=thing(n,k,S,width=float(wd)); w,h=e.shape[1]/S,e.shape[0]/S
        if x+w>775: x=5; y+=190
        p.lay(b,e,x,y); x+=w+6; print(n,round(time.time()-t0,1),flush=True)
    Image.fromarray(p.pull()).save(f'{R}/sheets/test.png'); print(time.time()-t0)
