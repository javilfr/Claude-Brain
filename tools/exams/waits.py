"""waits.py <pattern>: minutes in tools against minutes in which the model writes, for the maker (or the main chat where nobody helps)"""
import json,glob,sys,datetime as D
def T(s): return D.datetime.fromisoformat(s.replace('Z','+00:00')).timestamp()
for d in sorted(glob.glob('TRIALS/'+('looks/' if '/' not in sys.argv[1] else '')+sys.argv[1])):
    try: L=[json.loads(l) for l in open(d+'/chat.stream.jsonl') if l.strip().startswith('{')]
    except Exception as e: continue
    sides={}
    for x in L:
        if x.get('type') not in ('assistant','user'): continue
        s=x.get('parent_tool_use_id') or 'main'; ts=x.get('timestamp')
        if not ts: continue
        sides.setdefault(s,[]).append((T(ts),x))
    for s,ev in sides.items():
        if len(ev)<8: continue
        use={}; tool=[]; 
        for t,x in ev:
            m=x.get('message'); m=m if isinstance(m,dict) else {}
            for b in (m.get('content') if isinstance(m.get('content'),list) else []):
                if b.get('type')=='tool_use': use[b['id']]=(t,b['name'],b['input'].get('description') or b['input'].get('command','')[:60] or b['input'].get('file_path',''))
                elif b.get('type')=='tool_result' and b.get('tool_use_id') in use:
                    a,n,w=use[b['tool_use_id']]; tool.append((a,t,n,w))
        # union of tool intervals
        iv=sorted((a,b) for a,b,_,_ in tool); tot=0; end=0
        for a,b in iv:
            if a>end: tot+=b-a; end=b
            elif b>end: tot+=b-end; end=b
        span=ev[-1][0]-ev[0][0]
        by={}
        for a,b,n,w in tool: by[n]=by.get(n,0)+b-a
        print(d.split('/')[-1][:34],'main' if s=='main' else 'helper',f'{span/60:5.1f} min; tools {tot/60:4.1f} min; writes {(span-tot)/60:4.1f} min |',', '.join(f'{n} {v/60:.1f}' for n,v in sorted(by.items(),key=lambda q:-q[1])[:4]))
        if len(sys.argv)>2:
            for a,b,n,w in sorted(tool,key=lambda q:q[0]-q[1])[:int(sys.argv[2])]: print(f'      {b-a:5.0f} s {n} {w[:110]}'.replace('\n',' '))
