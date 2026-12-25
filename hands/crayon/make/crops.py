import cv2,sys,numpy as np
a=cv2.imread(sys.argv[1]);t=[]
for c in sys.argv[2:]:
    x,y,w,h=map(int,c.split(','));t.append(cv2.resize(a[y:y+h,x:x+w],(900,int(900*h/w)),interpolation=cv2.INTER_CUBIC))
m=max(q.shape[0] for q in t);t=[cv2.copyMakeBorder(q,0,m-q.shape[0],0,10,0) for q in t]
r=[np.hstack(t[i:i+2]) for i in range(0,len(t),2)];w=max(q.shape[1] for q in r);r=[cv2.copyMakeBorder(q,0,8,0,w-q.shape[1],0) for q in r];cv2.imwrite('/tmp/crayon_crops.png',np.vstack(r))
