import cv2,sys
a=cv2.imread('../'+sys.argv[1]+'.png')
if len(sys.argv)>2: x,y,w,h,f=[float(v) for v in sys.argv[2:7]]; a=a[int(y):int(y+h),int(x):int(x+w)]
else: f=.6 if a.shape[0]>a.shape[1] else .55
cv2.imwrite('../v.png',cv2.resize(a,None,fx=f,fy=f,interpolation=3 if f<1 else 2))
