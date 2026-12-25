"""one sheet: the ground, and the ground with pieces laid on it:  python3 joined.py <view> <out> name.state,name.state ..."""
import sys,cv2,numpy as np
H='/tmp/cards/one/'; v=sys.argv[1]; g=cv2.imread(H+f'ground/{v}.png').astype(np.float32); out=[g]
for l in sys.argv[3:]:
    a=g.copy()
    for n in l.split(','): p=cv2.imread(H+f'pieces/{v}/{n}.png',-1).astype(np.float32); al=p[...,3:]/255; a=a*(1-al)+p[...,:3]*al
    out.append(a)
if v=='phone': o=np.concatenate(out,1)
else: o=np.concatenate(out,0)
cv2.imwrite(sys.argv[2],o)
