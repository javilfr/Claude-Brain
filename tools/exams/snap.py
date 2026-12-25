"""snap.py <pattern> <minutes>: keeps the app as it is each time the maker calls a stranger: <build>/state-1 (before the first), state-2 (before the second); costs nothing"""
import glob,json,shutil,sys,time
from pathlib import Path
end=time.time()+60*float(sys.argv[2]); at={}; n={}; seen={}
while time.time()<end:
    dirs=[Path(d) for d in glob.glob('TRIALS/looks/'+sys.argv[1])]
    for d in dirs:
        f=d/'chat.stream.jsonl'
        if not f.exists(): continue
        with open(f) as h:
            h.seek(at.get(d,0)); L=h.readlines()
            if L and not L[-1].endswith('\n'): L=L[:-1]
            at[d]=at.get(d,0)+sum(len(l.encode()) for l in L)
        for l in L:
            try: x=json.loads(l)
            except Exception: continue
            if x.get('type')=='result': seen[d]='end'
            if x.get('type')!='assistant' or not x.get('parent_tool_use_id'): continue
            m=x.get('message') or {}
            for b in m.get('content') or []:
                if b.get('type')=='tool_use' and b['name'] in ('Agent','Task') and b['id'] not in seen:
                    seen[b['id']]=1; n[d]=n.get(d,0)+1; to=d/f'state-{n[d]}'
                    src=[p for p in (d/'user').iterdir() if p.is_dir()] if (d/'user').is_dir() else []
                    to.mkdir(exist_ok=True)
                    for p in src: shutil.copytree(p,to/p.name,symlinks=True,ignore=shutil.ignore_patterns('.git','node_modules'),dirs_exist_ok=True)
                    print(time.strftime('%H:%M:%S'),d.name[:30],to.name,[p.name for p in src],flush=True)
    if dirs and all(seen.get(d)=='end' for d in dirs): break
    time.sleep(3)
