"""key.py: a tree against the sky -> RGBA.  key(path,out,box,mode): box in parts of the picture;
mode 'blue' (blue sky), 'grey' (tree warmer than a cool grey sky), 'white' (tree darker than a white sky).  Sky colour is modelled as a smooth surface and unmixed from the edge."""
import numpy as np,cv2
from PIL import Image
def key(path,out,box,mode,lo,hi,flip=False):
    I=np.asarray(Image.open(path).convert('RGB')).astype(np.float32)/255;h,w=I.shape[:2]
    I=I[int(box[1]*h):int(box[3]*h),int(box[0]*w):int(box[2]*w)];h,w=I.shape[:2]
    r,g,b=I[...,0],I[...,1],I[...,2]
    m={'blue':b-np.maximum(r,g*.9),'grey':b-r,'white':np.minimum(b,g)}[mode]   # large = sky
    sure=(m>np.quantile(m,.0)+0)&(m>hi)
    yy,xx=np.mgrid[0:h,0:w]/max(h,w);A=np.stack([np.ones_like(xx),xx,yy,xx*xx,yy*yy,xx*yy],-1)
    S=np.stack([A@np.linalg.lstsq(A[sure][::7],I[...,c][sure][::7],rcond=None)[0] for c in range(3)],-1)
    a=np.clip((hi-m)/(hi-lo),0,1).astype(np.float32)
    a=np.clip(a*1.15-.05,0,1)
    F=(I-(1-a[...,None])*S)/np.maximum(a[...,None],.25)
    F=np.where(a[...,None]>.95,I,np.clip(F,0,1))
    if mode!='white':F[...,2]=np.minimum(F[...,2],np.maximum(F[...,0],F[...,1])*.95)
    o=(np.dstack([np.clip(F,0,1),a])*255).astype(np.uint8)
    if flip:o=o[:,::-1]
    ys,xs=np.where(a>.4);Image.fromarray(o[ys.min():ys.max()+1]).save(out);print(out,o.shape,a.mean())
if __name__=='__main__':
    import json;[key(*j) for j in json.load(open('../make/keys.json'))]
