import OpenEXR, numpy as np, json, cv2, sys
def load(p):
    f=OpenEXR.File(p+'.exr',separate_channels=True); ch=f.channels(); g=lambda s:[k for k in ch if k.endswith(s)]
    def pick(pas,cs): 
        r=[]
        for c in cs:
            k=[k for k in ch if (('.'+pas+'.'+c) in k or k==pas+'.'+c)]; r.append(ch[k[0]].pixels.astype('f4'))
        return np.stack(r,-1) if len(r)>1 else r[0]
    names=list(ch)
    d={}
    d['rgb']=pick('Combined','RGB')
    for n,a in (('normal',('Normal',)),('color',('Diffuse Color','DiffCol'))):
        for q in a:
            try: d[n]=pick(q,'XYZ' if n=='normal' else 'RGB'); break
            except IndexError: pass
    for q in ('Depth',):
        for c in 'ZVX':
            try: d['z']=pick(q,c); break
            except IndexError: pass
    for q in ('Object Index','IndexOB'):
        for c in 'XV':
            try: d['id']=np.rint(pick(q,c)).astype('i4'); break
            except IndexError: pass
    if 'id' not in d or 'color' not in d: raise SystemExit(names)
    j=json.load(open(p+'.json')); d['kinds']={int(k):v for k,v in j['kinds'].items()}; d['cam']=j['cam']; d['size']=j['size']; return d
def srgb(x): x=np.clip(x,0,1); return np.where(x<.0031308,12.92*x,1.055*x**(1/2.4)-.055)
def tone(x,e=1.): # soft shoulder that keeps the colours
    x=np.maximum(x*e,0); m=x.max(-1,keepdims=True); k=np.where(m>.72,.72+.28*np.tanh((m-.72)/.42),m)/np.maximum(m,1e-6); y=x*k; return y+(1-1/np.maximum(1,m*.8))*.25*(k*m-y).clip(0)
if __name__=='__main__':
    d=load(sys.argv[1]); im=srgb(tone(d['rgb'],float(sys.argv[2]) if len(sys.argv)>2 else 1)); cv2.imwrite(sys.argv[1]+'.png',(im[...,::-1]*255).astype('u1'))
