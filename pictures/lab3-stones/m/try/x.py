import sys; sys.path.insert(0,'make')
from things import *
from PIL import Image, ImageDraw
s=Sheet(500,260,2,3,inks=INK); s.area(box(0,0,500,260),'#8cc8e0')
P=dict(clothes={'jacket':'#c8432f','jeans':'#2b4b70','beanie':'#eeb63d','boots':'#38604c'},hair='braid',hair_colour='#4a2c2a',build='woman')
s.person(figure('throw',120,240,190,**P)); s.person(figure('thrown',360,240,190,**P)); s.save('try/x.png')
d=Image.open('ref/duck_in.jpg').crop((50,30,1080,440)); g=ImageDraw.Draw(d)
for x in range(0,1030,100): g.line([(x,0),(x,410)],fill='#f55'); g.text((x+2,2),str(x+50),fill='yellow')
for y in range(0,410,50): g.line([(0,y),(1030,y)],fill='#f55'); g.text((2,y),str(y+30),fill='yellow')
o=Image.new('RGB',(1030,930)); o.paste(d,(0,0)); o.paste(Image.open('try/x.png').convert('RGB'),(0,410)); o.save('try/x.jpg')
