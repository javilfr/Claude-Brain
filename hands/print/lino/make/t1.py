import sys; sys.path.insert(0,'WORK/wt-studio/kits/look/hands')
from lino import *
C='WORK/spike/print/'
s=Sheet(620,480,px=2,inks=STREET)
s.area([(0,0),(620,0),(620,480),(0,480)],'steel')
for i,k in enumerate([dict(detail=.7,cuts=.3,size=.5,facet=.7),dict(detail=.8,cuts=.6,size=.9,facet=.4)]): s.after(C+'lino/art/rollei.png',15+i*305,20,285,kinds=1,**k)
s.save(C+'lino/art/t1.png')
s=Sheet(560,420,px=2,inks=LAKE)
s.area([(0,0),(560,0),(560,420),(0,420)],'blue',light=lambda x,y:y/300-.2)
s.after(C+'cut/goos.png',10,10,170); s.after(C+'cut/mt2.png',10,140,380); s.after(C+'cut/t_spruceA.png',350,5,70); s.after(C+'cut/t_larchA.png',420,20,130)
s.words('Stones 12',('Bitter',700),60,20,390); s.words('a small line of words',('Bitter',500),16,300,390)
s.save(C+'lino/art/t2.png')
