from things import *; import time
t=time.time(); c=Cloth(1500,1500,2,ground='#a9bcc0')
oak(c,170,330,300,3); birch(c,400,330,290,4); conifer(c,540,330,300,5,['#12282a','#1f3f38','#3c6048','#7c8e58'],wide=.42); conifer(c,690,330,310,6,['#7a4c1c','#b5792a','#e0ab42','#f8d880'],wide=.42,droop=.12,open_=.2); pine(c,850,330,300,7); boathouse(c,1040,330,190)
print('trees',time.time()-t)
swan(c,250,650,.75,True); print('swan',time.time()-t); person(c,720,850,450); print('person',time.time()-t)
reeds(c,1150,1480,lambda x:1000,600,14,3); print('reeds',time.time()-t)
Q=[(-1,.05),(-.72,-.5),(-.1,-.66),(.55,-.55),(.98,-.1),(.8,.42),(.15,.62),(-.6,.5)]
throwing_stone(c,200,1050,165,'slate',1,Q); throwing_stone(c,560,1080,150,'quartz',2,[(-.95,-.1),(-.5,-.62),(.2,-.6),(.86,-.38),(.95,.15),(.45,.6),(-.35,.62),(-.88,.3)],.1); throwing_stone(c,900,1070,145,'granite',3,[(-.95,.1),(-.8,-.45),(-.1,-.74),(.7,-.55),(.96,.05),(.62,.55),(-.1,.7),(-.7,.55)],-.1)
print('stones',time.time()-t)
shingle(c,0,1500,1260,1500,lambda y:16+(y-1260)*.12,4); farwood(c,0,900,lambda x:480,lambda x:70,5)
sk=lambda x,y:np.broadcast_to(rgb('#a9bcc0'),(len(x),3)); cloud(c,930,430,420,150,3,sk)
cv2.imwrite('../t2.png',c.finish()); print(c.count,time.time()-t)
