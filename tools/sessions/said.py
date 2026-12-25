import sys, json, re, importlib.util
spec=importlib.util.spec_from_file_location('ev','WORK/tools/ev.py'); ev=importlib.util.module_from_spec(spec); spec.loader.exec_module(ev)
rx=re.compile(sys.argv[1], re.I); width=int(sys.argv[2]) if len(sys.argv)>2 else 700
seen=set()
for r in sorted(ev.load(), key=lambda r:r[0]):
    t,k,sid,uid,inner=r
    if k!='user' or not isinstance(inner,dict) or inner.get('isSynthetic'): continue
    if inner.get('inbound_origin') and 'human' not in json.dumps(inner.get('inbound_origin')): continue
    c=(inner.get('message') or {}).get('content')
    texts=[c] if isinstance(c,str) else [b.get('text','') for b in c or [] if isinstance(b,dict) and b.get('type')=='text']
    for x in texts:
        if x.lstrip().startswith(('<','[SYSTEM','[Request','Another Claude','Base directory')): continue
        if len(x)>6000: continue
        if rx.search(x) and (sid,x) not in seen:
            seen.add((sid,x)); print(t[:19], sid[:8], '|', x[:width].replace('\n',' ⏎ ')); print()
