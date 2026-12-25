"""minutes.py '<pattern>': where the minutes of finished builds went. For each record (main chat, maker, strangers): from, to, model time (from the last answer to the next message), waiting for calls; and the calls over 20 s."""
import json,glob,sys,datetime as D
def ts(x): return D.datetime.fromisoformat(x.replace('Z','+00:00'))
def f(t): return t.strftime('%H:%M:%S')
for d in sorted(glob.glob('TRIALS/looks/'+sys.argv[1])):
    ev=[]
    for l in open(d+'/chat.stream.jsonl',errors='replace'):
        try: ev.append(json.loads(l))
        except Exception: pass
    by={};names={}
    for x in ev:
        if x.get('type')=='system' and x.get('subtype')=='task_started': names[x.get('tool_use_id')]=str(x.get('description') or x.get('task_type'))[:40]
        if x.get('type') in('assistant','user') and x.get('timestamp'): by.setdefault(x.get('parent_tool_use_id') or 'main',[]).append(x)
    print(d.split('/')[-1])
    first=min(ts(v[0]['timestamp']) for v in by.values())
    for k,v in by.items():
        calls={};model=0;wait=0;longs=[];last=None;n=0;ids=set()
        prev=None
        for x in v:
            c=x['message'].get('content'); c=c if isinstance(c,list) else []
            t=ts(x['timestamp'])
            if x['type']=='assistant':
                if x['message'].get('id') not in ids: ids.add(x['message'].get('id'))
                if prev and prev[0]=='user': model+=(t-prev[1]).total_seconds()
                elif prev: model+=(t-prev[1]).total_seconds()
                for b in c:
                    if b.get('type')=='tool_use': calls[b['id']]=(t,b['name'],str((b.get('input') or {}).get('description') or b.get('input'))[:70])
            else:
                if prev: wait+=(t-prev[1]).total_seconds() if prev[0]=='assistant' else 0
                for b in c:
                    if b.get('type')=='tool_result' and b.get('tool_use_id') in calls:
                        a,name,i=calls[b['tool_use_id']]; s=(t-a).total_seconds()
                        if s>20: longs.append((s,f(a),name,i))
            prev=(x['type'],t)
        a,b=ts(v[0]['timestamp']),ts(v[-1]['timestamp'])
        print(f"  {names.get(k,k)[:34]:34} {f(a)} to {f(b)} = {(b-a).total_seconds()/60:5.1f} min | model {model/60:5.1f} | waiting {wait/60:4.1f} | rounds {len(ids)}")
        for s in longs: print(f"       {s[0]:5.0f} s  {s[1]} {s[2]}: {s[3]}")
