import sys; sys.path.insert(0,'make')
from things import *
s=Sheet(1170,360,1,3,inks=INK); s.sky(0,520,'#5fb0d6','#c3e2e6',along=-14)
for i,(f,z) in enumerate((('Kavoon',78),('Original Surfer',84),('Berkshire Swash',88),('Risque',84),('Federo',92),('Sansita Swashed',88))):
    x,y=195+390*(i%3),110+170*(i//3); s.words('Stones',f,z,x,y,'#1b2c49','middle'); s.words('Flick it low and flat.',('Josefin Sans',600),19,x,y+31,'#1b2c49','middle')
s.save('try/t.png')
