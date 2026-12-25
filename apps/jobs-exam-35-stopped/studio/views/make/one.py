"""python3 one.py <id> <phone|desk>[-night] <px> [ground|all]   ->  job/<id>/: ground/, pieces/, the whole picture, words"""
import sys,os; sys.path.insert(0,'/tmp/nora/views/make')
from places2 import *
import large, new_
from world import lay
from PIL import Image
import hashlib
OUTV='/tmp/nora/views/job/'; CACHE='/tmp/nora/views/cache/'
def new(v,px,seed=7,clear=False): return S(v.w,v.h,px=px,seed=seed,night=v.night,inks=INKS if not v.night else ['#ffcf5a','#dc6a3f','#8db4d6','#2a5296','#a08c98','#10183a'],light=(v.sun,-.35))
def alone(v,draw,px,seed):
    t=new(v,px,seed); lamplit(t); draw(t); on_=(t.A>.004)|(t.C.max(-1)>.02); ys,xs=np.where(on_.any(1))[0],np.where(on_.any(0))[0]; m=8
    y0,y1,x0,x1=max(0,ys[0]-m),min(t.H,ys[-1]+m),max(0,xs[0]-m),min(t.W,xs[-1]+m); t.still=[(a-x0,b-y0,c-x0,d-y0) for a,b,c,d in t.still]; t.C=t.C[y0:y1,x0:x1].copy(); t.A=t.A[y0:y1,x0:x1].copy(); t.H,t.W=t.A.shape
    im=t.pull(); ink=np.clip((1-(im/rgb(t.paper)).min(-1))*1.02,0,1); a=np.maximum(t.A,ink*(t.C.max(-1)>.02)); b=(im-rgb(t.paper)*(1-a[...,None]))/np.maximum(a[...,None],1e-3)
    return Image.fromarray((np.dstack([np.clip(np.where(t.A[...,None]>.98,im,b),0,1),a])*255+.5).astype(np.uint8)),(int(x0),int(y0))
def pieces_of(v,j):
    m=M(v); k=kind_of(j); P_={}
    for st in STATE: P_[f'pile.{st}']=(lambda t,st=st:stake_piece(t,v,st),f'pile{v.sun}{v.dry}{st}')
    P_['next.today']=(lambda t:NEXT['letter' if k=='pad' else k](t,v,j,*m['next']),None)
    P_['next.resting']=(lambda t:n_pad(t,v,j,*m['next']),None)
    if j.get('note'): P_['note.rest']=(lambda t:torn(t,v,j,*m['note']),None)
    P_['advert.rest']=(lambda t:printed(t,v,j,*m['advert']),None); (new_.more(P_,v) if j['id']=='new' else None); return P_
SAYS=dict(pile='how it stands with this job: a pile, {}',next='{}',note='her own note',advert='the advertisement of {}')
def words_json(v): return {n:[round(q['x'],1),round(q['y']-q['size']*(.80+(q['lead']-1)/2)-q['size']*.12,1),round(q['w'],1),q['size']] for n,q in v.W.items()}
def make(id,form,px,only=None):
    desk,night=form.startswith('desk'),form.endswith('night'); f,sun,dark,gr,cols=ALL[id]; arr=ARR[id]; v=V2(desk,night,sun,arr,PH[arr]['H']); v.big=id in large.LARGE; v.h+=(0 if not v.big else 184 if desk else EXTRA[0]); v.dark=dark; v.ground=gr; v.cols=cols or T1; j=FACTS[id]; D_=OUTV+id+'/'
    [os.makedirs(D_+q,exist_ok=True) for q in('ground','pieces/'+form)]; s=new(v,px); f(s,v,j); fixed(s,v,j); header(v,j); m=M(v); next_words(v,j,*m['next'],kind_of(j)); note_words(v,j,*m['note'][:4]) if j.get('note') else None
    im=Image.fromarray((s.pull()*255+.5).astype(np.uint8)); im.quantize(256,dither=1).save(D_+f'ground/{form}.png') if only!='look' else None; w=im.convert('RGBA'); os.makedirs(CACHE,exist_ok=True); n=0
    for name,(draw,ck) in pieces_of(v,j).items():
        st=name.split('.')[1]
        shown=name in new_.SHOWN if name.split('.')[0] in new_.KINDS else st==j['st'] if name.startswith('pile') else st=='rest' or st==('resting' if kind_of(j)=='pad' else 'today')
        if only=='look' and not shown: continue
        c=CACHE+f'{form}{px}{ck}.png' if ck else None; n+=1
        if c and os.path.exists(c): 
            full=Image.open(c)
            if full.size!=im.size: a=Image.new('RGBA',im.size); a.paste(full,(0,0)); full=a
        else:
            q,at_=alone(v,draw,px,7+n); full=Image.new('RGBA',im.size if not ck else (im.width,round(660*px) if not desk else im.height)); full.paste(q,at_)
            if c: full.save(c+f'.{os.getpid()}',format='PNG',compress_level=1); os.replace(c+f'.{os.getpid()}',c); a=Image.new('RGBA',im.size); a.paste(full,(0,0)); full=a
        full.save(D_+f'pieces/{form}/{name}.png',compress_level=6) if only!='look' else None
        if shown and id=='new' and name.split('.')[0] in('low','high','bar'): x0,x1,_=scale_of(v); d=round((x1-x0)/60*(20 if name[0]=='h' else 12)*px); q=Image.new('RGBA',im.size); q.paste(full,(d,0)); full=q
        if shown: w.alpha_composite(full)
    lean(v,kind_of(j)); json.dump(dict(words=words_json(v),W=v.W,H=v.h,dry=v.dry),open(D_+f'{form}.told.json','w'),ensure_ascii=False)
    v.W['prev']['text'],v.W['following']['text']=[FACTS[ORDER[(ORDER.index(id)+d)%34]]['company'] for d in(-1,1)] if id in ORDER else ['',''];  q,at_=alone(v,lambda t:print_words(t,v),px,3); a=Image.new('RGBA',im.size); a.paste(q,at_); w.alpha_composite(a); w=w.convert('RGB')
    if only=='look': w.save(D_+f'{form}-look.png')
    else: w.quantize(256,dither=1).save(D_+f'{form}.png')
def says(id):
    j=FACTS[id]; k=kind_of(j); T=dict(letter='the board with the letter to write',forms='the pad of forms to fill in',laptop='the laptop, the call is on it',sketch='the drawing they asked for, half done',phone='her phone and a line to Mette',pad='a pad: nothing to write today'); P_={}
    for st in STATE: P_[f'pile.{st}']=0
    o={'pile':dict(says='the pile in the water: '+dict(worth='a lantern, worth it',perhaps='bare, perhaps',no='low, leave it',sent='a rope round it, sent',talking='a gull on it, in talks',over='broken off, over')[j['st']],over=3,first=j['st']),'next':dict(says=T[k],over=4,first='today' if k!='pad' else 'resting'),'advert':dict(says='their advertisement, '+j['company'],over=2,first='rest')}
    if j.get('note'): o['note']=dict(says='her own note',over=2,first='rest')
    if id=='new': o.update(new_.SAYS)
    return o
def tell(D_,o,keep,extra=None):
    sizes={}
    W={}
    for f in('phone','desk'):
        d=json.load(open(D_+f+'.told.json')); sizes[f]=[390 if f=='phone' else 1440,round(d['H'])]
        for n,at_ in d['words'].items():
            q=d['W'][n]; hx=lambda c:c if isinstance(c,str) else '#%02x%02x%02x'%tuple(int(round(float(a)*255)) for a in c)
            W.setdefault(n,{}).update({f:at_,'font':q['font'],'weight':q['weight'],'size':q['size'],'colour':hx(q['c']),'night':hx(q['night']),'align':q['align'],'lines':q['lines'],'lead':q['lead']})
    json.dump(dict(keep=keep,**o,words=W,size=sizes,**(extra or {})),open(D_+'pieces/pieces.json','w'),ensure_ascii=False,indent=1)
if __name__=='__main__' and sys.argv[1]=='tell':
    for id in ORDER+['new']:
        D_=OUTV+id+'/'
        if all(os.path.exists(D_+f+'.told.json') for f in('phone','desk')): tell(D_,says(id),{'phone':[40,640],'desk':[20,900]},new_.scale() if id=='new' else None)
elif __name__=='__main__': make(sys.argv[1],sys.argv[2],float(sys.argv[3]),sys.argv[4] if len(sys.argv)>4 else None); print('done',*sys.argv[1:3])
