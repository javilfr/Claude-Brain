"""longest.py <pattern> <n>: the slowest tool calls of the maker with their whole command (first 700 characters)"""
import json,glob,sys,datetime as D
def T(s): return D.datetime.fromisoformat(s.replace('Z','+00:00')).timestamp()
for d in sorted(glob.glob('TRIALS/'+('looks/' if '/' not in sys.argv[1] else '')+sys.argv[1])):
    L=[json.loads(l) for l in open(d+'/chat.stream.jsonl') if l.strip().startswith('{')]; use={}; out=[]
    for x in L:
        if x.get('type') not in ('assistant','user'): continue
        ts=x.get('timestamp'); m=x.get('message'); m=m if isinstance(m,dict) else {}
        for b in (m.get('content') if isinstance(m.get('content'),list) else []):
            if b.get('type')=='tool_use': use[b['id']]=(T(ts),b['name'],b['input'])
            elif b.get('type')=='tool_result' and b.get('tool_use_id') in use:
                a,n,i=use[b['tool_use_id']]
                if n=='Bash': out.append((T(ts)-a,ts[11:19],i.get('command','')))
    print('==',d.split('/')[-1]); print('   Bash calls',len(out),'sum',round(sum(o[0] for o in out)/60,1),'min')
    for s,ts,c in sorted(out,reverse=True)[:int(sys.argv[2])]:
        c=c.replace(d,'$D'); print(f'-- {s:.0f} s, ended {ts}, {len(c)} chars: …{c[-620:]}')
