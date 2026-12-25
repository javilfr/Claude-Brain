import sys,exr,cv2,numpy as np
a=exr.read(sys.argv[1]);print(sorted(a)) if len(sys.argv)>3 else 0
k=[c for c in a if 'Combined' in c]; g=lambda n:np.stack([a[next(c for c in a if c.endswith(n+'.'+q))] for q in 'BGR'],-1)
c=g('Combined');c=np.clip(c*.55,0,1);c=np.where(c<.0031,c*12.92,1.055*c**(1/2.4)-.055);cv2.imwrite(sys.argv[2],(c*255).astype('u1'))
