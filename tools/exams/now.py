# now.py <glob>: where every running build stands: minutes, rounds, pictures opened, helpers, the last thing it did
import json,sys
from pathlib import Path
from datetime import datetime,timezone
R=Path('TRIALS/looks')
def T(s): return datetime.fromisoformat(s.replace('Z','+00:00')).timestamp()
for d in sorted(R.glob(sys.argv[1])):
    f=d/'chat.stream.jsonl'
    if not f.exists(): print(d.name,'no record'); continue
    t0=t1=None; ids=set(); img=0; ag=0; last=[]; done=None; wr=0; ed=0
    for l in open(f):
        try:x=json.loads(l)
        except Exception: continue
        ts=x.get('timestamp') or x.get('written_at')
        if ts: t0=t0 or ts; t1=ts
        if x.get('type')=='result': done=x
        m=x.get('message') if isinstance(x.get('message'),dict) else {}
        main=not x.get('parent_tool_use_id')
        if x.get('type')=='assistant' and m.get('id') and main: ids.add(m['id'])
        for b in (m.get('content') if isinstance(m.get('content'),list) else []):
            if b.get('type')=='tool_use' and main:
                i=b.get('input') or {}
                if b['name'] in('Agent','Task'): ag+=1
                if b['name']=='Write': wr+=len(i.get('content',''))
                if b['name']=='Edit': ed+=len(i.get('new_string',''))
                last.append((ts,b['name'],(i.get('description') or i.get('file_path') or i.get('command') or str(i))[:90].replace('\n',' ')))
            if b.get('type')=='text' and main: last.append((ts,'says',b['text'][:110].replace('\n',' ')))
            if b.get('type')=='tool_result' and isinstance(b.get('content'),list) and main:
                img+=sum(1 for q in b['content'] if q.get('type')=='image')
    now=datetime.now(timezone.utc).timestamp()
    end=T(t1) if done else now
    print(f"{d.name[8:32]:24} {'DONE' if done else 'runs'} {(end-T(t0))/60:5.1f} min rounds {len(ids):3} pics {img:3} helpers {ag} written {wr//1000}k edits {ed//1000}k {'$%.2f'%done['total_cost_usd'] if done else ''}")
    for a in last[-int(sys.argv[2]) if len(sys.argv)>2 else -2:]: print('      ',(a[0] or '')[11:19],a[1],a[2])
