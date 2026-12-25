"""when.py <build prefix> ...: a build's time line out of its stream: how long the model wrote and thought, how long tools ran, and the longest single steps."""
import json,sys,glob,os
from datetime import datetime
B='TRIALS/looks/'
T=lambda s:datetime.fromisoformat(s.replace('Z','+00:00'))
for pre in sys.argv[1:]:
    for D in sorted(glob.glob(B+pre+'*')):
        prev=None; write=wait=0; names={}; out=[]; think=0; tt=0; t0=None; sub=0
        for l in open(D+'/chat.stream.jsonl'):
            try: d=json.loads(l)
            except: continue
            if d.get('subtype')=='thinking_tokens' and not d.get('parent_tool_use_id'): tt+=d.get('estimated_tokens_delta') or 0
            if d.get('type') not in ('assistant','user') or not d.get('timestamp'): continue
            if d.get('parent_tool_use_id'): sub+=1; continue
            t=T(d['timestamp']); t0=t0 or t; prev=prev or t; dt=(t-prev).total_seconds(); prev=max(prev,t); c=d['message'].get('content',[]); at=(t-t0).total_seconds()/60
            if d['type']=='assistant':
                write+=dt; think+=(d.get('thinking_duration_ms') or 0)/1000
                for x in c if isinstance(c,list) else []:
                    if x.get('type')=='tool_use': names[x['id']]=(x['name'],json.dumps(x['input'])[:110])
                out.append((dt,'W',at,' '.join((x.get('type')+':'+(x.get('name','')+' '+json.dumps(x.get('input',''))[:100]+f" ({len(json.dumps(x.get('input','')))} chars)" if x.get('type')=='tool_use' else (x.get('text') or x.get('thinking') or '')[:80])) for x in c if isinstance(x,dict))))
            else:
                wait+=dt
                for x in c if isinstance(c,list) else []:
                    if isinstance(x,dict) and x.get('type')=='tool_result' and x.get('tool_use_id') in names: n=names[x['tool_use_id']]; out.append((dt,'T',at,n[0]+' '+n[1]))
        print('==',os.path.basename(D),'%.1f min; the model %.1f (thinking %.1f, about %dk tokens), tools %.1f; lines of helpers %d'%(at,write/60,think/60,tt//1000,wait/60,sub))
        for o in sorted(out,key=lambda o:-o[0])[:12]: print('  %4.0fs %s at %4.1f  %s'%(o[0],o[1],o[2],o[3][:170].replace('\n',' ')))
