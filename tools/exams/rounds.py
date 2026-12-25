"""rounds.py <record.jsonl> [chars]: every round of one chat: minute, words written, of them what one sees (program or text), how long the tool ran, what it did."""
import json, sys, datetime as D
f=sys.argv[1]; n=int(sys.argv[2]) if len(sys.argv)>2 else 110
T=lambda s: D.datetime.fromisoformat(s.replace('Z','+00:00')).timestamp()
rows=[]; at={}; t0=None; res={}
for l in open(f, errors='replace'):
    try: j=json.loads(l)
    except Exception: continue
    ts=j.get('timestamp'); m=j.get('message') or {}
    if ts and t0 is None: t0=T(ts)
    if j.get('type')=='assistant':
        i=m['id']
        if i not in at: at[i]=len(rows); rows.append(dict(t=T(ts),out=0,seen=0,what=[],ids=[]))
        r=rows[at[i]]; r['out']=max(r['out'],(m.get('usage') or {}).get('output_tokens',0)); r['end']=T(ts)
        for b in m.get('content') or []:
            if b.get('type')=='text': r['seen']+=len(b['text']); r['what'].append('says '+b['text'][:n].replace('\n',' '))
            if b.get('type')=='tool_use':
                s=json.dumps(b['input'],ensure_ascii=False); r['seen']+=len(s); r['ids'].append(b['id'])
                x=b['input']; r['what'].append(b['name']+' '+(x.get('description') or x.get('file_path') or x.get('url') or s)[:n].replace('\n',' '))
    elif j.get('type')=='user':
        for b in (m.get('content') if isinstance(m.get('content'),list) else []):
            if b.get('type')=='tool_result':
                imgs=sum(1 for q in b['content'] if q.get('type')=='image') if isinstance(b.get('content'),list) else 0
                res[b['tool_use_id']]=(T(ts),imgs)
S=0
for k,r in enumerate(rows):
    d=max((res[i][0] for i in r['ids'] if i in res), default=r['end'])-r['end']; im=sum(res[i][1] for i in r['ids'] if i in res)
    S+=r['out']
    print(f"{(r['t']-t0)/60:5.1f} {r['out']:6d} seen {r['seen']//4:5d} tool {d:5.0f}s {'img%d'%im if im else '    '} {' | '.join(r['what'])[:n*2]}")
print('written', S, 'seen', sum(r['seen'] for r in rows)//4, 'rounds', len(rows))
