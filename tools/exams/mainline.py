"""mainline.py <pattern>: the main chat's rounds: seconds it wrote, seconds in tools, what it did"""
import json,glob,sys,datetime as D
def T(s): return D.datetime.fromisoformat(s.replace('Z','+00:00')).timestamp()
for d in sorted(glob.glob('TRIALS/looks/'+sys.argv[1])):
    ev=[];first=None
    for l in open(d+'/chat.stream.jsonl'):
        try:x=json.loads(l)
        except Exception: continue
        t=x.get('timestamp')
        if t and not first: first=T(t)
        if x.get('parent_tool_use_id') or x.get('type') not in('assistant','user') or not t: continue
        m=x.get('message') or {}
        for b in (m.get('content') if isinstance(m.get('content'),list) else []):
            if b.get('type')=='tool_use': ev.append((T(t)-first,'call',b['name'],json.dumps(b['input'])[:150]))
            elif b.get('type')=='tool_result':
                c=b.get('content'); c=c if isinstance(c,str) else ' '.join(q.get('text','[img]') for q in c)
                ev.append((T(t)-first,'got','',c[:110].replace('\n',' ')))
            elif b.get('type')=='text': ev.append((T(t)-first,'says','',b['text'][:110].replace('\n',' ')))
    print('==',d.split('/')[-1][:30])
    p=0
    for e in ev: print(f'  {e[0]/60:5.1f} (+{e[0]-p:4.0f}s) {e[1]:5}{e[2]:8} {e[3]}'); p=e[0]
