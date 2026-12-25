import sys, cv2, numpy as np
V='/tmp/nora/views/'; T=sys.argv[1]; n=sys.argv[2]; out=sys.argv[3]
g=lambda p:cv2.imread(f'{V}{T}{p}{n}.png',-1)
def over(b,a,y):
    al=a[...,3:]/255.; b[y:y+a.shape[0]]=(b[y:y+a.shape[0]]*(1-al)+a[...,:3]*al).astype(np.uint8)
c=g('worth/creek'); h=g('worth/phone'); q=c.shape[1]/390; H=int((300+6*178+30)*q); b=np.vstack([c[...,:3]]*8)[:H].copy(); b=np.vstack([h[...,:3],b])[:H]
for i in range(6): over(b,g(f'worth/strip-{i+1}'),int((292+i*178)*q))
w=g('weeks/creek-phone')[...,:3]; b2=np.vstack([g('weeks/phone')[...,:3],w,w,w])[:H]
cv2.imwrite(out,np.hstack([b,b2]))
