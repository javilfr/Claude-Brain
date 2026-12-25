import sys; sys.path.insert(0,'/tmp/nora/above/make')
from marsh import *
im=np.full((560,1300),255,np.uint8)
for o in nora_shadow(76,285-230,208,112): cv2.fillPoly(im,[np.round(o*4*16).astype(np.int32)],0,cv2.LINE_AA,4)
cv2.imwrite('/tmp/nora/above/tries/sil.png',im)
