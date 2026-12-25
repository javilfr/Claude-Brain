"""the small square for the home screen: the lantern on the post, dawn behind it"""
import sys; sys.path.insert(0,'/tmp/nora/first/make')
from scene import *
V.w=V.h=256; V.hz=170; V.gx=70; s=Sheet(256,256,px=4,seed=3,inks=INKS,light=(-1,-.35))
s.area(box(0,0,256,180),lambda x,y:mix(mix('#1d4b8c','#3f7fb8',np.clip(y/110,0,1)),mix('#f58a4f','#e5532f',np.clip((y-90)/80,0,1)),np.clip((y-72)/34+.16*np.sin(x/38+y/9),0,1)),along=-9,mark=1.5,length=34,rough=.05)
s.area(box(0,172,256,5),'#6a4636',rough=.2); s.mirror(176,256,tint='#5f9fc6',still=.7,depth=.3)
s.area(box(90,222,76,40),WOOD,along=88,edge=1); s.area(box(90,222,24,40),'#f59a55',along=88); s.area(box(142,222,24,40),'#46324a',along=88); s.area([(86,227),(92,215),(164,215),(170,227),(156,223),(102,223)],FROST)
s.area(oval(128,140,110),'#ffb13f',soft=26,strength=.5,over=True); lantern(s,128,221,184); s.save(OUT+'icon.png')
