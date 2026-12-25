import sys,cv2
f,x,y,w,h,k,o=sys.argv[1:8];s=float(sys.argv[8]) if len(sys.argv)>8 else 3
a=cv2.imread(f);x,y,w,h=[int(float(v)*s) for v in(x,y,w,h)]
a=a[max(0,y):y+h,max(0,x):x+w];cv2.imwrite(o,cv2.resize(a,None,fx=float(k),fy=float(k),interpolation=cv2.INTER_CUBIC if float(k)>1 else cv2.INTER_AREA))
