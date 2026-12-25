import sys; sys.path.insert(0,'make')
from things import *
F=['Rammetto One','Caprasimo','Sansita Swashed','Berkshire Swash','Londrina Solid','Lemon','Galindo','Gorditas','Chicle','Oregano','Original Surfer','Ranchers','Bellota','Risque','Margarine','Kavoon','Rowdies','Grenze Gotisch']
s=Sheet(780,840,1,3,inks=INK); s.area(box(0,0,780,840),'#8cc8e0')
for i,f in enumerate(F):
    x,y=195+390*(i%2),75+90*(i//2)
    try: s.words('Stones',f,78,x,y,'#1b2c49','middle')
    except Exception as e: print(f,e)
s.save('try/f.png')
