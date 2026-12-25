import cv2,sys
i=cv2.imread(sys.argv[1]);cv2.imwrite('tmp/p1s.png',cv2.resize(i,None,fx=.6,fy=.6,interpolation=cv2.INTER_AREA))
for k,b in enumerate(sys.argv[2:]):
    x0,y0,x1,y1=map(int,b.split(','));cv2.imwrite(f'tmp/k{k}.png',i[y0:y1,x0:x1])
