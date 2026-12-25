# outs.py <glob>: what the main chat wrote, call by call: minutes, kind, characters
import json,sys,re
from pathlib import Path
from datetime import datetime
R=Path('TRIALS/looks')
def T(s): return datetime.fromisoformat(s.replace('Z','+00:00')).timestamp()
full='-f' in sys.argv
for d in sorted(R.glob(sys.argv[1])):
    f=d/'chat.stream.jsonl'; t0=None; kinds={}; rows=[]
    for l in open(f):
        try:x=json.loads(l)
        except Exception: continue
        ts=x.get('timestamp') or x.get('written_at'); 
        if ts: t0=t0 or T(ts)
        if x.get('type')!='assistant' or x.get('parent_tool_use_id'): continue
        for b in x['message'].get('content') or []:
            if b.get('type')=='text': k='words'; n=len(b['text']); w=b['text'][:90]
            elif b.get('type')=='tool_use':
                i=b['input']; n=len(json.dumps(i,ensure_ascii=False)); w=(i.get('description') or i.get('file_path') or i.get('pattern') or '')[:90]; c=i.get('command') or ''
                k=b['name']
                if k=='Bash':
                    if re.search(r'bin/brain|\.brain/',c) and n<2500: k='brain'
                    elif re.search(r"cat > |<<\s*'?\w+",c) and n>900: k='code by heredoc'
                    else: k='bash'
                elif k in('Write','Edit','MultiEdit'): k='code' if not re.search(r'\.brain/|NEEDS|README',i.get('file_path','')) else 'records'
                elif k in('Agent','Task'): k='brief'
            else: continue
            kinds[k]=kinds.get(k,0)+n; rows.append(((T(ts)-t0)/60 if ts else 0,k,n,w.replace('\n',' ')))
    print('==',d.name[:30],{k:round(v/1000) for k,v in sorted(kinds.items(),key=lambda a:-a[1])},'thousand characters, sum',round(sum(kinds.values())/1000))
    if full:
        for r in rows: print(f"   {r[0]:5.1f} {r[1]:16} {r[2]:6} {r[3]}")
