import sys; sys.path.insert(0,'make'); import hands,numpy as np,cv2
def draw(p,f,a,b,cc,sg,S=2600,box=(1000,620),org=(-.06,.11)):
    n=np.cross(p[f[:,1]]-p[f[:,0]],p[f[:,3]]-p[f[:,0]]); n/=np.linalg.norm(n,axis=1)[:,None]+1e-12; q=p[f].mean(1)
    im=np.zeros((box[1],box[0],3),np.uint8); k=np.argsort(q[:,cc]*sg); k=k[q[k,0]>-.1]; L=np.array([-.4,.3,sg*.8]) if cc==2 else np.array([-.4,sg*.8,-.3])
    for i in k:
        if n[i,cc]*sg<0: continue
        v=int(np.clip(60+190*max(0,n[i]@L),0,255)); cv2.fillConvexPoly(im,np.c_[(p[f[i],a]-org[0])*S,(org[1]-p[f[i],b])*S].astype(np.int32),(v,v,v))
    return im
rows=[]
for s in ('male','female'):
    for k in hands.POSES:
        p,f=hands.hand(s,hands.POSES[k],'R')
        rows.append(np.vstack([draw(p,f,0,1,2,-1),draw(p,f,0,2,1,1)])[::2,::2].copy()); cv2.putText(rows[-1],s+' '+k,(5,20),0,.6,(0,255,255),1)
cv2.imwrite('work/v3.jpg',np.vstack([np.hstack(rows[:3]),np.hstack(rows[3:6])])); cv2.imwrite('work/v3f.jpg',np.vstack([np.hstack(rows[6:9]),np.hstack(rows[9:])]))
