"""Where each raised card of the shoe stands on the picture, and the pieces cuts.N with these cards blank: /tmp/bv/bin/python waiting.py
The app writes on them which hand is waiting. writes waiting.json {form: {n: [{m: 3x3 from card (0..1, 0..1, y down) to points, to: how far down it is seen}]}}"""
import sys,json,os; sys.path.insert(0,'/tmp/cards/one/make')
import importlib, things as t; from things import *
H='/tmp/cards/one'; out={}
for form,px in (('phone',3),('desk',2)):
    V=importlib.import_module(form); out[form]={}
    for n in range(1,9):
        t.reset(); V.E.put(1); before=set(t.sc.objects); V.shoe_(n); bpy.context.view_layer.update(); got=[]
        for o in set(t.sc.objects)-before:
            if o.type!='MESH' or not o.data.name.startswith('leaf'): continue
            nm=o.data.materials[0].name; M=np.array(o.matrix_world); v=np.array([q.co[:] for q in o.data.vertices])@M[:3,:3].T+M[:3,3]; v/=U
            pts=np.array([V.E.see(*p) for p in v]); depth=float(np.linalg.norm(v.mean(0)-np.array([0,0,V.E.high]))); got.append((nm,o,pts,v))
        cardsL=[g for g in got if g[0].startswith('card') and g[0]!='cardback']; L=[]
        for nm,o,pts,v in cardsL:
            f=o.data.polygons[0]; uv=np.array([o.data.uv_layers[0].data[i].uv[:] for i in f.loop_indices]); sc=np.array([pts[i] for i in f.vertices]); uv[:,1]=1-uv[:,1]
            m,_=cv2.findHomography(uv.astype(np.float64),sc.astype(np.float64)); p3=np.array([v[i] for i in f.vertices]); no=np.cross(p3[len(p3)//3]-p3[0],p3[2*len(p3)//3]-p3[0]); no/=np.linalg.norm(no); no=no if no@(np.array([0,0,V.E.high])-p3.mean(0))>0 else -no; L.append([float(sc[:,1].min()),m,o,(p3.mean(0),no)])
        L.sort(key=lambda q:-q[0])   # the front one stands lowest on the picture
        im=cv2.imread(f'{H}/faces/{form}/cuts.{n}.png',-1); res=[]
        for i,(top,m,o,sc) in enumerate(L):
            inv=np.linalg.inv(m); lim=1.; front=np.zeros(im.shape[:2],np.uint8)
            for nm,q,pts,v in got:
                if q is o or (v.mean(0)-sc[0])@sc[1]<.02: continue   # only what stands before it
                cv2.fillConvexPoly(front,cv2.convexHull(np.round(pts*px).astype(np.int32)),255)
                a=np.array([pts[k] for k in range(len(pts))]); j=a[np.argsort(a[:,1])[:6]].mean(0); w=inv@np.array([j[0],j[1],1]); y=w[1]/w[2]
                if y>.005: lim=min(lim,y)
            res.append(dict(m=[[round(float(c),6) for c in r] for r in (m/m[2,2])],to=round(lim,4)))
            # its ink goes, its light stays: a plane of colour through the bare paper that is seen
            poly=cv2.perspectiveTransform(np.array([[[.03,.012],[.97,.012],[.97,.9],[.03,.9]]],np.float64),m)[0]; mk=np.zeros(im.shape[:2],np.uint8); cv2.fillPoly(mk,[np.round(poly*px).astype(np.int32)],255)
            seen=(mk>0)&(front==0); near=(mk>0)&(cv2.morphologyEx(front,cv2.MORPH_GRADIENT,np.ones((9,9),np.uint8))>0); B_,G_,R_=[im[...,q].astype(int) for q in range(3)]; inked=near&((np.maximum(np.maximum(R_,G_),B_)<120)|(B_>R_+12)|((G_>105)&(B_<.62*R_))); mk[:]=0; inked=inked|(near&(np.arange(im.shape[1])[None]>0)&(i==0)&(R_-G_>45)&(np.arange(im.shape[0])[:,None]>poly[:,1].min()*px+.6*(lim*(poly[2:,1].mean()-poly[:2,1].mean())*px/.888))); mk[(seen&~near)|inked|(seen&near&(R_-G_<45))]=255; ys,xs=np.nonzero(mk)
            if len(ys)<50: continue
            c=im[ys,xs,:3].astype(np.float64); lum=c.min(1); paper=lum>np.percentile(lum,70)*.9; A=np.stack([xs,ys,np.ones(len(xs))],1)/1000.; k,*_=np.linalg.lstsq(A[paper],c[paper],rcond=None); fit=A@k; ink=~(np.abs(c-fit).max(1)<9); g=np.random.default_rng(i).normal(0,.8,len(xs))[:,None]
            spread=cv2.dilate((lambda z:(z.__setitem__((ys[ink],xs[ink]),255),z)[1])(np.zeros(im.shape[:2],np.uint8)),np.ones((5,5),np.uint8))[ys,xs]>0
            im[ys[spread],xs[spread],:3]=np.clip(fit+g,0,255)[spread]; im[ys[spread],xs[spread],3]=255
        os.makedirs(f'{H}/blank/{form}',exist_ok=True); cv2.imwrite(f'{H}/blank/{form}/cuts.{n}.png',im); out[form][n]=res; n%4==0 and print(form,n,[float(r['to']) for r in res],flush=True)
json.dump(out,open(H+'/waiting.json','w'))
