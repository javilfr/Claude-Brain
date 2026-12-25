"""The ground without what lives, and every piece by itself:  /tmp/bv/bin/python pieces.py <phone|desk> <px> [samples] [first pass]
All pieces of one pass are taken in one light; each is what it changes in the ground, solid where the thing itself is."""
import sys,importlib,time,os; sys.path.insert(0,'/tmp/cards/one/make')
import things as t; from things import *; from scipy import ndimage
def outline_of(objs,E,px):
    """where these bodies stand on the picture, as a mask"""
    m=np.zeros((int(E.h*px),int(E.w*px)),np.uint8); dg=bpy.context.evaluated_depsgraph_get()
    for o in objs:
        if o.type!='MESH': continue
        q=o.evaluated_get(dg); me=q.data; M=np.array(q.matrix_world); v=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',v); v=v.reshape(-1,3)@M[:3,:3].T+M[:3,3]; v=v/U-np.array([0,0,E.high]); d=v@E.fw; xy=np.stack([E.cx+E.f*v[:,0]/d,E.cy-E.f*(v@E.up)/d],1)*px
        for p in me.polygons:
            a=np.round(xy[list(p.vertices)]*8).astype(np.int32); cv2.fillPoly(m,[a],255,shift=3)
    return m
def cutout(A,B,own,near,soft):
    """the smallest clear picture that turns A into B; solid where the thing is"""
    d=np.abs(B-A).max(-1); d=cv2.GaussianBlur(d,(0,0),1.2); a=np.where(B>A,(B-A)/np.maximum(1-A,1e-3),(A-B)/np.maximum(A,1e-3)).max(-1); a=np.clip(a,0,1)
    a*=np.clip((d-.010)/.016,0,1)*near
    if own is not None:
        ch=cv2.morphologyEx((d>.012).astype(np.uint8),cv2.MORPH_CLOSE,np.ones((31,31),np.uint8)); s=cv2.erode(own,np.ones((3,3),np.uint8))/255.*ch; s=cv2.GaussianBlur(s.astype(np.float32),(0,0),.8); a=np.maximum(a,np.where(near>0,s,0))
    C=np.where(a[...,None]>1e-3,(B-A*(1-a[...,None]))/np.maximum(a[...,None],1e-3),0); return np.dstack([np.clip(C,0,1),a])
def save(path,q): os.makedirs(os.path.dirname(path),exist_ok=True); a=(q*255+.5).astype(np.uint8); a[a[...,3]==0]=0; cv2.imwrite(path,a[...,[2,1,0,3]],[cv2.IMWRITE_PNG_COMPRESSION,6])
REGION=dict(phone=[(('hit','stand','double','split','surrender','bet'),(0,522,390,714)),(('cuts',),(222,0,390,240)),(("stack",),(262,703,390,814)),(('rack',),(0,0,110,66)),(('chart',),(0,680,222,816))],
 desk=[(('hit','stand','double','split','surrender','bet'),(110,628,1030,806)),(('cuts',),(1090,0,1420,350)),(('stack',),(14,560,186,716)),(('rack',),(380,0,590,180)),(('chart',),(980,560,1330,790))])
BETBOX=dict(phone=(108,570,282,714),desk=(500,650,780,806))
def run(view,px,samples=32,first=0,only=None,names_=None):
    V=importlib.import_module(view); H='/tmp/cards/one'; t.reset(); t.KEEP=True; V.E.put(px); t0=time.time(); V.base(); keep=set(t.sc.objects); V.lights(); lamps=set(t.sc.objects)-keep
    def drop(obs):
        for o in obs: bpy.data.objects.remove(o,do_unlink=True)
        for c in list(bpy.data.collections): bpy.data.collections.remove(c)
    tmp='/tmp/pass_%s_%s.png'; read=lambda p:cv2.imread(p)[...,::-1].astype(np.float32)/255
    g=f'{H}/ground/{view}.png'; os.makedirs(H+'/ground',exist_ok=True)
    if first==0 and not (view=='desk' and os.path.exists(g)): s0=V.shoe_(0); (tiled if view=='desk' else shoot)(g+'.png',samples=int(samples*1.5)); grade(g+'.png'); os.replace(g+'.png',g); drop(s0); print(view,'ground',int(time.time()-t0),flush=True)
    A=read(g); pl=V.things(dict(V.all5('asleep'))); place={n:outline_of(o,V.E,px) for n,o in pl.items()}; [drop(o) for o in pl.values()]
    for i,st in enumerate(V.PASSES):
        if i<int(first) or (only and i not in only): continue
        if view=='desk' and all(os.path.exists(f'{H}/pieces/desk/{n}.{q}.png') for n,q in st.items()): continue
        drop(lamps); th=V.things(st); extra=[] if 'cuts' in st else V.shoe_(0); before=set(t.sc.objects); V.lights(); lamps=set(t.sc.objects)-before
        own={n:outline_of(o,V.E,px) for n,o in th.items() if o}; r=t.sc.render
        for names,(x0,y0,x1,y1) in REGION[view]:
            here=[n for n in names if n in own and (not names_ or n in names_)]
            if not here: continue
            if here==['bet'] and len(names)>1: x0,y0,x1,y1=BETBOX[view]
            X0,Y0,X1,Y1=[int(q*px) for q in (x0,y0,x1,y1)]; Hh,Ww=A.shape[:2]; r.use_border=r.use_crop_to_border=True; r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=X0/Ww,X1/Ww,1-Y1/Hh,1-Y0/Hh
            p=tmp%(view,i); shoot(p,samples=samples); grade(p); B=cv2.resize(read(p),(X1-X0,Y1-Y0)) if read(p).shape[:2]!=(Y1-Y0,X1-X0) else read(p); Ac=A[Y0:Y1,X0:X1]; oc={n:own[n][Y0:Y1,X0:X1] for n in own}
            D={n:ndimage.distance_transform_edt(m==0) if m.any() else np.full(m.shape,9e9) for n,m in oc.items()}
            for n in here:
                m=oc[n]
                others=np.min([D[k] for k in D if k!=n] or [np.full(m.shape,9e9)],0); reach=(58 if st[n]=='right' else 34)*px; near=((D[n]<=others)&(D[n]<reach)).astype(np.float32)*np.clip((reach-D[n])/(8*px),0,1); yy,xx=np.mgrid[0:m.shape[0],0:m.shape[1]]
                if n in place:   # an answer keeps to its own place
                    dp=ndimage.distance_transform_edt(place[n][Y0:Y1,X0:X1]==0); op=np.min([ndimage.distance_transform_edt(place[k][Y0:Y1,X0:X1]==0) for k in place if k!=n],0); near=near*np.clip((op-dp)/(2*px)+.5,0,1)
                for q,inner in ((xx,x0>0),(m.shape[1]-1-xx,x1<Ww/px),(yy,y0>0),(m.shape[0]-1-yy,y1<Hh/px)):   # nothing ends hard at the edge of its region
                    if inner: near=near*np.clip(q/(5*px),0,1)
                f=np.zeros(A.shape[:2]+(4,),np.float32); f[Y0:Y1,X0:X1]=cutout(Ac,B,None if st[n]=='asleep' else m,near,px); save(f'{H}/pieces/{view}/{n}.{st[n]}.png',f)
        r.use_border=False
        for n in st:
            if n not in own and n in ('stack','cuts'): save(f'{H}/pieces/{view}/{n}.{st[n]}.png',np.zeros(A.shape[:2]+(4,),np.float32))
        drop([o for q in th.values() for o in q]+extra); print(view,'pass',i,int(time.time()-t0),flush=True)
    if view=='desk' and not only:   # the whole picture, out of the same room
        drop(lamps); st=dict(V.REST); st['chart']=None; st['owed']='3 to come back'; V.things(st); V.pocket(41,True); V.dealt(); V.live(); V.lights(); tiled(H+'/desk.png.png',int(samples*1.5)); grade(H+'/desk.png.png'); os.replace(H+'/desk.png.png',H+'/desk.png'); print('whole',int(time.time()-t0),flush=True)
if __name__=='__main__': run(sys.argv[1],float(sys.argv[2]),int(sys.argv[3]) if len(sys.argv)>3 else 32,float(sys.argv[4]) if len(sys.argv)>4 else 0,[int(q) for q in sys.argv[5].split(',')] if len(sys.argv)>5 else None,sys.argv[6].split(',') if len(sys.argv)>6 else None)
