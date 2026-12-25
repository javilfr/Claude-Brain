from thread import *
import sys
s=Sheet(500,760,px=2,seed=2)
for i,k in enumerate(('oak','summer','birch','spruce','larch','pine','poplar','blossom')): s.tree(k,34+i*62,112,95,seed=i+1)
s.house(20,200,60,'stone',arch=True); s.house(170,200,52,'board','#a8402f',floors=1,roof='#4a4a50',seed=3); s.house(310,205,50,'plaster',floors=2,roof='#a8573f',seed=4); s.woods(420,500,200,28)
s.cloud(10,275,200,62,seed=3); s.cloud(230,275,170,52,seed=5); s.cloud(410,275,85,30,seed=9); s.cloud(10,330,220,50,'veil',seed=2); s.cloud(250,320,120,6,'bank')
for i,k in enumerate(('basil','rosemary','chives','thyme','mint','fern','geranium','lavender')): s.vessel(32+i*62,440,[(12,0),(17,26),(18,30)],['#c0683f','#e8dcc4','#4f7d86','#8a9a6a'][i%4]); s.plant(k,32+i*62,411,48,seed=i)
s.vessel(40,510,[(11,0),(19,10),(21,34)],'#e9e2d2',handle=(.3,.85),band_=[(.6,.72,'#3a6a8a')]); s.vessel(110,512,[(12,0),(24,18),(20,40),(10,54),(13,62)],'#3f6f86',handle=(.4,.9)); s.bird(190,510,80); s.bird(280,480,80,{'breast':'#e8c13c','cap':'#33557a','back':'#6a7a4a','wing':'#3f5a78'},'fly')
P=s.branch([(330,515),(380,490),(440,480),(495,450)],6,2,twigs=4,size=10)
for i,(x,y,a) in enumerate(P): s.flower(x,y,8,5,seed=i,side=.2)
for i,k in enumerate(('slate','quartz','granite','plain')): s.stone(k,70+i*120,570,50,seed=i+1)
s.hills(700,70); s.stones(700,760,(3,9)); s.reeds(440,495,740,110,9); s.grass(200,300,752,14)
s.save('../t2.png')
