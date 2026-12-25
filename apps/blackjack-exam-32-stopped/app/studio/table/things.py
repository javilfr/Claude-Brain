"""The things of the table as bodies in one lit room (Blender, Cycles). Units: 1 = 1 cm; every measure given in mm. x right, v away from the
player, z up; the eye stands over x=0, v=0. Every function returns the list of its objects, so that a picture can be made with or without it."""
import bpy, bmesh, math, os, sys, numpy as np
sys.path.insert(0,'/tmp/cards/one/make')
from mathutils import Vector, Matrix
import flat, cards, cv2
U=.1
sc=None; _mat={}; _img={}
def reset():
    global sc
    bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; _mat.clear(); _img.clear(); return sc
class Eye:
    """a pinhole over the table: f and the middle of the picture in points, pitch below the horizon in degrees, h in mm"""
    def __init__(s,w,h,pitch,f,high,cx=None,cy=None): s.w,s.h,s.f,s.high=w,h,f,high; s.cx,s.cy=cx or w/2,cy or h/2; t=s.t=math.radians(pitch); s.fw=np.array([0,math.cos(t),-math.sin(t)]); s.up=np.array([0,math.sin(t),math.cos(t)])
    def at(s,x,y,z=0): d=s.fw+np.array([(x-s.cx)/s.f,0,0])+s.up*((s.cy-y)/s.f); k=(z-s.high)/d[2]; return float(d[0]*k),float(d[1]*k)
    def see(s,x,v,z=0): q=np.array([x,v,z-s.high]); d=q@s.fw; return s.cx+s.f*x/d, s.cy-s.f*(q@s.up)/d
    def put(s,px):
        c=bpy.data.cameras.new('eye'); o=bpy.data.objects.new('eye',c); sc.collection.objects.link(o); sc.camera=o
        big=max(s.w,s.h); c.sensor_fit='AUTO'; c.sensor_width=big; c.lens=s.f; c.shift_x=-(s.cx-s.w/2)/big; c.shift_y=(s.cy-s.h/2)/big; c.clip_start=.1; c.clip_end=1000
        o.matrix_world=Matrix(((1,0,0,0),(0,s.up[1],-s.fw[1],0),(0,s.up[2],-s.fw[2],s.high*U),(0,0,0,1)))
        sc.render.resolution_x=int(s.w*px); sc.render.resolution_y=int(s.h*px); sc.render.resolution_percentage=100
    def matrix(s):
        """plane z=0 in mm (x right, y towards the player from the point below the eye) to points of the screen, 3x3"""
        a=np.array([[s.f,0,s.cx],[0,-s.f,s.cy],[0,0,1]])@np.array([[1,0,0],s.up,s.fw]); m=np.stack([a[:,0],-a[:,1],a@np.array([0,0,-s.high])],1); return m/m[2,2]
def _memo(f):
    d={}
    def g(*a,**k):
        key=repr((a,sorted(k.items())))
        if key not in d: d[key]=f(*a,**k)
        return d[key]
    return g
flat.chip,flat.plaque,flat.chart,cards.card=_memo(flat.chip),_memo(flat.plaque),_memo(flat.chart),_memo(cards.card)
def img(name,a,linear=False):
    """a picture (h,w,3|4 uint8, or float height) as a texture"""
    if name in _img: return _img[name]
    h,w=a.shape[:2]; f=a.dtype!=np.uint8
    i=bpy.data.images.new(name,w,h,alpha=a.ndim==3 and a.shape[2]==4,float_buffer=f)
    if a.ndim==2: a=np.repeat(a[...,None],3,2)
    if a.shape[2]==3: a=np.dstack([a,np.full((h,w),1. if f else 255,a.dtype)])
    b=a[::-1].astype(np.float32)/(1 if f else 255); i.colorspace_settings.name='Non-Color' if linear else 'sRGB'; i.pixels.foreach_set(b.ravel()); i.pack(); _img[name]=i; return i
def lin(h): c=np.array([int(h[i:i+2],16) for i in (1,3,5)])/255.; return tuple(np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4))+(1.,)
def mat(name,colour='#808080',tex=None,rough=.5,metal=0,coat=0,bump=None,noise=None,trans=0,ior=1.5,sheen=0,sss=0,spec=.5,emit=0,vary=0):
    """bump: (texture, depth mm); noise: (size mm, depth mm)"""
    if name in _mat: return _mat[name]
    m=bpy.data.materials.new(name); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; b=n['Principled BSDF']; I=b.inputs
    I['Base Color'].default_value=lin(colour); I['Roughness'].default_value=rough; I['Metallic'].default_value=metal; I['IOR'].default_value=ior; I['Coat Weight'].default_value=coat; I['Coat Roughness'].default_value=.08; I['Specular IOR Level'].default_value=spec
    I['Sheen Weight'].default_value=sheen; I['Sheen Roughness'].default_value=.5; I['Transmission Weight'].default_value=trans; I['Subsurface Weight'].default_value=sss; I['Subsurface Radius'].default_value=(.8,.3,.15); I['Subsurface Scale'].default_value=.25
    if emit: I['Emission Color'].default_value=lin(colour); I['Emission Strength'].default_value=emit
    if tex is not None: t=n.new('ShaderNodeTexImage'); t.image=tex; t.interpolation='Cubic'; t.extension='EXTEND'; l.new(t.outputs['Color'],I['Base Color'])
    if bump and tex is None or bump: t=n.new('ShaderNodeTexImage'); t.image=bump[0]; q=n.new('ShaderNodeBump'); q.inputs['Distance'].default_value=bump[1]*U; q.inputs['Strength'].default_value=1; l.new(t.outputs['Color'],q.inputs['Height']); l.new(q.outputs[0],I['Normal'])
    if noise: 
        g=n.new('ShaderNodeTexCoord'); t=n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=1/(noise[0]*U); t.inputs['Detail'].default_value=4; l.new(g.outputs['Object'],t.inputs['Vector']); q=n.new('ShaderNodeBump'); q.inputs['Distance'].default_value=noise[1]*U; l.new(t.outputs[0],q.inputs['Height']); l.new(q.outputs[0],I['Normal'])
    if trans:   # clear things let the lamp through
        o=n['Material Output']; mx=n.new('ShaderNodeMixShader'); tr=n.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value=(.86,.88,.9,1); lp=n.new('ShaderNodeLightPath'); l.new(lp.outputs['Is Shadow Ray'],mx.inputs[0]); l.new(b.outputs[0],mx.inputs[1]); l.new(tr.outputs[0],mx.inputs[2]); l.new(mx.outputs[0],o.inputs['Surface'])
    _mat[name]=m; return m
def clearmat(name,tex,rough=.8,emit=0):
    m=mat(name,tex=tex,rough=rough,spec=.15); n=m.node_tree.nodes; l=m.node_tree.links; t=[q for q in n if q.type=='TEX_IMAGE'][0]; b=n['Principled BSDF']; l.new(t.outputs['Alpha'],b.inputs['Alpha'])
    if emit: l.new(t.outputs['Color'],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=emit
    return m
def decal(name,arr,w,h,x,v,turn=0,z=.12,emit=0):
    """print or light that belongs to no body: a clear sheet on the cloth"""
    return [body(name,[(-w/2,-h/2,0),(w/2,-h/2,0),(w/2,h/2,0),(-w/2,h/2,0)],[(0,1,2,3)],clearmat(name,img(name,arr),emit=emit),[[(0,0),(1,0),(1,1),(0,1)]],at=(x,v,z),turn=turn)]
def body(name,verts,faces,ms,uv=None,which=None,smooth=False,at=(0,0,0),turn=0,tilt=None,bevel=0,seg=3):
    """verts in mm; uv: per face list of uv; which: material index per face"""
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(float(q)*U for q in v) for v in verts],[],faces); ms=ms if isinstance(ms,(list,tuple)) else [ms]
    for m in ms: me.materials.append(m)
    if uv: 
        L=me.uv_layers.new(name='UV'); L.data.foreach_set('uv',[float(q) for f in uv for p in f for q in p])
    if which is not None: me.polygons.foreach_set('material_index',which)
    if smooth: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    me.update(); o=bpy.data.objects.new(name,me); sc.collection.objects.link(o); o.location=[q*U for q in at]; o.rotation_euler=tilt or (0,0,math.radians(turn))
    if bevel: b=o.modifiers.new('b','BEVEL'); b.width=bevel*U; b.segments=seg; b.limit_method='ANGLE'; b.harden_normals=True; me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    return o
def rounded(w,h,r,n=8):
    o=[]
    for cx,cy,a in ((w/2-r,h/2-r,0),(-w/2+r,h/2-r,90),(-w/2+r,-h/2+r,180),(w/2-r,-h/2+r,270)): o+=[(cx+r*math.cos(math.radians(a+90*i/n)),cy+r*math.sin(math.radians(a+90*i/n))) for i in range(n+1)]
    return o
def slab(name,w,h,r,t,top,side,bend=0,**k):
    """a flat thing with round corners, picture on its top; bend: its short edges lie that many mm higher"""
    nx,ny=10,14; o=rounded(w,h,r); n=len(o)
    z=lambda x,y:bend*((2*y/h)**2*.7+(2*x/w)**2*.3)
    if not bend:
        V=[(x,y,t) for x,y in o]+[(x,y,0) for x,y in o]; F=[tuple(range(n))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)]
        uv=[[(x/w+.5,y/h+.5) for x,y in o]]+[[(0,0)]*4]*n; return body(name,V,F,[top,side],uv,[0]+[1]*n,**k)
    # rows of strips, so that the paper can bow
    ys=sorted(set([y for _,y in o]+[h*(i/ny-.5) for i in range(ny+1)])); V=[];F=[];uv=[];wh=[]
    half=lambda y:w/2 if abs(y)<=h/2-r else w/2-r+math.sqrt(max(0,r*r-(abs(y)-h/2+r)**2))
    for y in ys:
        for i in range(nx+1): x=half(y)*(2*i/nx-1); V.append((x,y,t+z(x,y)))
    m=nx+1; N=len(V); V+=[(x,y,q-t) for x,y,q in V]
    for j in range(len(ys)-1):
        for i in range(nx):
            f=(j*m+i,j*m+i+1,(j+1)*m+i+1,(j+1)*m+i); F.append(f); uv.append([(V[q][0]/w+.5,V[q][1]/h+.5) for q in f]); wh.append(0)
    edge=[i for i in range(m)]+[j*m+nx for j in range(1,len(ys))]+[(len(ys)-1)*m+i for i in range(nx-1,-1,-1)]+[j*m for j in range(len(ys)-2,0,-1)]
    K=len(V); V+=[V[a] for a in edge]+[V[a+N] for a in edge]; q=len(edge)   # the cut side has corners of its own, so that the light on the face stays flat
    for i in range(q): F.append((K+i,K+q+i,K+q+(i+1)%q,K+(i+1)%q)); uv.append([(0,0)]*4); wh.append(1)
    return body(name,V,F,[top,side],uv,wh,smooth=True,**k)
PAPERSIDE=lambda:mat('paperside','#e9e0cf',rough=.8)
def playing(k,s,x,v,turn,z=.0,scale=1.,bend=.35,name=None):
    n=(k+s) if s else k; t=img('card'+n,cards.card(k,s,w=840,edge=False)[...,:3] if k!='cut' else np.full((20,14,3),(200,24,24),np.uint8))
    m=mat('card'+n,tex=t,rough=.6,spec=.16)
    o=slab(name or 'card'+n,63.5,88.9,3.5,.3,m,PAPERSIDE(),bend,at=(x,v,z),turn=turn); o.scale=(scale,scale,1); return [o]
def _chipmesh(v):
    n='chip%d'%v
    if n in bpy.data.meshes: return bpy.data.meshes[n]
    R,T=19.5,3.3; prof=[(0,T-.12),(11.75,T-.12),(11.95,T),(14.2,T),(14.4,T-.08),(17.9,T-.06),(18.9,T-.14),(19.4,T-.5),(R,T-.95),(R,.95),(19.4,.5),(18.9,.14),(0,.14)]; N=96; V=[];F=[];uv=[]
    for r,z in prof:
        for i in range(N): a=2*math.pi*i/N; V.append((r*math.cos(a),r*math.sin(a),z))
    top=1/(1+1/8)
    for j in range(len(prof)-1):
        for i in range(N):
            i2=(i+1)%N; f=(j*N+i,(j+1)*N+i,(j+1)*N+i2,j*N+i2); F.append(f)
            if j<6 or j>9: uv.append([(V[q][0]/39+.5,(V[q][1]/39+.5)*top+(1-top)) for q in f])
            else: uv.append([(1-i/N,(1-top)*.5),(1-i/N,(1-top)*.4),(1-(i+1)/N,(1-top)*.4),(1-(i+1)/N,(1-top)*.5)])
    m=mat(n,tex=img(n,flat.chip(v)),rough=.52,spec=.4,noise=(.5,.05)); o=body(n+'proto',V,F,m,uv,smooth=True); me=o.data; me.name=n; bpy.data.objects.remove(o); return me
def chip(v,x,y,z,turn=0,tilt=None):
    o=bpy.data.objects.new('chip',_chipmesh(v)); sc.collection.objects.link(o); o.location=(x*U,y*U,z*U); o.rotation_euler=tilt or (0,0,math.radians(turn)); return o
def pile(vs,x,y,seed=1,loose=.6,turn=None,scale=1.,z=0,lean=(0,0)):
    r=np.random.default_rng(seed); obs=[chip(v,r.normal(0,loose)*(i>0)+lean[0]*i,r.normal(0,loose)*(i>0)+lean[1]*i,i*3.3,float(r.uniform(0,360)) if turn is None or i<len(vs)-1 else turn) for i,v in enumerate(vs)]; return group(obs,x,y,0,scale,z) if obs else []
def plaque(word,ink,x,y,turn,w,h,size,z=0,seed=1,scale=1.,**k):
    """one of the family: cast, bevelled, engraved; it lies on its printed place"""
    n='plaque'+word; 
    if n not in _mat: c_,h_=flat.plaque(word,w,h,ink,seed,size,**k); mat(n,tex=img(n,c_),rough=.42,spec=.32,coat=.09,bump=(img(n+'h',h_,True),.35))
    m=_mat[n]; e=lambda q:'#%02x%02x%02x'%tuple(int(int(ink[i:i+2],16)*q) for i in (1,3,5)); s=mat(n+'s',e(.93),rough=.4,coat=.2); T_=4.2
    o=rounded(w,h,3.6); N=len(o); ins=lambda d:[(px_*(1-2*d/w),py*(1-2*d/h)) for px_,py in o]
    V=[(a,b,T_) for a,b in ins(1.5)]+[(a,b,T_-.06) for a,b in ins(1.38)]+[(a,b,T_-1.2) for a,b in ins(.14)]+[(a,b,T_-1.5) for a,b in o]+[(a,b,.6) for a,b in o]+[(a,b,0) for a,b in ins(.6)]
    F=[tuple(range(N))]+[(j*N+i,(j+1)*N+i,(j+1)*N+(i+1)%N,j*N+(i+1)%N) for j in range(5) for i in range(N)]; uv=[[(V[q][0]/w+.5,V[q][1]/h+.5) for q in f] for f in F]
    b=body(n,V,F,[m,s],uv,[0]+[1]*5*N,smooth=True,at=(x,y,z),turn=turn); b.data.polygons[0].use_smooth=False; b.scale=(scale,scale,1); b['plaque']=1; return [b]
def cloth(c,arr):
    m=mat('cloth',tex=img('cloth',arr),rough=.92,spec=.18,sheen=.25,bump=(img('clothh',c.height if c.px>6 else cv2.resize(c.height,None,fx=.4,fy=.4,interpolation=cv2.INTER_AREA),True),.05))
    return [body('cloth',[(c.x0,c.v0,0),(c.x1,c.v0,0),(c.x1,c.v1,0),(c.x0,c.v1,0)],[(0,1,2,3)],m,[[(0,0),(1,0),(1,1),(0,1)]])]
def ACRYL():
    """two materials of clear acrylic: its faces, which only mirror, and its sawn edges, which gather the light"""
    if 'acryl' in _mat: return [_mat['acryl'],_mat['acryledge']]
    for nm,face in (('acryl',1),('acryledge',0)):
        m=bpy.data.materials.new(nm); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; n.clear(); o=n.new('ShaderNodeOutputMaterial'); mx=n.new('ShaderNodeMixShader'); tr=n.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value=(.93,.96,.97,1) if face else (.74,.82,.86,1)
        if face: b=n.new('ShaderNodeBsdfGlossy'); b.inputs['Roughness'].default_value=.03; f=n.new('ShaderNodeLayerWeight'); p=n.new('ShaderNodeMath'); p.operation='POWER'; p.inputs[1].default_value=4; l.new(f.outputs['Facing'],p.inputs[0]); q=n.new('ShaderNodeMath'); q.operation='MULTIPLY_ADD'; q.inputs[1].default_value=.55; q.inputs[2].default_value=.05; l.new(p.outputs[0],q.inputs[0]); l.new(q.outputs[0],mx.inputs[0])
        else: b=n.new('ShaderNodeBsdfPrincipled'); b.inputs['Base Color'].default_value=(.86,.93,.95,1); b.inputs['Roughness'].default_value=.15; b.inputs['Emission Color'].default_value=(.8,.9,1,1); b.inputs['Emission Strength'].default_value=.10; mx.inputs[0].default_value=.5
        l.new(tr.outputs[0],mx.inputs[1]); l.new(b.outputs[0],mx.inputs[2]); l.new(mx.outputs[0],o.inputs['Surface']); _mat[nm]=m
    return ACRYL()
def boxm(name,x0,x1,y0,y1,z0,z1,m,bevel=.6,shear=0):
    if isinstance(m,list):   # a clear sheet: its two large faces and four edges
        d=[x1-x0,y1-y0,z1-z0]; k=d.index(min(d)); return body(name,[(x,y,z) for x in (x0,x1) for y in (y0,y1) for z in (z0,z1)],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],m,which=[0 if i//2==k else 1 for i in range(6)])
    V=[(x+shear*z,y,z) for x in (x0,x1) for y in (y0,y1) for z in (z0,z1)]; F=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
    return body(name,V,F,m,bevel=bevel)
def group(obs,x,v,turn,scale=1.,z=0):
    e=bpy.data.objects.new('g',None); sc.collection.objects.link(e); 
    for o in obs: o.parent=e
    e.location=(x*U,v*U,z*U); e.rotation_euler=(0,0,math.radians(turn)); e.scale=(scale,)*3; return obs+[e]
WAIT=['KH','QS','AD','JC','KS','QH','JD','AC']
def shoe(x,v,turn,scale=1.,waiting=3,left=250,seed=4,slope=78,step=None,lip=True,sink=30,owed=None):
    """the dealing shoe after photograph 7, its mouth along its own +x. Every hand that waits to come back stands up out of the row by a
    third, face to the player, a red cut card at its back; at the very end of the pack the worn cut card of the house."""
    r=np.random.default_rng(seed); obs=[]; a=math.radians(slope); black=mat('abs','#17161c',rough=.33,noise=(1.2,.035)); red=mat('cutplastic','#d3201c',rough=.3,coat=.25); old=mat('cutold','#a8241c',rough=.55); w=46; L=250
    n=np.array([math.sin(a),0,math.cos(a)]); up=np.array([-math.cos(a),0,math.sin(a)]); side=mat('stackside','#f0e8d8',rough=.75); bk=mat('cardback',tex=img('cardback',cards.card('back',w=840,edge=False)[...,:3]),rough=.5,spec=.2)
    def leaf(d,m,h,wd,t,dy,dz,top=None,rot=0,rd=0):
        """a card leaning: d its distance behind the front one, dz how far it stands out, rot its lean to one side"""
        o=np.array([-5,0,6.5])-n*d-up*sink; V=[]; R=rounded(wd,h,rd or .01,5 if rd else 1); N=len(R); co,si=math.cos(rot),math.sin(rot)
        for q in (0,-t):
            for px_,py in R: X=px_*co-(py+h/2)*si; Y=px_*si+(py+h/2)*co; p=o+n*q+up*(Y+dz); V.append((p[0],X+dy,p[2]))
        F=[tuple(range(N)),tuple(range(2*N-1,N-1,-1))]+[(i,i+N,(i+1)%N+N,(i+1)%N) for i in range(N)]
        return body('leaf',V,F,[m,side if top is None else top],[[(px_/wd+.5,py/h+.5) for px_,py in R]]+[[(0,0)]*N]+[[(0,0)]*4]*N,[0]+[1]*(N+1))
    step=step or min(17.,66./max(1,waiting)); at=[4.2+i*step for i in range(waiting)]; pos=0.; k=0; i=0
    while pos<left*.3+2:
        if i<waiting and pos>=at[i]-.05:
            c=WAIT[i%8]; t=img('card'+c,cards.card(c[0],c[1],w=840,edge=False)[...,:3]); m=mat('card'+c,tex=t,rough=.6,spec=.16); ro=float(r.normal(0,.012)); dy=float(r.normal(0,.7))
            obs.append(leaf(pos,m,88.9,63.5,.32,dy,31+float(r.normal(0,1)),rot=ro,rd=3.5)); obs.append(leaf(pos+.34,red,88.9,65.9,.95,dy,33+float(r.normal(0,.4)),red,rot=ro,rd=3.8)); pos+=1.35; i+=1
        g=1 if k<5 else int(r.integers(2,4)); t=.3*g; obs.append(leaf(pos,bk if k==0 else side,88.9+r.normal(0,.15),63.5,t*.92,float(r.normal(0,.25)),float(r.normal(0,.15)),rd=3.5 if k<2 else 0)); pos+=t; k+=g
    obs.append(leaf(pos,old,97,63.5,1.,0,0,old,rd=3.5)); pos+=1.
    e=pos/math.sin(a); V=[]
    for y in (-31,31):
        for px_,pz in ((-8-e,6),(-8-e-44*math.cos(a)/math.sin(a),50),(-8-e-44*math.cos(a)/math.sin(a)-34,50),(-8-e-60,6)): V.append((px_,y,pz))
    obs.append(body('wedge',V,[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],black,bevel=1.5)); obs.append(boxm('base',-L,2,-w,w,0,6,black,1)); top=60; f=top/math.tan(a)
    for y in (-1,1):
        q=y*(w-4); V=[]
        for yy in (q,q+y*4): V+=[(2,yy,3),(2,yy,30),(-f-1,yy,top),(-L,yy,top),(-L,yy,3)]
        fc=[(0,1,2,3,4),(9,8,7,6,5)]+[(i,i+5,(i+1)%5+5,(i+1)%5) for i in range(5)]; obs.append(body('cheek',V,fc if y>0 else [t[::-1] for t in fc],ACRYL(),which=[0,0]+[1]*5))
    obs.append(boxm('backplate',-L-5,-L,-w,w,3,top,ACRYL(),.7))
    if lip: P_=[(0,0),(22,0),(22,3),(7,30),(0,30)]; obs.append(body('lip',[(p[0],y,p[1]) for y in (-w,w) for p in P_],[(0,1,2,3,4),(9,8,7,6,5)]+[(i,i+5,(i+1)%5+5,(i+1)%5) for i in range(5)],black,bevel=1.2))
    if owed:   # its words on the sloping lip
        m=clearmat('owed',img('owed',flat.words(lambda c:flat.text(c,owed,flat.T('Besley',700,8.7),0,3.1,flat.P('#fbf0d6'),'m',.1),88,16,worn=0)),emit=.25); q=[]
        for y,u_ in ((-44,-1),(44,-1),(44,1),(-44,1)): k_=.5+u_*8/30.9; q.append((22-15*k_+.35,y,3+27*k_+.25))
        obs.append(body('owed',q,[(0,1,2,3)],m,[[(0,0),(1,0),(1,1),(0,1)]]))
    return group(obs,x,v,turn,scale)
def rack(x,v,turn,n=100,scale=1.,seed=2):
    r=np.random.default_rng(seed); obs=[boxm('rb',-37,37,-50,50,0,5,mat('abs','#141318',rough=.35),1)]; side=mat('stackside','#f0e8d8',rough=.75); bk=mat('cardback',tex=img('cardback',cards.card('back',w=840,edge=False)[...,:3]),rough=.42,coat=.12); z=5
    k=0
    while k<n:
        g=int(r.integers(2,6)); obs.append(slab('used',63.5,88.9,3.5,.3*g*.95,bk,side,at=(r.normal(0,.5),r.normal(0,.6),z),turn=r.normal(0,.35))); z+=.3*g; k+=g
    for q in (-1,1): obs+= [boxm('rw',q*36-2,q*36+2,-50,-14,5,66,ACRYL(),.6),boxm('rw',q*36-2,q*36+2,14,50,5,66,ACRYL(),.6)]
    obs.append(boxm('rw',-37,37,48,52,5,66,ACRYL(),.6)); return group(obs,x,v,turn,scale)
def tray(x,v,turn,rows,scale=1.,seed=3,deep=150,z=0):
    """the dealer's float: a metal tray, chips standing on edge in its grooves; rows: (value, how many)"""
    r=np.random.default_rng(seed); p=43.; W=p*len(rows); st=mat('steel','#b9b4aa',rough=.28,metal=1); obs=[]; N=16; V=[];F=[]
    for y in (0,deep):
        for i in range(len(rows)):
            for j in range(N+1): a=math.pi*(1+j/N); V.append((-W/2+p*(i+.5)+20.4*math.cos(a),y,24+20.4*math.sin(a)*.8))
    m=(N+1)*len(rows); F=[(i,i+1,i+1+m,i+m) for i in range(m-1)]; obs.append(body('grooves',V,F,st,smooth=False))
    for a in ((-W/2-6,W/2+6,-8,0),(-W/2-6,W/2+6,deep,deep+8),(-W/2-6,-W/2,0,deep),(W/2,W/2+6,0,deep)): obs.append(boxm('rim',*a,0,26,st,2))
    for i,(val,k) in enumerate(rows):
        y=4.
        for q in range(k):
            o=chip(val,0,0,0,tilt=(math.radians(90),float(r.uniform(0,6.28)),0)); o.rotation_euler=(Matrix.Rotation(math.radians(-90),3,'X')@Matrix.Rotation(float(r.uniform(0,6.28)),3,'Z')).to_euler(); o.location=((-W/2+p*(i+.5))*U,y*U,(24+4+r.normal(0,.15))*U); y+=3.34; obs.append(o)
    obs.append(boxm('well',-W/2-3,W/2+3,-3,deep+3,-z/scale+.2,-z/scale+.9,mat('well','#3a3634',rough=.5),0)); return group(obs,x,v,turn,scale,z)
def rail(arc,colour='#8c4a24',thread='#f2dfb4',a0=60,a1=120,wide=95,high=19,N=160):
    """the padded rim: arc=(centre v, radius of its inner edge)"""
    vc,R=arc; m=mat('vinyl',colour,rough=.38,spec=.5,noise=(1.1,.10),coat=.08); obs=[]
    prof=[(0,-1),(-1,3),(.4,8),(3.5,12.5),(8,15.4),(10.5,15.7),(11.6,14.9),(12.7,15.8),(16,17.2),(24,high),(40,high+1.6),(60,high+.6),(wide,high-6),(wide+4,0)]; q=[]
    from world import curve
    pr=curve(prof,4); A=[math.radians(a0+(a1-a0)*i/N)-math.pi for i in range(N+1)]; A=[-math.radians(a0+(a1-a0)*i/N) for i in range(N+1)]
    V=[((R+d)*math.cos(a),vc+(R+d)*math.sin(a),z) for a in A for d,z in pr]; n=len(pr); F=[(i*n+j,i*n+j+1,(i+1)*n+j+1,(i+1)*n+j) for i in range(N) for j in range(n-1)]; obs.append(body('rail',V,F,m,smooth=True))
    th=mat('thread',thread,rough=.7); step=4.6; r=np.random.default_rng(8); L=math.radians(a1-a0)*(R+8.6)
    bm=bmesh.new(); 
    for d,z in ((8.9,15.55),(14.6,16.75)):
        for i in range(int(L/step)):
            a=-math.radians(a0)-(i+.5)*step/(R+d); M=Matrix.Translation(((R+d)*math.cos(a)*U,(vc+(R+d)*math.sin(a))*U,(z+.12)*U))@Matrix.Rotation(a+math.pi/2+r.normal(0,.03),4,'Z')@Matrix.Diagonal((1.62*U,.42*U,.36*U,1)); bmesh.ops.create_uvsphere(bm,u_segments=8,v_segments=4,radius=1,matrix=M)
    me=bpy.data.meshes.new('st'); bm.to_mesh(me); bm.free(); me.materials.append(th); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); o=bpy.data.objects.new('stitches',me); sc.collection.objects.link(o); return obs+[o]
def paper(name,arr,w,h,x,v,turn,r=2,z=0,bend=.4,rough=.5): return [slab(name,w,h,r,.4,mat(name,tex=img(name,arr),rough=rough,coat=.15),PAPERSIDE(),bend,at=(x,v,z),turn=turn)]
def lamp(x,v,z,w,h,power,colour=(1,.80,.56),aim=(0,150),spread=150):
    L=bpy.data.lights.new('lamp','AREA'); L.shape='RECTANGLE'; L.size=w*U; L.size_y=h*U; L.energy=power; L.color=colour; L.spread=math.radians(spread); o=bpy.data.objects.new('lamp',L); sc.collection.objects.link(o); o.location=(x*U,v*U,z*U); o.rotation_euler=(Vector((aim[0]*U,aim[1]*U,0))-o.location).to_track_quat('-Z','Y').to_euler(); return o
def air(colour,power):
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; b=w.node_tree.nodes['Background']; b.inputs[0].default_value=lin(colour); b.inputs[1].default_value=power
def shoot(path,samples=96,noise=.02,exposure=0.,look='None'):
    c=sc.cycles; sc.render.engine='CYCLES'; c.device='CPU'; c.samples=samples; c.use_adaptive_sampling=True; c.adaptive_threshold=noise; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=10; c.transparent_max_bounces=12; c.transmission_bounces=10; c.caustics_refractive=False; c.caustics_reflective=False; c.sample_clamp_indirect=4
    c.filter_width=1.2; sc.view_settings.view_transform='Standard'; sc.view_settings.look=look; sc.view_settings.exposure=exposure; sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGB'; sc.render.filepath=path; sc.render.use_persistent_data=KEEP
    bpy.ops.render.render(write_still=True)
def tiled(path,samples,nx=3,ny=2,pad=20):
    """a large picture in overlapping parts, so that it needs little memory"""
    r=sc.render; W,H=r.resolution_x,r.resolution_y; out=np.zeros((H,W,3),np.float32); wt=np.zeros((H,W,1),np.float32); r.use_border=r.use_crop_to_border=True
    for j in range(ny):
        for i in range(nx):
            x0,x1,y0,y1=max(0,W*i//nx-pad),min(W,W*(i+1)//nx+pad),max(0,H*j//ny-pad),min(H,H*(j+1)//ny+pad); r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=x0/W,x1/W,1-y1/H,1-y0/H
            q='/tmp/parts/%s_%d%d.png'%(os.path.basename(path),i,j)
            if not (os.path.exists(q) and cv2.imread(q) is not None): shoot(q+'.new.png',samples=samples); os.replace(q+'.new.png',q)
            a=cv2.imread(q).astype(np.float32); h,w=a.shape[:2]; x1,y1=min(W,x0+w),min(H,y0+h); a=a[:y1-y0,:x1-x0]; h,w=a.shape[:2]
            fx=np.minimum(1,np.minimum((np.arange(w)+1)/(2*pad) if x0 else 1,(w-np.arange(w))/(2*pad) if x1<W else 1)*np.ones(w)); fy=np.minimum(1,np.minimum((np.arange(h)+1)/(2*pad) if y0 else 1,(h-np.arange(h))/(2*pad) if y1<H else 1)*np.ones(h)); m=(fy[:,None]*fx[None])[...,None].astype(np.float32)
            out[y0:y1,x0:x1]+=a*m; wt[y0:y1,x0:x1]+=m; print('part',i,j,flush=True)
    r.use_border=False; cv2.imwrite(path,np.clip(out/np.maximum(wt,1e-6)+.5,0,255).astype(np.uint8))
def grade(path,out=None):
    """the last step for every picture and piece alike: a little more depth and warmth, no effect"""
    a=cv2.imread(path)[...,::-1].astype(np.float32)/255; a=a*GAIN; a=np.where(a>.8,.8+.2*np.tanh((a-.8)/.2),a); a=np.clip(a,0,1); a=a+.10*(a-a*a)*(2*a-.72)*2; l=a.mean(-1,keepdims=True); a=np.clip(l+(a-l)*1.07,0,1); cv2.imwrite(out or path,(a[...,::-1]*255+.5).astype(np.uint8))
KEEP=False
GAIN=np.array([1.08,1.12,1.20],np.float32)
