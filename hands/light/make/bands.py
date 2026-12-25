"""bands.py phone|desk scale samples name [bands]   builds the scene once and renders it in overlapping bands (each is saved, so a stop loses one band only), then joins them -> work/<name>.hdr
Bands already in work/ are not rendered again."""
import sys,os,time,numpy as np,cv2
name,sc,spp,out=sys.argv[1],float(sys.argv[2]),int(sys.argv[3]),sys.argv[4];n=int(sys.argv[5]) if len(sys.argv)>5 else 6
import setting,scene,bpy
cfg=setting.CFG[name];W=scene.W;w,h=[int(round(v*sc)) for v in cfg['size']];o=20;t=time.time();scene.build(cfg);first=True
e=[int(round(h*k/n)) for k in range(n+1)];order=list(range(n))
for k in order:
    f=f'{W}{out}_{k}.hdr'
    if os.path.exists(f):continue
    y0,y1=max(0,e[k]-o),min(h,e[k+1]+o)
    if not first:
        c=bpy.context.scene.camera;bpy.data.objects.remove(c)
    scene.render(cfg,sc,spp,f[:-4]+'_part.hdr',(0,1,y0/h,y1/h));os.replace(f[:-4]+'_part.hdr',f);first=False;print('band',k,round(time.time()-t),flush=True)
A=np.zeros((h,w,3),np.float32);B=np.zeros((h,1,1),np.float32)
for k in range(n):
    x=cv2.imread(f'{W}{out}_{k}.hdr',-1);y0=max(0,e[k]-o);m=len(x);y=np.arange(m);q=np.ones(m,np.float32)
    if k>0:q=np.minimum(q,(y+1)/(2*o))
    if k<n-1:q=np.minimum(q,(m-y)/(2*o))
    m=min(m,h-y0);A[y0:y0+m]+=x[:m,:w]*q[:m,None,None];B[y0:y0+m]+=q[:m,None,None]
cv2.imwrite(f'{W}{out}.hdr',A/np.maximum(B,1e-3));print('joined',A.shape,'seconds',round(time.time()-t),flush=True)
