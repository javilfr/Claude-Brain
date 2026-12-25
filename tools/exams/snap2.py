"""snap2.py <pattern> <minutes>: keeps the app as it is each time the main chat brings a stranger (relay): <build>/state-1 (before the first), state-2 (before the second)"""
import glob,json,shutil,sys,time
from pathlib import Path
end=time.time()+60*float(sys.argv[2]); at={}; n={}; seen={}
while time.time()<end:
    dirs=[Path(d) for d in glob.glob('TRIALS/looks/'+sys.argv[1])]
    for d in dirs:
        f=d/'chat.stream.jsonl'
        if not f.exists() or seen.get(d)=='end': continue
        with open(f,'rb') as h:
            h.seek(at.get(d,0)); data=h.read(); cut=data.rfind(b'\n')+1; at[d]=at.get(d,0)+cut; L=data[:cut].decode('utf-8','replace').splitlines()
        for l in L:
            try: x=json.loads(l)
            except Exception: continue
            if x.get('type')=='result' and not (d/'user').exists(): seen[d]='end'
            if x.get('type')!='assistant' or x.get('parent_tool_use_id'): continue
            for b in (x.get('message') or {}).get('content') or []:
                if b.get('type')=='tool_use' and b['name'] in ('Agent','Task') and (b['input'] or {}).get('subagent_type')=='eye' and b['id'] not in seen:
                    seen[b['id']]=1; n[d]=n.get(d,0)+1; to=d/f'state-{n[d]}'
                    if to.exists(): continue
                    src=[p for p in (d/'user').iterdir() if p.is_dir() and p.name!='Claude-Brain'] if (d/'user').is_dir() else []
                    to.mkdir(exist_ok=True)
                    for p in src: shutil.copytree(p,to/p.name,symlinks=True,ignore=shutil.ignore_patterns('.git','node_modules'),dirs_exist_ok=True)
                    print(time.strftime('%H:%M:%S'),d.name[:30],to.name,[p.name for p in src],flush=True)
    time.sleep(3)
