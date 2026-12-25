import sys;sys.path[:0]=['.','../make']
import people as pp, stitch as st, things as th, numpy as np, cv2, time
rng=np.random.default_rng(2);S=2;H,W=int(400*S),int(1240*S)
C=st.linen(H,W,np.full((H,W,3),(.80,.83,.80),np.float32),rng)
def person(C,parts,w=4.2):
    for t in parts:
        o=t['outline']*S; c=np.array(t['colour']); size=np.sqrt(cv2.contourArea(o.astype(np.float32)))
        ww=min(w,max(2.,size/4)); sh=t['shade']; g=None if sh is None else (sh*S).astype(np.float32).reshape(-1,1,2)
        f=lambda x,y:c*(np.array([.74,.74,.82]) if g is not None and cv2.pointPolygonTest(g,(float(x),float(y)),False)>0 else 1.08)
        small=size<16; ang=np.radians(t['along']) if not small else .2
        m=t['name']
        E=c*.5 if size>22 and m not in('water','spoke','tyre') else None
        st.lay(C,th.shape(o,ang,ww,f,rng,.35,None if size<20 else 22 if g is not None else 40,0,edge=E,edgew=1.9),.38)
        if size>14:
            for l in t['lines']: st.lay(C,st.split_line(l*S,1.9,c*.5,9,.2,rng),.25)
F=['throw','thrown','sit_look','lean_table'];t0=time.time()
for i,n in enumerate(F): person(C,pp.figure(n,(100,390,680,900)[i],372,330,**pp.DRESSED[n]))
person(C,pp.hand('phone',1160,400,330,clothes={'jumper':'#4f7a74'}))
cv2.imwrite('emb2.png',(np.clip(C,0,1)[...,::-1]*255).astype(np.uint8));print(time.time()-t0)
