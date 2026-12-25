import sys; sys.argv=['x']
from cuts import *
import traceback
def go(f,*a,**k):
    try: f(*a,**k)
    except Exception as e: traceback.print_exc()
a=photo('bike'); f=a.astype(np.float32); print(a.shape)
# bicycle on white: what differs from the smooth ground
bg=cv2.GaussianBlur(cv2.morphologyEx(a,cv2.MORPH_CLOSE,np.ones((61,61),np.uint8)),(0,0),20).astype(np.float32)
d=np.abs(f-bg).max(2); m=(d>16).astype(np.uint8); m[640:]=0
n,l,st,_=cv2.connectedComponentsWithStats(m); k=st[:,4]>60; k[0]=False; save('bike',a,cv2.GaussianBlur(k[l].astype(np.float32),(0,0),.6))
go(by_points,'leica','leica',(20,60,1010,683),[(200,350),(520,380),(850,350),(520,190),(760,200)],up=1)
for n in('bike','leica'):
    im=Image.open(f'{R}/cut/{n}.png'); b=Image.new('RGB',im.size,(120,160,60)); b.paste(im,(0,0),im); b.save(f'{R}/sheets/c_{n}.png')
