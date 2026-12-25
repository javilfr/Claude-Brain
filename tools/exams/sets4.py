"""sets4.py <run> <task> <name>=<folder below shots2> ...: the same builds three times under letters of their own, one set for each reader (run-r1, -r2, -r3), each build once under each letter."""
import subprocess,sys,json
from pathlib import Path
H=Path(__file__).parent; run,t=sys.argv[1:3]; src=[a.split('=') for a in sys.argv[3:]]; K=Path('TRIALS/keys')
import shutil
for r in (1,2,3):
    k={ 'ABCD'[:len(src)][(i+r-1)%len(src)]:n for i,(n,_) in enumerate(src)}; o=H/'judge'/f'{run}-r{r}'; o.mkdir(parents=True,exist_ok=True)
    if r==1:
        subprocess.run(['python3','set2.py',f'{run}-r1',t,*[f'{a}={b}' for a,b in src]],cwd=H,check=True)
        key=json.loads((K/f'looks-{run}-r1.json').read_text())[t]; first={n:l for l,n in key.items()}
        for f in o.glob(f'{t}-*.jpg'): f.rename(f.with_name('was-'+f.name))
    for l,n in k.items():
        for i in range(1,6):
            f=H/'judge'/f'{run}-r1'/f'was-{t}-{first[n]}-{i}.jpg'
            if f.exists(): shutil.copyfile(f,o/f'{t}-{l}-{i}.jpg')
    kf=K/f'looks-{run}-r{r}.json'; d=json.loads(kf.read_text()) if kf.exists() else {}; d[t]=k; kf.write_text(json.dumps(d)); print(run,r,k,sorted(x.name for x in o.glob(f'{t}-*'))[:15])
for f in (H/'judge'/f'{run}-r1').glob('was-*'): f.unlink()
