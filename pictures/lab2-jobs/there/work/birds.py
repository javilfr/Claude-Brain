# cuts every goose out of its sky: shape and shade are the model for the painted ones
import cv2,numpy as np,os,json
os.makedirs('make/geese',exist_ok=True)
out=[];n=0
for f in('g00','g04','g05','g06'):
    a=cv2.imread(f'work/full/{f}.jpg').astype(np.float32)
    H,W=a.shape[:2]
    lab=cv2.cvtColor(a/255,cv2.COLOR_BGR2Lab)
    bg=cv2.medianBlur((cv2.resize(a,(W//8,H//8),interpolation=cv2.INTER_AREA)).astype(np.uint8),61)
    bl=cv2.cvtColor(cv2.resize(bg,(W,H)).astype(np.float32)/255,cv2.COLOR_BGR2Lab)
    d=np.linalg.norm(lab-bl,axis=-1)
    m=(cv2.GaussianBlur(d,(0,0),1.)>9).astype(np.uint8)
    m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((7,7)))
    k,l,s,c=cv2.connectedComponentsWithStats(m)
    for i in range(1,k):
        x,y,w,h,ar=s[i]
        if ar<W*H*.0006 or x<3 or y<3 or x+w>W-3 or y+h>H-3: continue
        q=(l[y:y+h,x:x+w]==i).astype(np.uint8)
        # fill holes
        inv=cv2.copyMakeBorder(q,1,1,1,1,cv2.BORDER_CONSTANT);ff=inv.copy();cv2.floodFill(ff,None,(0,0),2);q=((ff!=2)[1:-1,1:-1]).astype(np.uint8)
        im=np.dstack([a[y:y+h,x:x+w],q*255]).astype(np.uint8)
        s_=min(1,260/max(w,h));im=cv2.resize(im,None,fx=s_,fy=s_,interpolation=cv2.INTER_AREA)
        cv2.imwrite(f'make/geese/{n:02d}.png',im);out.append((n,f,w,h));n+=1
print(out)
S=np.full((((n+5)//6)*270,6*270,3),(200,170,120),np.uint8)
for i in range(n):
    im=cv2.imread(f'make/geese/{i:02d}.png',-1);y,x=i//6*270,i%6*270;h,w=im.shape[:2];al=im[...,3:]/255.
    S[y:y+h,x:x+w]=im[...,:3]*al+S[y:y+h,x:x+w]*(1-al);cv2.putText(S,str(i),(x+5,y+255),0,1,(0,0,255),2)
cv2.imwrite('work/birds.png',S)
