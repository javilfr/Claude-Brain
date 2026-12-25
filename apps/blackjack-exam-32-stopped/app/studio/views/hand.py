"""A right hand as a body: the MakeHuman base (CC0) with a man's targets, posed bone by bone, its skin from the same project (CC0).
hand(pose, tip/at, turn, ...) lays it over the table: +v is where the fingers point, z up is the back of the hand. Lengths in mm."""
import json, gzip, math, os, numpy as np, cv2
D='/tmp/cards/two/ref/mh/mpfb2/src/mpfb/data/'; SK='/tmp/cards/two/ref/mh/as/skins/'
_b={}
def base():
    if _b: return _b
    V=[];VT=[];F=[];FT=[];g=None;J={}
    for l in open(D+'3dobjs/base.obj'):
        s=l.split()
        if not s: continue
        if s[0]=='v': V.append([float(q) for q in s[1:4]])
        elif s[0]=='vt': VT.append([float(q) for q in s[1:3]])
        elif s[0]=='g': g=s[1]
        elif s[0]=='f':
            f=[q.split('/') for q in s[1:]]; a=[int(q[0])-1 for q in f]
            if g=='body': F.append(a); FT.append([int(q[1])-1 for q in f])
            elif g.startswith('joint-r'): J.setdefault(g,set()).update(a)
    V=np.array(V); T=D+'targets/'
    def target(n,k):
        for l in gzip.open(T+n+'.target.gz','rt'):
            s=l.split()
            if len(s)==4 and s[0]!='#': V[int(s[0])]+=k*np.array([float(q) for q in s[1:]])
    target('macrodetails/caucasian-male-young',1); target('macrodetails/universal-male-young-averagemuscle-averageweight',1); target('hands/r-hand-fingers-diameter-incr',.12)
    j={k:V[sorted(v)].mean(0) for k,v in J.items()}
    rig=json.load(open(D+'rigs/standard/rig.default.json')); rig=rig.get('bones',rig); W=json.load(open(D+'rigs/standard/weights.default.json'))['weights']
    bones=['lowerarm01.R','lowerarm02.R','wrist.R']+['metacarpal%d.R'%i for i in (1,2,3,4)]+['finger%d-%d.R'%(i,k) for i in range(1,6) for k in (1,2,3)]
    M=np.zeros((len(V),len(bones)))
    for b,n in enumerate(bones):
        for i,w in W[n]: M[int(i),b]=w
    keep=np.where((M.sum(1)>.5))[0]; ks=set(keep.tolist()); fi=[i for i,f in enumerate(F) if all(q in ks for q in f)]
    at=lambda e:j[e['cube_name']] if e.get('cube_name') in j else V[e['vertex_indices']].mean(0) if e.get('vertex_indices') else V[e['vertex_index']] if 'vertex_index' in e else np.array(e['default_position']); head={n:at(rig[n]['head']) for n in bones}; tail={n:at(rig[n]['tail']) for n in bones}; par={n:rig[n]['parent'] for n in bones}
    o=head['wrist.R']; y=head['finger3-1.R']-o; y/=np.linalg.norm(y); x=head['finger5-1.R']-head['finger2-1.R']; x-=y*(x@y); x/=np.linalg.norm(x); z=np.cross(x,y); R=np.stack([x,y,z])
    L=lambda p:(p-o)@R.T
    s=108/np.linalg.norm(head['finger3-1.R']-o)*.86  # a man's hand is about 190 mm from the wrist to the tip
    idx=-np.ones(len(V),int); idx[keep]=np.arange(len(keep)); used=[F[i] for i in fi]
    _b.update(V=L(V[keep])*s,F=[[int(idx[q]) for q in f] for f in used],UV=[[VT[q] for q in FT[i]] for i in fi],W=M[keep]/M[keep].sum(1,keepdims=True),bones=bones,head={k:L(v)*s for k,v in head.items()},tail={k:L(v)*s for k,v in tail.items()},par=par)
    return _b
def rot(ax,d):
    ax=np.asarray(ax,float); ax=ax/np.linalg.norm(ax); a=math.radians(d); K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]); return np.eye(3)+math.sin(a)*K+(1-math.cos(a))*K@K
def quat(R):
    q=np.array([1+R[0,0]+R[1,1]+R[2,2],R[2,1]-R[1,2],R[0,2]-R[2,0],R[1,0]-R[0,1]]) 
    if q[0]<1e-6: w,v=np.linalg.eigh((R+R.T)/2); q=np.r_[0,v[:,-1]]
    return q/np.linalg.norm(q)
def qm(a,b): w,x,y,z=[a[...,i] for i in range(4)]; W,X,Y,Z=[b[...,i] for i in range(4)]; return np.stack([w*W-x*X-y*Y-z*Z,w*X+x*W+y*Z-z*Y,w*Y-x*Z+y*W+z*X,w*Z+x*Y-y*X+z*W],-1)
# degrees for each finger: bend at the knuckle, the middle and the end joint, and how far it leans away (+ towards the little finger). wrist: up, sideways, roll
POSE={
 'hit':  dict(f1=(6,10,14,0),f2=(8,14,10,-3),f3=(30,52,28,0),f4=(42,64,34,0),f5=(46,64,34,-5),wrist=(14,0,0)),
 'flat': dict(f1=(-6,2,2,0),f2=(-2,-2,0,2),f3=(-1,0,0,0),f4=(-1,1,0,-2),f5=(0,2,0,-7),wrist=(4,0,0)),
 'one':  dict(f1=(30,36,38,0),f2=(2,3,2,0),f3=(74,92,46,0),f4=(78,94,48,-2),f5=(80,90,46,-6),wrist=(10,0,0)),
 'two':  dict(f1=(34,40,42,0),f2=(3,2,2,-8),f3=(3,3,2,8),f4=(76,92,46,-2),f5=(80,90,46,-6),wrist=(10,0,0)),
 'draw': dict(f1=(18,24,26,0),f2=(4,10,6,0),f3=(58,78,40,0),f4=(66,84,44,-2),f5=(68,82,44,-6),wrist=(12,0,0)),
}
def posed(p):
    """vertices in hand millimetres and the tips"""
    b=base(); G={}; n_up=np.array([0,0,1.])
    def local(n):
        h=b['head'][n]; d=b['tail'][n]-h; d=d/np.linalg.norm(d)
        if n=='lowerarm02.R': return np.eye(3),h
        if n=='lowerarm01.R': return np.eye(3),h
        if n=='wrist.R': u,s,r=p.get('wrist',(0,0,0)); return rot((1,0,0),-u)@rot((0,0,1),-s),h
        if n.startswith('finger'):
            i,k=int(n[6]),int(n[8]); q=p['f%d'%i]
            if i==1: # the thumb closes across the palm
                ax=np.cross(d,np.array([.62,0,.78])); R=rot(ax,q[k-1]); return (rot((0,1,0),q[3]) if k==1 else np.eye(3))@R,h
            ax=np.cross(d,n_up); R=rot(ax,-q[k-1] if False else q[k-1]); R=R if (R@d)[2]<=d[2]+1e-9 or q[k-1]<0 else rot(ax,-q[k-1])
            return (rot(n_up,-q[3]) if k==1 else np.eye(3))@R,h
        return np.eye(3),h
    for n in b['bones']:
        R,h=local(n); P=G.get(b['par'][n],(np.eye(3),np.zeros(3))); G[n]=(P[0]@R,P[0]@(h-R@h)+P[1])
    Q=np.stack([quat(G[n][0]) for n in b['bones']]); Q[Q[:,0]<0]*=-1; t=np.stack([np.r_[0,G[n][1]] for n in b['bones']]); E=.5*qm(t,Q); W=b['W']
    r=W@Q; e=W@E; m=np.linalg.norm(r,axis=1,keepdims=True); r/=m; e/=m; V=b['V']; v=np.concatenate([np.zeros((len(V),1)),V],1); c=r*np.array([1,-1,-1,-1]); out=qm(qm(r,v),c)[:,1:]+2*qm(e,c)[:,1:]
    tip={i:G['finger%d-3.R'%i][0]@b['tail']['finger%d-3.R'%i]+G['finger%d-3.R'%i][1] for i in range(1,6)}
    return out,tip,G
def bumpmap(skin):
    """what is dark and fine in the skin's picture lies deep: creases, pores"""
    a=cv2.imread(skin).astype(np.float32).mean(2); hi=a-cv2.GaussianBlur(a,(0,0),7); return np.clip(.5+hi/50,0,1).astype(np.float32)
PHOTO='/tmp/cards/two/ref/hands/back.jpg'  # Genusfotografen (Tomas Gunnarsson), Wikimedia Sverige, CC BY-SA 4.0: the creases of a real hand's back
MARK={2:((490,690),(412,478),(362,358),(330,243)),3:((590,690),(498,443),(440,288),(405,156)),4:((690,690),(617,458),(573,305),(530,181)),5:((790,680),(767,502),(755,383),(738,268)),1:((505,985),(385,900),(250,790),(178,690))}
WIDE={2:(None,45,38,34),3:(None,45,38,34),4:(None,46,38,34),5:(None,42,37,30),1:(None,64,47,34)}
_d={}
def creases():
    """(height, shade) from the photograph, and for every point of the hand at rest its place in it"""
    if _d: return _d
    from scipy.interpolate import RBFInterpolator
    b=base(); im=cv2.imread(PHOTO)[:,::-1].astype(np.float32); hgt,wid=im.shape[:2]; k=hgt/1440
    sat=im.max(2)-im.min(2); skin=((sat>26)|(im.mean(2)<120)).astype(np.uint8); skin=cv2.morphologyEx(skin,cv2.MORPH_CLOSE,np.ones((25,25),np.uint8)); skin=cv2.erode(skin,np.ones((9,9),np.uint8)).astype(np.float32)
    cv2.fillPoly(skin,[np.array([(584,545),(598,520),(705,500),(708,560),(610,585)],np.int32)],0); skin=cv2.GaussianBlur(skin,(0,0),4)
    L=np.log(im.mean(2)+12); bl=lambda s:cv2.GaussianBlur(L*skin,(0,0),s)/np.maximum(cv2.GaussianBlur(skin,(0,0),s),.02)
    fine=np.clip((L-bl(9))/.55,-1,1)*skin; mid=np.clip((bl(4)-bl(34))/.6,-1,1)*skin; 
    M=np.zeros(L.shape,np.float32); cv2.fillPoly(M,[np.array([(580,545),(594,515),(708,494),(712,566),(606,592)],np.int32)],1); M=cv2.GaussianBlur(M,(0,0),5)
    fine,mid=[q*(1-M)+np.roll(q,(-46,200),(0,1))*M for q in (fine,mid)]; H=np.clip(.5+.36*fine+.30*mid,0,1); S=np.clip(.5+.22*fine+.20*mid,0,1)
    A=[];B=[]
    V=b['V']; dom=np.array(b['bones'])[b['W'].argmax(1)]
    for f in range(1,6):
        P_=[b['head']['finger%d-%d.R'%(f,i)] for i in (1,2,3)]; e=b['tail']['finger%d-3.R'%f]; own=np.array([n.startswith('finger%d'%f) for n in dom]); d=(e-P_[2])[:2]; d/=np.linalg.norm(d); q=V[own][:,:2]@d; tip=e[:2]+d*(q.max()-e[:2]@d); P_=[p[:2] for p in P_]+[tip]
        for i in range(4):
            A.append(P_[i]); B.append(MARK[f][i]); w=WIDE[f][i]
            if w:
                a_=P_[i]-P_[i-1]; a_/=np.linalg.norm(a_); m=np.array(MARK[f][i],float)-np.array(MARK[f][i-1],float); m/=np.linalg.norm(m); c=P_[i]-(a_*6 if i==3 else 0); cm=np.array(MARK[f][i],float)-(m*30 if i==3 else 0); near=own&(np.abs((V[:,:2]-c)@a_)<4); sd=np.array([a_[1],-a_[0]]); o=(V[near][:,:2]-c)@sd; sm=np.array([-m[1],m[0]])
                A+=[c+sd*o.max(),c+sd*o.min()]; B+=[cm+sm*w,cm-sm*w]
    for y_,l,r in ((0,(548,1080),(836,1080)),(-60,(548,1290),(822,1290)),(45,None,(866,850)),(75,None,(856,740))):
        near=np.abs(V[:,1]-y_)<5; near&=np.array([not n.startswith('finger1') and n!='metacarpal1.R' or y_<20 for n in dom]); q=V[near][:,0]
        if l: A.append((q.min(),y_)); B.append(l)
        A.append((q.max(),y_)); B.append(r)
    f=RBFInterpolator(np.array(A,float),np.array(B,float),kernel='thin_plate_spline',smoothing=2.); uv=f(V[:,:2])*k; _d.update(H=H.astype(np.float32),S=S.astype(np.float32),uv=np.stack([uv[:,0]/wid,1-uv[:,1]/hgt],1)); return _d
def real(ob,m,verts):
    """the second skin: creases, knuckles and tendons, only where the back of the hand looks up at rest"""
    import things as t, bpy
    d=creases(); me=ob.data; b=base(); r=bpy.data.meshes.new('r'); r.from_pydata([tuple(v) for v in b['V']],[],[tuple(f) for f in b['F']]); r.update(); nz=np.array([v.normal.z for v in r.vertices]); 
    if np.median(nz[b['V'][:,2]>np.quantile(b['V'][:,2],.8)])<0: nz=-nz
    w=np.clip((nz-.05)/.5,0,1); w=w*w*(3-2*w)
    lay=me.uv_layers.new(name='back'); lay.data.foreach_set('uv',np.array([d['uv'][l.vertex_index] for l in me.loops],np.float32).ravel()); at=me.attributes.new('up','FLOAT','POINT'); at.data.foreach_set('value',w.astype(np.float32))
    if m.get('real'): return
    m['real']=1; nt=m.node_tree; N=nt.nodes; K=nt.links; B=N['Principled BSDF']; uv=N.new('ShaderNodeUVMap'); uv.uv_map='back'; ub=N.new('ShaderNodeUVMap'); ub.uv_map='UV'
    for q in list(N):
        if q.type=='TEX_IMAGE': K.new(ub.outputs[0],q.inputs[0])
    a=N.new('ShaderNodeAttribute'); a.attribute_name='up'; h=N.new('ShaderNodeTexImage'); h.image=t.img('creaseH',d['H'],True); s=N.new('ShaderNodeTexImage'); s.image=t.img('creaseS',d['S'],True); [K.new(uv.outputs[0],q.inputs[0]) for q in (h,s)]
    old=B.inputs['Normal'].links[0].from_socket; bp=N.new('ShaderNodeBump'); bp.inputs['Distance'].default_value=.62*t.U; K.new(a.outputs['Fac'],bp.inputs['Strength']); K.new(h.outputs[0],bp.inputs['Height']); K.new(old,bp.inputs['Normal'])
    cl=N.new('ShaderNodeTexNoise'); cl.inputs['Scale'].default_value=1/(1.1*t.U); cl.inputs['Detail'].default_value=3; b2=N.new('ShaderNodeBump'); b2.inputs['Distance'].default_value=.05*t.U; K.new(cl.outputs[0],b2.inputs['Height']); K.new(bp.outputs[0],b2.inputs['Normal']); K.new(b2.outputs[0],B.inputs['Normal'])
    c0=B.inputs['Base Color'].links[0].from_socket; mp=N.new('ShaderNodeMapRange'); mp.inputs['From Min'].default_value=.2; mp.inputs['From Max'].default_value=.8; mp.inputs['To Min'].default_value=.74; mp.inputs['To Max'].default_value=1.17; K.new(s.outputs[0],mp.inputs['Value'])
    cr=N.new('ShaderNodeCombineColor'); pw=N.new('ShaderNodeMath'); pw.operation='POWER'; pw.inputs[1].default_value=.62; K.new(mp.outputs[0],pw.inputs[0]); K.new(pw.outputs[0],cr.inputs[0]); K.new(mp.outputs[0],cr.inputs[1]); K.new(mp.outputs[0],cr.inputs[2])
    mx=N.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; K.new(a.outputs['Fac'],mx.inputs['Factor']); K.new(c0,mx.inputs[6]); K.new(cr.outputs[0],mx.inputs[7]); K.new(mx.outputs[2],B.inputs['Base Color'])
def hand(pose,at,turn=0,tip=None,lift=0,pitch=0,roll=0,skin='young_caucasian_male/young_lightskinned_male_diffuse',tone=(1,1,1),name='hand',sleeve=None,scale=1.):
    """tip=i: the end of that finger stands at `at` (x,v,z mm); else the wrist does. turn: degrees to the left, as everything here; pitch: the wrist higher"""
    import things as t, bpy
    from mathutils import Matrix
    P=POSE[pose] if isinstance(pose,str) else pose; V,T,G=posed(P); b=base()
    fc=[(f,u) for f,u in zip(b['F'],b['UV']) if min(b['V'][q][1] for q in f)>(-105 if sleeve is not None else -999)]
    R=rot((0,0,1),turn)@rot((1,0,0),-pitch)@rot((0,1,0),roll)*scale; V=V@R.T; o=(R@T[tip] if tip else np.zeros(3)); V=V-o+np.array(at,float)
    f=SK+skin+'.png'; q=cv2.imread(f)[...,::-1]; q=np.clip(q*np.array(tone),0,255).astype(np.uint8); m=t.mat('skin',tex=t.img('skin',np.ascontiguousarray(q)),rough=.46,spec=.42,sss=.22,bump=(t.img('skinh',bumpmap(f),True),.55))
    ob=t.body(name,V,[f for f,_ in fc],m,[u for _,u in fc],smooth=True); 
    import bmesh; bm=bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(ob.data); bm.free()
    real(ob,m,None); s=ob.modifiers.new('s','SUBSURF'); s.levels=s.render_levels=2; obs=[ob]
    if sleeve is not None: obs+=cuff(P,G,R,o,at,**sleeve)
    return obs
def cuff(P,G,R,o,at,start=-28,long=260,colour='#e9e2d2',seed=3,r=(36,29)):
    """a shirt's cuff and sleeve round the forearm: buttoned band with its two seams, behind it the cloth in folds"""
    import things as t
    from world import noise
    N=120; b=base(); W=b['head']['wrist.R']; el=b['head']['lowerarm01.R']; d=el-W; d/=np.linalg.norm(d); ax=np.cross(d,[0,0,1.]); ax/=np.linalg.norm(ax); up=np.cross(ax,d); rng=np.random.default_rng(seed)
    f=noise(200,200,26,seed,3); g=noise(200,200,9,seed+4,2)
    # along the arm: (distance from the wrist, how wide, how much it folds)
    pr=[(-start+3,.965,0),(-start,.985,0),(-start-1.2,1.01,0),(-start-.6,1.03,0)]+[(-start+q,1.035,.0) for q in (2,8,20,34,48,56)]+[(-start+59,1.02,.0),(-start+61,1.06,.4)]+[(-start+61+q,1.12+.2*min(1,q/60),min(1,.4+q/30)) for q in np.arange(2,long,2.5)]
    V=[];F=[];uv=[]
    for i,(s,k,w) in enumerate(pr):
        for a in range(N):
            an=2*math.pi*a/N; u_=s+start-61; am=.5+.5*math.sin(an*2+u_/34+seed); fo=w*(.05*math.sin(an*9+seed)*max(0,1-u_/26)+.062*am*math.sin(u_/6.2+2.4*math.sin(an+u_/60+seed)+1.1*f[(i*3)%200,int(a*200/N)])+.05*f[(i*2)%200,int(a*200/N)])
            q=k*(1+fo); V.append(W+d*s+ax*math.cos(an)*r[0]*q+up*math.sin(an)*r[1]*q)
    for i in range(len(pr)-1):
        for a in range(N): F.append((i*N+a,i*N+(a+1)%N,(i+1)*N+(a+1)%N,(i+1)*N+a)); uv.append([(a/N*230/40,pr[i][0]/40),((a+1)/N*230/40,pr[i][0]/40),((a+1)/N*230/40,pr[i+1][0]/40),(a/N*230/40,pr[i+1][0]/40)])
    V=np.array(V); 
    # the forearm is the root of the pose, so the sleeve stands still with it
    V=V@R.T-o+np.array(at,float); n=512; yy,xx=np.mgrid[0:n,0:n]; we=((np.sin(xx*2*math.pi/8)*.5+.5)*((yy//4)%2)+(np.sin(yy*2*math.pi/8)*.5+.5)*(1-(yy//4)%2)).astype(np.float32)
    m=t.mat('shirt',colour,rough=.85,sheen=.2,spec=.2); m2=m
    if 'weave' not in t._img: 
        nt=m.node_tree; tx=nt.nodes.new('ShaderNodeTexImage'); tx.image=t.img('weave',we,True); q=nt.nodes.new('ShaderNodeBump'); q.inputs['Distance'].default_value=.02; q.inputs['Strength'].default_value=.6; nt.links.new(tx.outputs[0],q.inputs['Height']); nt.links.new(q.outputs[0],nt.nodes['Principled BSDF'].inputs['Normal'])
    ob=t.body('sleeve',V,F,m,uv,smooth=True); s=ob.modifiers.new('s','SUBSURF'); s.levels=s.render_levels=1
    import bmesh; bm=bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(ob.data); bm.free()
    # two seams of small stitches
    th=t.mat('shirtthread','#cfc4ab',rough=.8); obs=[ob]; from mathutils import Matrix as Mx, Vector; import bpy; bm=bmesh.new()
    for s_ in (4.5,53):
        k=1.04
        for i in range(84):
            an=2*math.pi*(i+.5)/84; p=W+d*(-start+s_)+ax*math.cos(an)*r[0]*k+up*math.sin(an)*r[1]*k; tn=-ax*math.sin(an)*r[0]+up*math.cos(an)*r[1]; p=(R@p)-o+np.array(at,float); tn=Vector(R@tn).normalized()
            bmesh.ops.create_uvsphere(bm,u_segments=6,v_segments=5,radius=1,matrix=Mx.Translation(Vector(p)*t.U)@tn.to_track_quat('X','Z').to_matrix().to_4x4()@Mx.Diagonal((.95*t.U,.28*t.U,.28*t.U,1)))
    me=bpy.data.meshes.new('seam'); bm.to_mesh(me); bm.free(); me.materials.append(th); o2=bpy.data.objects.new('seam',me); t.sc.collection.objects.link(o2); return obs+[o2]
