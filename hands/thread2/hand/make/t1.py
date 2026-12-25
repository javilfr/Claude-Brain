from thread import *
s=Sheet(390,560,px=3); F=font('Young Serif'); G=font('Alegreya',600)
s.words('Stones & Reeks',F,56,195,60,'#1f4a63','middle'); s.words('Qfgktxy MWA',F,56,195,120,['#c5472f','#8e2a2a'],'middle')
s.words('Low and flat, with a flick of the thumb.',G,17,195,150,None,'middle'); s.words('Best throw 14 skips · 38 m · Sound off',G,12.5,195,172,None,'middle')
s.after('../cut/tit.png',10,190,170,fine=[(.81,.17,.05)]); s.after('../cut/cat.png',200,190,170,fine=[(.93,.2,.05)])
s.area(ellipse(60,480,40,34),'#c65b3a',form=1,pad=1.5); s.area(box(120,445,70,70,8),['#23404c','#4d7f86','#a8cfc0'],along='rim'); s.area(ellipse(240,480,34),'#e2b04a','rim',stitch='seed',form=.6); s.area(box(290,445,30,70),'#6a8f5a',0,'satin',edge='#2f4a35'); s.area(box(330,445,50,70),'#b0506a',stitch='knots',form=.5)
for i,k in enumerate(('split','stem','cord','run','satin')): s.line(curve([(20+i*72,530),(45+i*72,545),(80+i*72,528)]),[1.4,2.2] if k!='satin' else [2,7,1],'#7a4a3a',k)
s.save('../t1.png')
