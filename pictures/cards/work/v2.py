import numpy as np, cv2, sys
def arm(sex,lev=3):
    d=np.load(f'work/body_{sex}.npz'); c=d[f'c{lev}'];f=d[f'f{lev}']
    k=(c[:,0]>0.25)&(c[:,2]>0.55); f=f[k[f].all(1)]; u,inv=np.unique(f,return_inverse=True)
    return c[u],inv.reshape(-1,4)
# frame: forearm->finger direction from the elbow mid to hand
def frame(c):
    # hand part = lowest z 0.2m
    h=c[c[:,2]<c[:,2].min()+.10]; w=c[(c[:,2]>c[:,2].min()+.17)&(c[:,2]<c[:,2].min()+.21)]
    x=h.mean(0)-w.mean(0); x/=np.linalg.norm(x)
    q=c[(c[:,2]<c[:,2].min()+.14)]; q=q-q.mean(0); q=q-np.outer(q@x,x)
    _,_,vt=np.linalg.svd(q[::7],full_matrices=False); y=vt[0]; y-=x*(y@x); y/=np.linalg.norm(y); z=np.cross(x,y)
    return np.array([x,y,z]),w.mean(0)
if __name__=='__main__':
    ims=[]
    for s in ('male','female'):
        c,f=arm(s); R,o=frame(c); print(s,R,o); p=(c-o)@R.T
        n=np.cross(p[f[:,1]]-p[f[:,0]],p[f[:,3]]-p[f[:,0]]); n/=np.linalg.norm(n,axis=1)[:,None]+1e-12
        q=p[f].mean(1)
        for (a,b,cc,sg) in ((0,1,2,1),(0,1,2,-1),(0,2,1,1)):
            S=5000; im=np.zeros((900,1400,3),np.uint8); k=np.argsort(q[:,cc]*sg)
            k=k[(q[k,0]>-.06)]
            L=np.array([-.4,.3,sg*.8]) if cc==2 else np.array([-.4,.8,.3])
            for i in k:
                if n[i,cc]*sg<0: continue
                v=int(np.clip(60+190*max(0,n[i]@L),0,255))
                pts=np.c_[(p[f[i],a]+.06)*S,450-p[f[i],b]*S].astype(np.int32); cv2.fillConvexPoly(im,pts,(v,v,v))
            for g in range(-5,25):
                X=int((g*.01+.06)*S); cv2.line(im,(X,0),(X,899),(0,120,0) if g%5 else (0,255,0),1); cv2.putText(im,str(g),(X,12),0,.4,(0,255,255),1)
            for g in range(-9,10):
                Y=int(450-g*.01*S); cv2.line(im,(0,Y),(1399,Y),(120,0,0) if g%5 else (255,80,80),1); cv2.putText(im,str(g),(0,Y),0,.4,(0,255,255),1)
            ims.append(im)
    cv2.imwrite('work/v2.jpg',np.vstack([np.hstack(ims[:3]),np.hstack(ims[3:])])[::2,::2])
    cv2.imwrite('work/v2m.jpg',np.vstack([ims[0],ims[2][250:700]]))
