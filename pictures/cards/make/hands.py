"""Hands. The bare arm (Blender Studio, CC0) gets a skeleton of its own and is posed by angles.
hand(sex, pose, side) -> verts (metres; x along the forearm to the fingers, y to the thumb side, z = towards the PALM), quads
Angles in degrees: finger = (bend at the knuckle, middle joint, end joint, spread); thumb = (across the palm, towards the palm, knuckle, end joint)."""
import numpy as np, os
import scipy.sparse as sp
from scipy.spatial import cKDTree
HERE=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
J={'male':dict(index=[(11.2,3.0),(15.2,4.0),(17.3,4.3),(19.6,4.5)],middle=[(11.4,1.0),(16.2,1.1),(18.7,1.25),(21.2,1.4)],
     ring=[(11.0,-1.0),(15.6,-1.7),(18.0,-1.7),(20.4,-1.6)],pinky=[(10.3,-2.8),(14.0,-4.4),(15.7,-5.1),(17.8,-5.8)],
     thumb=[(4.6,2.3),(7.0,5.0),(10.2,6.9),(12.7,8.4)],wrist=(3.2,0.0)),
   'female':dict(index=[(12.0,3.1),(16.2,4.2),(18.4,4.6),(20.7,4.9)],middle=[(12.2,1.0),(17.0,1.1),(19.4,1.4),(21.9,1.7)],
     ring=[(11.8,-1.0),(16.2,-1.7),(18.7,-1.7),(21.0,-1.6)],pinky=[(11.0,-2.8),(15.0,-4.3),(16.6,-4.9),(18.2,-5.5)],
     thumb=[(4.6,2.0),(7.4,5.1),(10.6,7.1),(13.0,8.6)],wrist=(3.2,0.0))}
F=('index','middle','ring','pinky')
REST=dict(index=(25,30,15,0),middle=(30,35,18,0),ring=(34,38,20,0),pinky=(36,36,20,-6),thumb=(10,10,10,15),wrist=(0,0,0))
_c={}
def rest(sex):
    if sex in _c: return _c[sex]
    cache=HERE+f'/work/rig_{sex}.npz'
    d=np.load(HERE+f'/work/body_{sex}.npz'); c=d['c3']; f=d['f3']
    k=(c[:,0]>0.25)&(c[:,2]>0.55); f=f[k[f].all(1)]; u,inv=np.unique(f,return_inverse=True); c=c[u].astype(float); f=inv.reshape(-1,4)
    lo=c[:,2].min(); h=c[c[:,2]<lo+.10]; w=c[(c[:,2]>lo+.17)&(c[:,2]<lo+.21)]; o=w.mean(0)
    x=h.mean(0)-o; x/=np.linalg.norm(x); q=c[c[:,2]<lo+.14]; q=q-q.mean(0); q=q-np.outer(q@x,x)
    y=np.linalg.svd(q[::7],full_matrices=False)[2][0]; y-=x*(y@x); y/=np.linalg.norm(y); z=np.cross(x,y)
    p=(c-o)@np.array([x,y,z]).T*100  # centimetres
    # joints: middle of the flesh under the picked points
    jt={}
    for n,js in J[sex].items():
        js=[js] if n=='wrist' else js; out=[]
        for a in js:
            near=p[np.hypot(p[:,0]-a[0],p[:,1]-a[1])<.45]; out.append((*a,(near[:,2].min()+near[:,2].max())/2))
        jt[n]=np.array(out)
    # bones: 0 forearm, 1 palm, then 3 for each finger, then 3 of the thumb
    seg=[(np.array([-20.,0,0]),jt['wrist'][0]),(jt['wrist'][0],jt['middle'][0])]
    for n in F+('thumb',):
        seg+= [(jt[n][i],jt[n][i+1]) for i in range(3)]
    if os.path.exists(cache): W=np.load(cache)['W']
    else:
        D=[]
        palm=[(jt['wrist'][0],jt[n][0]) for n in F]
        def dist(a,b):
            t=np.clip(((p-a)@(b-a))/((b-a)@(b-a)),0,1); return np.linalg.norm(p-a-t[:,None]*(b-a),axis=1)
        for i,(a,b) in enumerate(seg): D.append(dist(a,b) if i!=1 else np.min([dist(*s) for s in palm],0))
        D=np.array(D).T; D[:,0]+= 50*(p[:,0]>3.2+.8); 
        hard=D.argmin(1)
        W=np.zeros((len(p),17)); W[np.arange(len(p)),hard]=1
        e=np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,3]],f[:,[3,0]]]); e=np.concatenate([e,e[:,::-1]])
        A=sp.coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(len(p),)*2).tocsr(); A.data[:]=1
        A=sp.diags(1/np.asarray(A.sum(1)).ravel())@A
        for _ in range(90): W=.5*W+.5*(A@W)
        W/=W.sum(1)[:,None]; np.savez_compressed(cache,W=W.astype('f4'))
    _c[sex]=(p,f,jt,W); return _c[sex]
def rot(ax,deg):
    ax=np.asarray(ax,float); ax=ax/np.linalg.norm(ax); a=np.radians(deg); K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]])
    return np.eye(3)+np.sin(a)*K+(1-np.cos(a))*K@K
def hand(sex='male',pose=None,side='R'):
    p,f,jt,W=rest(sex); P={**REST,**(pose or {})}
    T=[None]*17
    def about(R,c,M): # M: 4x4 before
        t=np.eye(4); t[:3,:3]=R; t[:3,3]=c-R@c; return M@t
    T[1]=np.eye(4); wr=jt['wrist'][0]; a,b,t=P['wrist'] # bend to the palm, to the thumb, turn: the forearm moves, the palm stays
    T[0]=about(rot((0,1,0),a)@rot((0,0,1),b)@rot((1,0,0),t),wr,np.eye(4))
    for i,n in enumerate(F+('thumb',)):
        j=jt[n]; M=np.eye(4)
        if n!='thumb':
            d=j[1]-j[0]; d/=np.linalg.norm(d); ax=np.cross(d,(0,0,1)); up=np.cross(ax,d)
            m,pi,di,s=P[n]
            # rest fingers are already bent a little: angles count from the straight finger
            M=about(rot(up,s)@rot(ax,m),j[0],M); T[2+3*i]=M
            d2=j[2]-j[1]; ax2=np.cross(d2,up); r0=np.degrees(np.arcsin(np.clip((d2/np.linalg.norm(d2))@up,-1,1)))
            M=about(rot(ax2,pi-r0),j[1],M); T[3+3*i]=M
            d3=j[3]-j[2]; r1=np.degrees(np.arcsin(np.clip((d3/np.linalg.norm(d3))@up,-1,1)))-r0
            M=about(rot(ax2,di-r1),j[2],M); T[4+3*i]=M
        else:
            a,b,m,e=P[n]; d=j[1]-j[0]
            M=about(rot((0,1,0),-b*.0)@rot((0,0,1),-a)@rot(np.cross(d,(0,0,1)),b),j[0],M); T[14]=M
            n_=np.array([.35,-.45,.8]); ax=np.cross(j[2]-j[1],n_); ax=np.cross(j[2]-j[1],np.cross((0,0,1),j[2]-j[1])+.0)
            ax=np.array([0,0,-1.]) # end joints fold across the palm, in its plane, a little towards it
            ax=ax+.35*np.cross(d/np.linalg.norm(d),(0,0,1))
            M=about(rot(ax,m),j[1],M); T[15]=M
            M=about(rot(ax,e),j[2],M); T[16]=M
    T=np.array(T); ph=np.c_[p,np.ones(len(p))]
    q=np.einsum('vb,bij,vj->vi',W,T[:,:3,:],ph)
    if side=='R': q=q*[1,-1,1]; f=f[:,::-1]
    return q/100,f
POSES=dict(
  think=dict(index=(8,20,12,6),middle=(24,36,22,-2),ring=(36,46,26,-1),pinky=(44,44,26,6),thumb=(24,16,10,22),wrist=(-14,0,0)),
  rest=dict(index=(12,18,10,-5),middle=(14,20,12,-1),ring=(16,22,12,4),pinky=(18,22,12,13),thumb=(14,8,6,14),wrist=(-6,0,0)),
  fist=dict(index=(62,82,48,0),middle=(66,88,50,0),ring=(68,90,50,1),pinky=(70,86,48,4),thumb=(34,32,24,42),wrist=(-10,0,0)),
  loose=dict(index=(40,60,34,-3),middle=(48,66,36,-1),ring=(54,70,36,0),pinky=(58,70,36,2),thumb=(22,20,12,24),wrist=(-8,0,0)),
  point=dict(index=(8,8,4,0),middle=(72,96,55,0),ring=(76,98,55,1),pinky=(78,94,52,4),thumb=(36,36,22,40),wrist=(0,0,0)),
  two=dict(index=(4,6,4,9),middle=(4,6,4,-9),ring=(78,98,55,1),pinky=(80,94,52,4),thumb=(44,40,26,46),wrist=(0,0,0)),
  flat=dict(index=(0,4,2,-3),middle=(0,4,2,0),ring=(0,4,2,3),pinky=(0,4,2,14),thumb=(24,0,2,4),wrist=(0,0,0)))
