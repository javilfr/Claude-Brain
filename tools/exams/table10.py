"""table10.py <run> <saved result.json> ...: marks per task and arm, for any arms (keys TRIALS/keys/looks-<run>-r<reader>.json)"""
import json,sys
from pathlib import Path
from statistics import mean
run=sys.argv[1]; R=[]
for f in sys.argv[2:]: R+=json.load(open(f))
K={r:json.loads(Path(f'TRIALS/keys/looks-{run}-r{r}.json').read_text()) for r in (1,2,3)}
arms=[]; T={}; X={}
for x in R:
    if not x or not x.get('r'): continue
    k=K[x['reader']][x['t']]
    for b in x['r']['builds']:
        a=k[b['label']]; arms+= [a] if a not in arms else []
        T.setdefault(x['t'],{}).setdefault(a,[]).append(b['overall'])
        for q,v in b.items():
            if isinstance(v,(int,float)): X.setdefault(q,{}).setdefault(a,[]).append(v)
    T[x['t']].setdefault('order',[]).append('>'.join(k[l][:3] for l in x['r']['ranking']))
arms=[a for a in ('lean','low','newest','today','without') if a in arms]+[a for a in arms if a not in ('lean','low','newest','today','without')]
print(f"{'':10}"+''.join(f'{a:24}' for a in arms))
for t,v in T.items(): print(f'{t:10}'+''.join(f"{(('%.2f  '%mean(v[a]))+'/'.join('%.1f'%z for z in v[a])) if a in v else '-':24}" for a in arms)+'  '.join(v.get('order',[])))
for q in X: print(f'{q[:21]:22}'+''.join(f"{('%.2f'%mean(X[q][a])) if a in X[q] else '-':10}" for a in arms))
