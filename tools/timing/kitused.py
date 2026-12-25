"""kitused.py '<pattern>': which of the kit's tools each chat ran itself, how often"""
import json,re,glob,sys
T=('proof.js','see.js','use.js','scene.py','leaf.js','page.js','photos.js','rivals.js')
for p in sorted(glob.glob('TRIALS/looks/'+sys.argv[1]+'/chat.stream.jsonl')):
    n={}
    for l in open(p):
        try: d=json.loads(l)
        except Exception: continue
        if not isinstance(d,dict) or d.get('parent_tool_use_id'): continue
        m=d.get('message'); c=m.get('content') if isinstance(m,dict) else None
        if not isinstance(c,list): continue
        for b in c:
            if isinstance(b,dict) and b.get('type')=='tool_use' and b['name']=='Bash':
                s=b['input'].get('command','')
                for t in T:
                    if t in s: n[t]=n.get(t,0)+1
    print(p.split('/')[-2][:40], n)
