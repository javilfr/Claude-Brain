import cv2,numpy as np,sys
# crop.py <picture> <k> <span> <columns> x,y ...
m=cv2.imread(sys.argv[1]); k=float(sys.argv[2]); s=int(sys.argv[3]); n=int(sys.argv[4]); o=[]
for q in sys.argv[5:]:
    x,y=map(int,q.split(',')); c=m[int(y*k):int((y+s)*k),int(x*k):int((x+s)*k)]; z=np.zeros((int(s*k),int(s*k),3),np.uint8); z[:c.shape[0],:c.shape[1]]=c; o.append(z)
while len(o)%n: o.append(o[-1]*0)
cv2.imwrite('/tmp/cards/two/try/crop.png',np.vstack([np.hstack(o[i:i+n]) for i in range(0,len(o),n)]))
