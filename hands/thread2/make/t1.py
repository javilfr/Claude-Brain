from sew import *; import time
t=time.time(); c=Cloth(1170,700,2,ground='#9cbac6')
A=Area(np.array([[0,0],[1170,0],[1170,700],[0,700]]))
c.rows(A,0,90,4.2,lambda x,y: ramp([(0,'#8fb0c0'),(1,'#f0dcb8')],y/700+(noise(x/60,y/14)-.5)*.12),warp=lambda u,v:noise(u/260,v/200)*26,sheen=.25,arch=.2,shadow=.35)
f='TRIALS/looks/exam-19-stones-maker-1-1798030009/main/font/brygada1918.woff2'
c.word('Stones',f,300,585,330,4.2,'#1f3b50','#2b4d60',middle=True,var=[700],shadow=5)
c.word('Low and flat, with a flick of the thumb.',f,54,585,420,2.3,'#1f3b50',middle=True,var=[600],sheen=.4)
E=curve([(700,500),(800,480),(860,560),(780,640),(690,600)],True); B=Area(E); c.shade(B); c.fur(B,lambda x,y:B.away(x,y)+1.57,34,4,lambda x,y:mix('#a8643c','#e0a860',noise(x/20,y/20)),order=lambda x,y:-B.edge(x,y))
c.leaf(200,560,-.6,150,46,4,'#b5762e','#d9a24a'); c.stem(curve([(60,650),(200,560),(300,600),(420,520)]),6,'#5a4030'); c.couch(curve([(420,650),(520,600),(620,640),(680,650)]),7,'#e8c469','#8a5a20')
c.knots(np.arange(10)*24+900,np.full(10,520),9,'#c0392b'); c.satin(*ribbon(curve([(900,640),(980,570),(1100,620)]),[10,50,20]),4,'#5f7b8a')
cv2.imwrite('../t1.png',c.finish()); print(c.count,time.time()-t)
