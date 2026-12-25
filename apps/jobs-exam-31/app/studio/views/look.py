"""look.py: lays the parts together as a page would, to be looked at"""
import cv2,numpy as np
V='/tmp/nora/views/tries/'; g=lambda p:cv2.imread(V+p,-1)
def over(b,a,y): a=a[:max(0,b.shape[0]-y)]; al=a[...,3:]/255.; b[y:y+a.shape[0]]=(b[y:y+a.shape[0]]*(1-al)+a[...,:3]*al).astype(np.uint8)
c=g('worth/creek-desk.png')[...,:3]; b=np.vstack([g('worth/desk.png')[...,:3]]+[c]*5)[:1240].copy()
for i in range(6): over(b,g(f'worth/strip-{i+1}-desk.png'),290+i*158)
w=g('weeks/creek-desk.png')[...,:3]; d=np.vstack([g('weeks/desk.png')[...,:3],w,w])[:1240]
ph=np.vstack([g('weeks/phone.png')[...,:3]]+[g('weeks/creek-phone.png')[...,:3]]*2)[:1240]
cc=np.vstack([g('worth/creek.png')[...,:3]]*3)[:1240].copy(); over(cc,g('worth/strip-1.png'),0); over(cc,g('worth/strip-5.png'),370); 
cv2.imwrite(V+'g2.jpg',np.vstack([np.hstack([b,d]),np.hstack([ph,cc,g('../tries/p1.png')[:1,:1].repeat(1240,0).repeat(1320,1)])]),[1,90])
