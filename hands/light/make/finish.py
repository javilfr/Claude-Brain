"""finish.py in.hdr out.png [grain]: develops the light like a film: exposure, soft shoulder, a little colour in shadow and light, halation, falling-off corners, grain."""

import numpy as np,cv2,sys
import setting
def develop(x,exposure=1.,grain=.012,seed=1,contrast=1.24,grad=(1.08,1.04,.96,.92)):
    """grad: exposure from top to bottom, like a graduated glass. x linear RGB (h,w,3) -> uint8 RGB"""
    h,w=x.shape[:2];g=np.interp(np.arange(h)/h,[0,.38,.62,1],grad)[:,None,None] if grad is not None else 1.;x=np.maximum(x,0)*exposure*g
    k=max(h,w)/2532;glow=cv2.GaussianBlur(np.maximum(x-.75,0),(0,0),14*k);x=x+glow*np.array([.24,.17,.11])
    yy,xx=np.mgrid[0:h,0:w];d=((xx/w-.5)**2*.7+(yy/h-.5)**2*1.1);x=x*(1-.34*d)[...,None]
    # curve per channel: linear to .45, shoulder above
    a=.42;y=np.where(x<a,x,a+(1-a)*(1-np.exp(-(x-a)/(1-a)*1.05)))
    y=np.clip(y,0,1)**(1/2.2);y=np.clip(y,0,1);y=y+(contrast-1)*np.sin(2*np.pi*(y-.0))*-.16
    l=y.mean(2,keepdims=True);y=l+(y-l)*1.07;y=y+(1-l)**2*np.array([-.006,.002,.010])+l**2*np.array([.007,.003,-.007])
    r=np.random.default_rng(seed);g=cv2.GaussianBlur(r.normal(size=(h,w)).astype(np.float32),(0,0),.75);g/=g.std();c=r.normal(size=(h,w,3))*.25
    y=y+(g[...,None]+c)*grain*(.35+1.3*np.clip(l*(1-l)*4,0,1)*.7);return (np.clip(y,0,1)*255+.5).astype(np.uint8)
if __name__=='__main__':
    x=cv2.imread(sys.argv[1],cv2.IMREAD_UNCHANGED)[...,:3][...,::-1].astype(np.float32);o=develop(x,setting.DEVELOP,float(sys.argv[3]) if len(sys.argv)>3 else .012);cv2.imwrite(sys.argv[2],o[...,::-1]);print(o.shape,x.mean((0,1)))
