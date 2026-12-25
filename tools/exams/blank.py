"""The largest blank rectangle of each computer picture, beside what blind readers said about emptiness there."""
import json,re,sys
from pathlib import Path
import numpy as np
from PIL import Image
H=Path(__file__).parent
def blank(path,cell=12):
    im=np.asarray(Image.open(path).convert('RGB').resize((1440,900),Image.LANCZOS),dtype=np.float32); g=im@np.array([.299,.587,.114],dtype=np.float32)
    h,w=900//cell,1440//cell; c=g[:h*cell,:w*cell].reshape(h,cell,w,cell); sd=c.std((1,3)); still=sd<1.6
    best=(0,None); up=np.zeros(w,int)
    for y in range(h):
        up=np.where(still[y],up+1,0); st=[]
        for x in range(w+1):
            v=up[x] if x<w else 0; s=x
            while st and st[-1][1]>=v:
                a,b=st.pop(); s=a
                if b*(x-a)>best[0]: best=(b*(x-a),(a,y-b+1,x,y+1))
            st.append((s,v))
    return best[0]/(h*w), best[1] and tuple(round(100*v/d) for v,d in zip(best[1],(w,h,w,h))), still.mean()
if __name__=='__main__':
    for run in ('look-5','look-6','look-7','look-8','look-9','look-11'):
        f=next((p for p in (H/f'judged-{run}.json',H/f'judged-{run}-shop.json') if p.exists()),None)
        if not f: continue
        d=json.loads(f.read_text()); d=d.get('result',d)
        for t,rs in d.items():
            said={}
            for r in rs:
                for b in (r or {}).get('builds',[]):
                    l=b['label'].strip()[-1]; said.setdefault(l,[0,[],[]]); said[l][2].append(b['calm'])
                    hit=[x for x in b['faults'] if re.search(r'comput|desktop|wide|1440|-3',x) and re.search(r'empt|blank|bare|half|unused|white space|nothing|void',x)]
                    said[l][0]+=1; said[l][1]+= [hit[0]] if hit else []
            for l,(n,hits,calm) in sorted(said.items()):
                p=H/f'shots/{run}/{t}/{l}/desk-1.png'
                if p.exists():
                    a,box,s=blank(p); print(f'{run} {t:8}{l} blank {a:.2f} {str(box):20} still {s:.2f} | named empty by {len(hits)} of {n} | {hits[0][:130] if hits else ""}')
