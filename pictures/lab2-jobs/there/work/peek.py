import sys,OpenEXR,numpy as np,cv2
f=OpenEXR.File(sys.argv[1]);ch={}
for p in f.parts:
    for k,c in p.channels.items(): ch[k]=c.pixels
print({k:v.shape for k,v in ch.items()})
c=[v for k,v in ch.items() if 'Combined' in k or k in('RGBA','RGB')][0]
a=c[...,3:];s=np.array([.55,.72,.9]);r=c[...,:3]+(1-a)*s
r=np.clip(r,0,None);r=r/(1+r*.25);r=np.clip(r,0,1)**(1/2.2)
cv2.imwrite(sys.argv[2],(r[...,::-1]*255).astype(np.uint8))
