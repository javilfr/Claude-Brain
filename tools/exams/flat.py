"""flat.py <picture> ...: the largest still rectangle of a phone screen (share of the screen without any edge, and without words), to see if a machine can name the empty halves strangers named"""
import sys
import numpy as np
from PIL import Image
def largest(ok):
    H,W=ok.shape; h=[0]*W; best=(0,0,0,0,0)
    for y in range(H):
        for x in range(W): h[x]=h[x]+1 if ok[y,x] else 0
        st=[]
        for x in range(W+1):
            c=h[x] if x<W else 0
            while st and h[st[-1]]>=c:
                t=st.pop(); w=x-(st[-1]+1 if st else 0); a=w*h[t]
                if a>best[0]: best=(a,(st[-1]+1 if st else 0),y-h[t]+1,w,h[t])
            st.append(x)
    return best
for f in sys.argv[1:]:
    im=Image.open(f).convert('L'); w=195; im=im.resize((w,round(im.height*w/im.width)),Image.BILINEAR); a=np.asarray(im,float)
    n=8; H,W=a.shape[0]//n,a.shape[1]//n; b=a[:H*n,:W*n].reshape(H,n,W,n).transpose(0,2,1,3).reshape(H,W,-1); r=b.max(2)-b.min(2)
    ok=r<9; A,x,y,ww,hh=largest(ok); print('%-46s still %2d%% | largest still piece %2d%% of the screen, at %d%% from the top, %d%% x %d%%'%('/'.join(f.split('/')[-2:]),100*ok.mean(),100*A/(H*W),100*y/H,100*ww/W,100*hh/H))
