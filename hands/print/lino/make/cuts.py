"""Cutting things out of photographs.  Every cut is saved as cut/<name>.png (RGBA, trimmed)."""
import sys, os
import numpy as np, cv2
from PIL import Image
sys.path.insert(0,'BRAIN/kits/look')
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def photo(n): return cv2.cvtColor(cv2.imread(f'{R}/ph/{n}.jpg'),cv2.COLOR_BGR2RGB)
def save(name,rgb,m,pad=6):
    """rgb + soft mask 0..1 -> trimmed RGBA file"""
    ys,xs=np.where(m>.4); y0,y1,x0,x1=max(0,ys.min()-pad),ys.max()+pad,max(0,xs.min()-pad),xs.max()+pad
    os.makedirs(f'{R}/cut',exist_ok=True)
    Image.fromarray(np.dstack([rgb,(m*255).astype(np.uint8)])[y0:y1,x0:x1]).save(f'{R}/cut/{name}.png'); print(name,x1-x0,y1-y0)
def by_points(name,ph,box,at,no=(),up=2):
    """what lies under the points (pixels of the photograph), found by SlimSAM; box = x0,y0,x1,y1"""
    import cut
    a=photo(ph); x0,y0,x1,y1=box; c=a[y0:y1,x0:x1]; w,h=x1-x0,y1-y0
    c=cv2.resize(c,None,fx=up,fy=up,interpolation=cv2.INTER_CUBIC) if up!=1 else c
    q=lambda P:[((x-x0)/w,(y-y0)/h) for x,y in P]
    m=cut.find(Image.fromarray(c),q(at),q(no)); save(name,c,m)
def by_colour(name,ph,box,test,close=0,least=400,poly=None):
    """what test(r,g,b,h,s,v) says is the thing, inside the box and the polygon; crumbs below `least` pixels go"""
    a=photo(ph); x0,y0,x1,y1=box; c=a[y0:y1,x0:x1]; f=c.astype(np.float32); hsv=cv2.cvtColor(c,cv2.COLOR_RGB2HSV).astype(np.float32)
    m=test(f[...,0],f[...,1],f[...,2],hsv[...,0]*2,hsv[...,1]/255,hsv[...,2]/255).astype(np.uint8)
    if poly is not None:
        p=np.zeros_like(m); cv2.fillPoly(p,[np.array(poly)-[x0,y0]],1); m&=p
    if close: m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((close,close),np.uint8))
    n,l,st,_=cv2.connectedComponentsWithStats(m); k=np.zeros(n,bool); k[1:]=st[1:,4]>=least; save(name,c,k[l].astype(np.float32))
