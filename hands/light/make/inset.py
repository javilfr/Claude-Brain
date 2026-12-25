"""inset.py base.hdr sharp.hdr x0 x1 y0 y1 width height out.hdr: enlarges a picture rendered smaller and lays a part rendered at full size into it, with a soft edge"""
import sys,cv2,numpy as np
b=cv2.imread(sys.argv[1],-1);s=cv2.imread(sys.argv[2],-1);x0,x1,y0,y1=map(float,sys.argv[3:7]);w,h=int(sys.argv[7]),int(sys.argv[8])
big=b.shape[:2]!=(h,w)
if big:b=np.maximum(cv2.resize(b,(w,h),interpolation=cv2.INTER_LANCZOS4),0);b=np.maximum(b+.55*(b-cv2.GaussianBlur(b,(0,0),1.5)),0)
X,Y=int(round(x0*w)),int(round(y0*h));sh,sw=s.shape[:2];sh=min(sh,h-Y);sw=min(sw,w-X);s=s[:sh,:sw]
yy,xx=np.mgrid[0:sh,0:sw];d=np.minimum(np.minimum(xx,sw-1-xx),np.minimum(yy,(sh-1-yy) if Y+sh<h-2 else 9999));m=np.clip(d/40,0,1)[...,None]
b[Y:Y+sh,X:X+sw]=b[Y:Y+sh,X:X+sw]*(1-m)+s*m;cv2.imwrite(sys.argv[9],b.astype(np.float32));print(b.shape)
