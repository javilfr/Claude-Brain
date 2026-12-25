"""One view, whole and in pieces, from one lit room.  python take.py <card|ten|signals> <phone|desk> <px> [whole|pieces] [out folder]
whole: the room as it stands with the words on it, one render; pieces: ground, every piece by itself, and the whole joined from them."""
from views import *
import views, importlib, cv2, shutil
from PIL import Image
view,form,px=sys.argv[1],sys.argv[2],float(sys.argv[3]); what=(sys.argv+['whole'])[4]; out=(sys.argv+[None]*2)[5] or ROOT+'/'+view; M=importlib.import_module('v_'+view)
os.makedirs(out,exist_ok=True); tmp='/tmp/two-%s-%s-%d'%(view,form,os.getpid()); T0=time.time(); print(view,form,px,what,flush=True)
def words(im):
    """the words that change, as the app will set them, only for the whole picture"""
    a=np.dstack([im,np.full(im.shape[:2],255,np.uint8)]); a=np.ascontiguousarray(a); sf=skia.Surface(a,colorType=skia.kRGBA_8888_ColorType); c=sf.getCanvas(); c.scale(px,px)
    for n,q in M.LINES[form].items():
        x,y,w,z,wt,co,it,k=q[:8]; f=T('Besley',wt,z,it=it); right=n=='next' and len(q)<9
        for i,l in enumerate(wrap(M.SAY_[n],f,w)): text(c,l,f,x,y+i*z*1.28,P(co,.94),'r' if right else 'l')
    sf.flushAndSubmit(); return a[...,:3]
def over(a,p): al=p[...,3:].astype(np.float32)/255; return np.clip(a*(1-al)+p[...,:3]*al+.5,0,255).astype(np.uint8)
first=lambda n:M.FIRST.get(n,'rest'); last=lambda z:(z[0][1]=='lifted',M.OVER.get(z[0][0],1))
if what=='join':   # the whole again out of ground and pieces, nothing lit anew
    rd=lambda p:np.asarray(Image.open(p)).copy(); im=rd(out+'/ground/%s.png'%form)[...,:3]; d=out+'/pieces/%s/'%form; q=[tuple(f[:-4].split('.')) for f in os.listdir(d)]
    for (n,s_),f in sorted((((n,s_),n+'.'+s_+'.png') for n,s_ in q if first(n)==s_),key=last): im=over(im,rd(d+f))
    Image.fromarray(words(np.ascontiguousarray(im))).save(out+'/%s.png'%form,compress_level=1); print(view,form,'joined'); sys.exit()
E=M.scene(px,form); sc=t.sc; t.KEEP=True; R=sc.render; first=lambda n:M.FIRST.get(n,'rest'); ALL=[(n,s) for n in REG for s in REG[n]]; W_,H_=int(E.w*px),int(E.h*px)
def show(on):
    for n,s in ALL:
        for o in REG[n][s]: o.hide_render=(n,s) not in on
def shot(path,box=None,samples=None):
    R.use_border=box is not None; R.use_crop_to_border=box is not None
    if box: R.border_min_x,R.border_max_x=box[0]/W_,box[2]/W_; R.border_min_y,R.border_max_y=1-box[3]/H_,1-box[1]/H_
    shoot(path,samples=samples or (20 if px<1.5 else 24)); 
    if hasattr(t,'grade'): t.grade(path)
    return cv2.imread(path)[...,::-1]
def mask(path,obs,box):
    keep={o.name for o in obs}; k=[o for o in sc.objects if o.type=='MESH' and o.name not in keep]
    for o in k: o.is_holdout=True
    R.film_transparent=True; R.image_settings.color_mode='RGBA'; R.use_border=R.use_crop_to_border=True
    c=sc.cycles; c.samples=24; c.use_denoising=False; c.max_bounces=0; R.filepath=path; R.image_settings.color_mode='RGBA'; bpy.ops.render.render(write_still=True)
    for o in k: o.is_holdout=False
    R.film_transparent=False; c.max_bounces=5; return cv2.imread(path,-1)[...,3]
def bbox(obs,pad):
    q=[]; bpy.context.view_layer.update()
    for o in obs:
        if o.type!='MESH': continue
        for v in o.bound_box: p=o.matrix_world@Vector(v); q.append(E.see(p.x/U,p.y/U,max(0,p.z/U)))
    q=np.array(q); a,b=q.min(0)-pad,q.max(0)+pad*1.25; return [int(max(0,a[0])*px),int(max(0,a[1])*px),int(min(E.w,b[0])*px),int(min(E.h,b[1])*px)]
save=lambda a,p:(os.makedirs(os.path.dirname(p),exist_ok=True),Image.fromarray(a).save(p,compress_level=1))
if what.startswith('crop'):
    show([(n,first(n)) for n in REG]); x,y,w,h=[float(q) for q in what[4:].split(',')]; save(shot(tmp+'.png',[int(x*px),int(y*px),int((x+w)*px),int((y+h)*px)],24),out+'/%s-%d-%d.png'%(form,x,y))
elif what=='whole':
    show([(n,first(n)) for n in REG]); im=shot(tmp+'.png')
    for n in M.FLAT:
        if first(n) or form+n in ('phonering','phonetick'): 
            if first(n): im=over(im,M.marks(form,n,px))
    save(words(im),out+'/%s.png'%form)
else:
    show([]); G=shot(tmp+'.png').copy(); save(G,out+'/ground/%s.png'%form); print(view,form,'ground',round(time.time()-T0),flush=True); im=G.copy(); done={}
    D=np.array([7,10,26],np.float32)
    B={}
    for n,s in ALL: b=bbox(REG[n][s],58 if s=='lifted' else 34 if n.startswith('hand') else 16); B[n,s]=[max(0,b[0]),max(0,b[1]),min(W_,b[2]),min(H_,b[3])]
    apart=lambda a,b:a[2]<=b[0] or b[2]<=a[0] or a[3]<=b[1] or b[3]<=a[1]; lots=[]
    for k in ALL:   # what does not touch is taken together
        for l in lots:
            if all(apart(B[k],B[q]) for q in l): l.append(k); break
        else: lots.append([k])
    def taken():
        for l in lots:
            u=[min(B[k][0] for k in l),min(B[k][1] for k in l),max(B[k][2] for k in l),max(B[k][3] for k in l)]; show(l); A=shot(tmp+'p.png',u).astype(np.float32); m=mask(tmp+'m.png',[o for k in l for o in REG[k[0]][k[1]]],u).astype(np.float32)/255
            for k in l: b=B[k]; c=np.s_[b[1]-u[1]:b[3]-u[1],b[0]-u[0]:b[2]-u[0]]; yield k[0],k[1],b,A[c],m[c]
    for n,s,box,A,m in taken():
        h,w=A.shape[:2]; y0,x0=box[1],box[0]; g=G[y0:y0+h,x0:x0+w].astype(np.float32); m=m[:h,:w]; d=g-D; al=((g-A)*d).sum(-1)/np.maximum((d*d).sum(-1),60.)
        al=cv2.GaussianBlur(np.clip(al,0,.93).astype(np.float32),(0,0),.5*px); al=np.clip((al-.03)/.97,0,1); e=np.ones((h,w),np.float32); k=int(5*px)
        if y0>0: e[:k]*=np.linspace(0,1,k)[:,None]
        if x0>0: e[:,:k]*=np.linspace(0,1,k)[None]
        if y0+h<H_: e[-k:]*=np.linspace(1,0,k)[:,None]
        if x0+w<W_: e[:,-k:]*=np.linspace(1,0,k)[None]
        al*=e; a=m+(1-m)*al
        # at the edge the picture holds a little of the ground: the thing's own colour goes out to it
        core=(m>.98).astype(np.float32); bl=lambda q:cv2.GaussianBlur(q,(0,0),.9*px); inner=bl(A*core[...,None])/np.maximum(bl(core),1e-3)[...,None]; col=np.where((m>.98)[...,None],A,np.where((bl(core)>.02)[...,None],inner,A)); c=(col*m[...,None]+D*((1-m)*al)[...,None])/np.maximum(a,1e-4)[...,None]
        q=np.zeros((H_,W_,4),np.uint8); q[y0:y0+h,x0:x0+w]=np.clip(np.dstack([c,a*255])+.5,0,255); q[q[...,3]==0]=0; save(q,out+'/pieces/%s/%s.%s.png'%(form,n,s)); done[n,s]=q if s==first(n) else None; print(view,form,n,s,round(time.time()-T0),flush=True)
    for n in M.FLAT: q=M.marks(form,n,px); save(q,out+'/pieces/%s/%s.rest.png'%(form,n)); done[n,'rest']=q if first(n) else None
    for (n,s),q in sorted(((k,q) for k,q in done.items() if q is not None),key=last): im=over(im,q)
    save(words(im),out+'/%s.png'%form)
[os.remove(p) for p in (tmp+'.png',tmp+'p.png',tmp+'m.png') if os.path.exists(p)]
print(view,form,'done',round(time.time()-T0))
