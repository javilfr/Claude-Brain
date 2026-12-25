"""red.png, red-desk.png and light-card.png: single flat things, straight from above, in the lamp of the table"""
import sys; sys.path.insert(0,'/tmp/cards/one/make')
import phone as V, things as t
from things import *
def above(x,v,w,W,H):
    c=bpy.data.cameras.new('top'); c.type='ORTHO'; c.ortho_scale=w*U*max(1,H/W); o=bpy.data.objects.new('top',c); t.sc.collection.objects.link(o); o.location=(x*U,v*U,60); t.sc.camera=o; t.sc.render.resolution_x,t.sc.render.resolution_y=W,H; t.sc.render.resolution_percentage=100
def corners(path,r):
    a=cv2.imread(path); h,w=a.shape[:2]; m=np.zeros((h*4,w*4),np.uint8); R=int(r*4); cv2.rectangle(m,(R,0),(w*4-R-1,h*4),255,-1); cv2.rectangle(m,(0,R),(w*4,h*4-R-1),255,-1)
    for p in ((R,R),(w*4-R-1,R),(R,h*4-R-1),(w*4-R-1,h*4-R-1)): cv2.circle(m,p,R,255,-1)
    cv2.imwrite(path,np.dstack([a,cv2.resize(m,(w,h),interpolation=cv2.INTER_AREA)]))
for name,W,H,x,y in (('red',1056,708,195,610),('red-desk',840,520,195,610)):
    t.reset(); w=88.9; h=w*H/W; X,Y=V.E.at(x,y); V.lights(); paper('cut'+name,flat.cutcard(w,h),w,h,X,Y,0,r=3.4,bend=.25,rough=.42); above(X,Y,w,W,H); shoot(f'/tmp/cards/one/{name}.png',samples=64); grade(f'/tmp/cards/one/{name}.png'); corners(f'/tmp/cards/one/{name}.png',3.4*W/w)
t.reset(); X,Y=V.E.at(188,374); V.lights(); paper('blank',np.full((20,14,3),(252,249,241),np.uint8),63.5,88.9,X,Y,0,r=.1,bend=.35,rough=.6); above(X,Y,63.5,420,588); shoot('/tmp/cards/one/light-card.png',samples=64); grade('/tmp/cards/one/light-card.png')
print('extras')
