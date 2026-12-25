"""set3.py <run> <studio run>: the newest whole apps against the version before (look-1 "new") and Claude Code alone, under new letters"""
import json,random,shutil,sys
from pathlib import Path
H=Path(__file__).parent; run,studio=sys.argv[1:3]; T=(sys.argv[3] if len(sys.argv)>3 else 'pens,lights,kitchen').split(','); K=Path('TRIALS/keys')
old=json.loads((K/'looks-look-1.json').read_text())
rnd=random.Random(run+'11'); key=json.loads((K/f'looks-{run}.json').read_text()) if (K/f'looks-{run}.json').exists() else {}
for t in T:
    src={'newest':H/f'shots/{studio}-{t}'}
    for k,a in old.items():
        if k.startswith(t+'-'):
            l=k[-1]; what=a.split('-')[3]
            if what=='new': src['today']=H/f'shots/look-1/{t}/{l}'
            elif what=='none': src['without']=H/f'shots/look-1/{t}/{l}'
    names=list(src); rnd.shuffle(names); key[t]={}
    for l,n in zip('ABC',names):
        d=H/f'shots/{run}/{t}/{l}'; shutil.rmtree(d,ignore_errors=True); shutil.copytree(src[n],d); key[t][l]=n
(K/f'looks-{run}.json').write_text(json.dumps(key)); print('written', {t:len(v) for t,v in key.items()})
