"""slow.py <box prefix> [n]: the steps of the main chat with the longest time to the next one: writing (thinking and typing) and running (the tool)"""
import json,sys,glob
from datetime import datetime
T=lambda s:datetime.fromisoformat(s.replace('Z','+00:00')).timestamp()
pre=sys.argv[1]; n=int(sys.argv[2]) if len(sys.argv)>2 else 25
f=sorted(glob.glob(f'TRIALS/looks/{pre}*/chat.stream.jsonl'))[-1]; ev=[]; first=None
for l in open(f):
    try: d=json.loads(l)
    except ValueError: continue
    if not d.get('parent_tool_use_id'): continue
    t=d.get('timestamp')
    if not t or d.get('type') not in ('assistant','user'): continue
    first=first or T(t); m=d.get('message') or {}; c=m.get('content')
    if not isinstance(c,list): continue
    for x in c:
        if not isinstance(x,dict): continue
        if x.get('type')=='tool_use': ev.append((T(t)-first,'use',x['name'],json.dumps(x['input'])))
        elif x.get('type')=='tool_result': ev.append((T(t)-first,'res','',''))
        elif x.get('type')=='text': ev.append((T(t)-first,'txt','',x['text']))
W=[];R=[]; last=0
for i,(t,k,name,s) in enumerate(ev):
    if k=='use': W.append((t-last,t,name,s))
    if k=='res' and i and ev[i-1][1]=='use': R.append((t-ev[i-1][0],t,ev[i-1][2],ev[i-1][3]))
    last=t
print('writing',round(sum(w[0] for w in W)/60,1),'min; running',round(sum(r[0] for r in R)/60,1),'min; steps',len(W))
print('-- longest writing'); [print(f"{t/60:5.1f} min  {d:4.0f} s  {len(s)//1000:3}k  {name} {s[:170]}") for d,t,name,s in sorted(W,reverse=True)[:n]]
print('-- longest running'); [print(f"{t/60:5.1f} min  {d:4.0f} s  {name} {s[:170]}") for d,t,name,s in sorted(R,reverse=True)[:n//2]]
