"""where the 34 crowns stand: the true map, let grow gently where towns crowd (a flow, nothing tears, every town stays on its true spot of the grown map).
   grow('phone'|'desk') -> dict(jobs={id:(x,y)}, sd=signed distance to the water in points (>0 sea), river=0..1) at k pixels a point; kept in ~/.cache"""
from geo import *
import cv2, hashlib
from scipy.spatial.distance import cdist
D='TRIALS/looks/exam-34-jobs-studio-1-1798149787/user/jobs/data'
PL=json.load(open(D+'/places.json')); WO=json.load(open(D+'/words.json'))
C0=(56.0,5.5); KM=.6; X0,Y0,SW,SH=-900,-1150,3300,3600      # source raster: km from the centre
def km(lat,lon): x,y=M.forward(np.float64(lat),np.float64(lon),*C0); return x/1000,-y/1000
def source():
    f=os.path.expanduser('~/.cache/nora-sea2.npz')
    if os.path.exists(f): q=np.load(f); return q['w'],q['r'],q['l']
    n,T=tiles(6,*merc(66,-12),*merc(48.5,20),want={b'water',b'waterway'}); W=np.zeros((SH,SW),np.uint8); R_=W.copy(); K=W.copy(); LA=W.copy()
    def P(t,q): lon=(t[0]+q[:,0])/n*360-180; lat=np.degrees(np.arctan(np.sinh(math.pi*(1-2*(t[1]+q[:,1])/n)))); x,y=km(lat,lon); return np.int32(np.c_[(x-X0)/KM,(y-Y0)/KM]*16)
    for t,L in T:
        for g,k,rs in L.get('water',[]):
            c=g.get('class'); rs=[P(t,q) for q in rs]
            if c=='ocean': cv2.fillPoly(W,rs,1,cv2.LINE_8,4)
            elif c=='lake' and sum(abs(cv2.contourArea(q)) for q in rs)/256>420: cv2.fillPoly(LA,rs,1,cv2.LINE_8,4)
            elif c=='river': cv2.fillPoly(W,rs,1,cv2.LINE_8,4)
        for g,k,rs in L.get('waterway',[]): [cv2.polylines(R_,[P(t,q)],False,255,3,cv2.LINE_AA,4) for q in rs]
    W=cv2.morphologyEx(W,cv2.MORPH_CLOSE,np.ones((3,3),np.uint8)); np.savez_compressed(f,w=W,r=R_,l=LA); return W,R_,LA
FORM={'phone':dict(w=390,h=844,s=1.80,at=(176,428),west=(96,.42),north=(262,.42),room=(30,176,360,742),gap=33,sig=70,crown=45.5),
      'desk':dict(w=1440,h=900,s=1.40,at=(470,470),west=(330,.62),north=(190,.45),room=(60,70,905,850),gap=40,sig=95,crown=50)}
def bend(u,c,f): return np.where(u<c,c-(c-u)*f,u)                       # beyond c the empty sea (the far north) is drawn shorter
TOWN={}
for j,v in WO.items(): TOWN.setdefault(v['town'],[]).append(j)
def heights():
    f=os.path.expanduser('~/.cache/nora-high.npy')
    if os.path.exists(f): return np.load(f)
    from PIL import Image; import io
    z=6; n=2**z; a,b=merc(67.5,-14),merc(47.5,24); x0,y0,x1,y1=int(a[0]*n),int(a[1]*n),int(b[0]*n),int(b[1]*n); big=np.zeros(((y1-y0+1)*256,(x1-x0+1)*256),np.float32)
    def one(t): return t,M.get(M.HEIGHTS.format(z=z,x=t[0],y=t[1]),f'h/{z}-{t[0]}-{t[1]}.png')
    with ThreadPoolExecutor(8) as p:
        for (x,y),d in p.map(one,[(x,y) for x in range(x0,x1+1) for y in range(y0,y1+1)]):
            q=np.asarray(Image.open(io.BytesIO(d)).convert('RGB')).astype(np.float32); big[(y-y0)*256:(y-y0+1)*256,(x-x0)*256:(x-x0+1)*256]=q[...,0]*256+q[...,1]+q[...,2]/256-32768
    X,Y=np.meshgrid((np.arange(SW)*KM+X0)*1000,-(np.arange(SH)*KM+Y0)*1000); la,lo=M.inverse(X,Y,*C0); mx=(lo+180)/360*n; my=(.5-np.log(np.tan(np.pi/4+np.radians(la)/2))/(2*np.pi))*n
    h=cv2.remap(big,np.float32((mx-x0)*256),np.float32((my-y0)*256),cv2.INTER_LINEAR); h=np.maximum(h,0); np.save(f,h); return h
def grow(form,k=2,steps=900):
    F=FORM[form]; f=os.path.expanduser(f'~/.cache/nora-grow-{hashlib.md5(repr((form,k,steps,F)).encode()).hexdigest()}.npz')
    if os.path.exists(f): q=np.load(f,allow_pickle=True); return q['p'].item(),q['sd'],q['riv'],q['lake'],q['high']
    names=list(TOWN); p=np.float64([km(PL[t]['lat'],PL[t]['lon']) for t in names])/F['s']+F['at']; p=np.stack([bend(p[:,0],*F['west']),bend(p[:,1],*F['north'])],1); n=np.ones(len(names))
    q=4; gy,gx=np.mgrid[-10:F['h']//q+11,-10:F['w']//q+11].astype(np.float32); U=lambda u,c,f:np.where(u<c,c-(c-u)/f,u); G=np.stack([U(gx*q,*F['west']),U(gy*q,*F['north'])],2).astype(np.float32)          # output spot -> spot before
    gap=F['gap']; hx=(n-1)*gap*.5                                                                    # half the length of a row of crowns that share a town
    x0,y0,x1,y1=F['room']; sig=F['sig']
    for i in range(steps):
        d=p[:,None]-p[None]; ax=np.abs(d[...,0])-(hx[:,None]+hx[None]); ax=np.maximum(ax,0)*np.sign(d[...,0]); r=np.hypot(ax,d[...,1])+1e-6; np.fill_diagonal(r,1e9)
        push=np.maximum(0,gap-r)*.22; u=np.stack([np.where(np.abs(ax)<1,d[...,0]*.05,ax),d[...,1]],2); u/=np.hypot(*u.transpose(2,0,1))[...,None]+1e-6
        F_=(u*push[...,None]).sum(1)
        F_[:,0]+=np.maximum(0,x0-(p[:,0]-hx))*.3-np.maximum(0,p[:,0]+hx-x1)*.3; F_[:,1]+=np.maximum(0,y0-p[:,1])*.3-np.maximum(0,p[:,1]-y1)*.3
        if np.abs(F_).max()<.05: break
        s_=sig*max(.45,1-i/steps*1.0)
        def field(a): w=np.exp(-cdist(a,p)**2/2/s_**2); return (w@F_)/(w.sum(1,keepdims=True)*.35+.65)
        v=field(np.c_[gx.ravel()*q,gy.ravel()*q]).reshape(G.shape).astype(np.float32); lim=min(1,2.0/max(1e-6,np.hypot(*v.transpose(2,0,1)).max()))
        p=p+field(p)*lim; G=cv2.remap(G,(gx-gx.min()-v[...,0]*lim/q),(gy-gy.min()-v[...,1]*lim/q),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    print(form,'steps',i,'left',round(float(np.abs(F_).max()),2))
    big=cv2.resize(G,None,fx=q*k,fy=q*k,interpolation=cv2.INTER_CUBIC); o=int(10*q*k); big=big[o:o+F['h']*k,o:o+F['w']*k]
    S=((big-F['at'])*F['s']-[X0,Y0])/KM; S=S.astype(np.float32); W,R_,LA=source()
    w=cv2.remap(W.astype(np.float32),S[...,0],S[...,1],cv2.INTER_LINEAR); la=cv2.remap(LA.astype(np.float32),S[...,0],S[...,1],cv2.INTER_LINEAR); riv=cv2.remap(R_.astype(np.float32)/255,S[...,0],S[...,1],cv2.INTER_LINEAR)
    m=np.uint8(cv2.GaussianBlur(w,(0,0),.55*k)>.5)
    for v_ in (0,1):                                                         # crumbs away
        c,lab,st,_=cv2.connectedComponentsWithStats(np.uint8(m==v_),connectivity=4)
        for a in range(1,c):
            if st[a,4]<(26 if v_==0 else 30)*k*k: m[lab==a]=1-v_
    def sd(m): return (cv2.distanceTransform(m,cv2.DIST_L2,5)-cv2.distanceTransform(1-m,cv2.DIST_L2,5)).astype(np.float32)/k
    J={}; ids=[(j,i) for i,t in enumerate(names) for j in TOWN[t]]; A=np.float64([p[i] for j,i in ids]); c=A+np.float64([[(TOWN[names[i]].index(j)-(len(TOWN[names[i]])-1)/2)*F['crown'],0] for j,i in ids]); g=F['crown']
    land=cv2.GaussianBlur(sd(m),(0,0),4*k); gy_,gx_=np.gradient(land,1/k)
    for it in range(4000):                                                    # the crowns themselves: near their town, on land where there is land, none over another
        d=c[:,None]-c[None]; r=np.hypot(d[...,0],d[...,1])+1e-6; np.fill_diagonal(r,1e9); f_=(d/r[...,None]*np.maximum(0,g+.3-r)[...,None]).sum(1)*.35
        ix=np.clip((c*k).astype(int),0,[F['w']*k-1,F['h']*k-1]); wet=np.clip((land[ix[:,1],ix[:,0]]+15)/15,0,1.6); f_-=np.stack([gx_[ix[:,1],ix[:,0]],gy_[ix[:,1],ix[:,0]]],1)*wet[:,None]*.45*(it<3400)
        f_+=(A-c)*.02*(1 if it<3000 else .1); c=c+np.clip(f_,-2,2); c[:,0]=np.clip(c[:,0],x0-3,x1+3); c[:,1]=np.clip(c[:,1],y0,y1)
    d=np.hypot(*(c[:,None]-c[None]).transpose(2,0,1)); np.fill_diagonal(d,99); print('nearest two',round(float(d.min()),1),'farthest from its town',round(float(np.hypot(*(c-A).T).max()),1))
    for (j,i),(x,y),(ax,ay) in zip(ids,c,A): J[j]=tuple(round(float(q),1) for q in (x,y,ax,ay))
    hi=cv2.remap(cv2.GaussianBlur(heights(),(0,0),1.6),S[...,0],S[...,1],cv2.INTER_LINEAR); np.savez(f,high=hi,p=J,sd=sd(m),riv=riv,lake=sd(np.uint8(la>.5))); return grow(form,k,steps)
if __name__=='__main__':
    S=[]
    for form in ('phone','desk'):
        J,sd,riv,la,_=grow(form); im=np.where((sd>0)[...,None],[200,140,90],[190,220,240]).astype(np.uint8); im[la>0]=[220,170,120]; im[riv>.3]=[200,120,60]
        for j,(x,y,ax,ay) in J.items(): cv2.line(im,(int(x*2),int(y*2)),(int(ax*2),int(ay*2)),(0,0,0),3); cv2.circle(im,(int(x*2),int(y*2)),42,(40,40,160),2); cv2.putText(im,WO[j]['town'][:7],(int(x*2)-40,int(y*2)+6),0,.55,(0,0,0),1,cv2.LINE_AA)
        S.append(cv2.resize(im,None,fx=844/im.shape[0]*1.3,fy=844/im.shape[0]*1.3,interpolation=cv2.INTER_AREA))
    cv2.imwrite('/tmp/lay.jpg',np.concatenate(S,1))
