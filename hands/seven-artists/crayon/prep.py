import cv2,numpy as np
a=cv2.imread('ref/take/tram.jpg');k=2000/1300
def fill(poly,c,shade=.0):
    p=np.int32(np.float32(poly)*k);m=np.zeros(a.shape[:2],np.uint8);cv2.fillPoly(m,[p],255);m=cv2.GaussianBlur(m,(0,0),2)/255.
    a[:]=a*(1-m[...,None])+np.float32(c)[None,None]*m[...,None]
Y=(30,205,240)
fill([(664,546),(1074,541),(1074,622),(664,652)],Y)
fill([(384,526),(526,526),(530,626),(400,622),(386,590)],Y)
fill([(700,642),(930,632),(930,636),(700,650)],(20,160,200))
m=np.zeros(a.shape[:2],np.uint8);cv2.fillPoly(m,[np.int32(np.float32([(694,440),(1062,455),(1062,528),(694,528)])*k)],255);m=cv2.GaussianBlur(m,(0,0),3)[...,None]/255.
w=((a.max(-1,keepdims=True)<200)|(np.abs(a.astype(int)-a.mean(-1,keepdims=True)).max(-1,keepdims=True)>18));a[:]=a*(1-m*.45*w)
cv2.ellipse(a,tuple(int(v*k) for v in(391,603)),(17,24),0,0,360,(60,60,70),-1);cv2.ellipse(a,tuple(int(v*k) for v in(390,603)),(12,18),0,0,360,(200,225,235),-1)
cv2.imwrite('ref/tram_clean.png',a)
