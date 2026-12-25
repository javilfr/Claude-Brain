import sys;sys.path.insert(0,'make')
import numpy as np,cv2,time,scipy
import hand,sky,scene_view as V
k=float(sys.argv[1]) if len(sys.argv)>1 else 3
v=V.VIEW['phone'];T=sky.sky(v,k)
S=hand.Sheet(T.shape[0],T.shape[1],k)
m=np.zeros(T.shape[:2],bool);m[:int(v['hy']*k)]=True
t=time.time()
hand.paint(S,T,m,sizes=((26,6),(13,5),(6,4.5),(3.,5)),ang=0.,angmix=.75,n=22,jit=1.2,thr=(0,.03,.035,.05),dry=.22,wild=.10,streak=.06,flowsig=9)
print(time.time()-t)
o=np.concatenate([T,S.can],1)[:int(v['hy']*k)]
cv2.imwrite('work/sky.png',(np.clip(o,0,1)[...,::-1]*255).astype(np.uint8))
