import json,re,itertools
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter
H=Path(__file__).parent
def grid(path,cell,blur):
    im=Image.open(path).convert('RGB').resize((1440,900),Image.LANCZOS)
    if blur: im=im.filter(ImageFilter.BoxBlur(blur))
    g=np.asarray(im,dtype=np.float32)@np.array([.299,.587,.114],dtype=np.float32); h,w=900//cell,1440//cell
    return g[:h*cell,:w*cell].reshape(h,cell,w,cell).std((1,3))
def rect(still):
    h,w=still.shape; best=(0,None); up=np.zeros(w,int)
    for y in range(h):
        up=np.where(still[y],up+1,0); st=[]
        for x in range(w+1):
            v=up[x] if x<w else 0; s=x
            while st and st[-1][1]>=v:
                a,b=st.pop(); s=a
                if b*(x-a)>best[0]: best=(b*(x-a),(a,y-b+1,x,y+1))
            st.append((s,v))
    return best[0]/(h*w), best[1] and tuple(round(100*v/d) for v,d in zip(best[1],(w,h,w,h)))
rows={}
for run in ('look-5','look-6','look-7','look-8','look-9','look-11'):
    f=next((p for p in (H/f'judged-{run}.json',H/f'judged-{run}-shop.json') if p.exists()),None); d=json.loads(f.read_text()); d=d.get('result',d)
    key=json.load(open(f'TRIALS/keys/looks-{run}.json'))
    for t,rs in d.items():
        for r in rs:
            for b in (r or {}).get('builds',[]):
                l=b['label'].strip()[-1]; p=H/f'shots/{run}/{t}/{l}/desk-1.png'
                if not p.exists(): continue
                k=(t,p.stat().st_size); rows.setdefault(k,[p,0,0,[]]); rows[k][1]+=1
                hit=any(re.search(r'comput|desktop|1440|-3\b',x) and re.search(r'\bempt|\bblank|\bbare\b|unused|white space|wide .{0,12}(sky|ground|space|field)',x) for x in b['faults']); rows[k][2]+=hit; rows[k][3].append(b['overall'])
print(len(rows),'different computer pictures')
from statistics import mean
for cell,blur,th in itertools.product((12,20),(0,3,6),(1.6,3,5)):
    xs=[];ys=[]
    for k,(p,n,h,o) in rows.items(): a,_=rect(grid(p,cell,blur)<th); xs.append(a); ys.append(h/n)
    xs=np.array(xs); ys=np.array(ys); y=ys>=.5
    # share of pairs (named, not named) in the right order
    auc=np.mean([(a>b)+.5*(a==b) for a in xs[y] for b in xs[~y]]) if y.any() and (~y).any() else 0
    print(f'cell {cell} blur {blur} below {th}: r={np.corrcoef(xs,ys)[0,1]:.2f} order right {auc:.2f} | named {np.sort(xs[y]).round(2)} | not {np.sort(xs[~y]).round(2)}')
