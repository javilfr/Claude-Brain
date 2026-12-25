"""timeline.py <pattern>: for each round of the maker (or the main chat, where it builds itself): seconds the model wrote, seconds in tools, characters written, what it was"""
import json,glob,sys,datetime as D
def T(s): return D.datetime.fromisoformat(s.replace('Z','+00:00')).timestamp()
for d in sorted(glob.glob('TRIALS/looks/'+sys.argv[1]) or glob.glob('TRIALS/part/'+sys.argv[1])):
    ev={}
    for l in open(d+'/chat.stream.jsonl'):
        try: x=json.loads(l)
        except Exception: continue
        if x.get('type') in('assistant','user') and x.get('timestamp'): ev.setdefault(x.get('parent_tool_use_id') or 'main',[]).append((T(x['timestamp']),x))
    side=max(ev,key=lambda s:len(ev[s])); L=ev[side]; t0=L[0][0]
    print('==',d.split('/')[-1][:40],'main' if side=='main' else 'maker')
    rounds=[]; cur=None; last=t0
    for t,x in L:
        m=x.get('message'); m=m if isinstance(m,dict) else {}
        if x['type']=='assistant':
            if cur is None or cur['id']!=m.get('id'):
                cur={'id':m.get('id'),'from':last,'to':t,'chars':0,'th':0,'what':[],'tool':0}; rounds.append(cur)
            cur['to']=t
            for b in m.get('content') or []:
                if b.get('type')=='tool_use':
                    n=len(json.dumps(b['input'],ensure_ascii=False)); cur['chars']+=n; cur['what'].append(f"{b['name']}[{n}]")
                elif b.get('type')=='text': cur['chars']+=len(b['text'])
        else:
            if cur: cur['tool']=t-cur['to']
            last=t
    W=sum(r['to']-r['from'] for r in rounds); K=sum(r['tool'] for r in rounds); C=sum(r['chars'] for r in rounds)
    print(f'   writes {W/60:.1f} min, tools {K/60:.1f} min, {C//1000}k chars, {C/max(W,1):.0f} chars a second')
    if len(sys.argv)>2:
        for r in rounds:
            g=r['to']-r['from']; print(f"   {(r['from']-t0)/60:5.1f} | writes {g:4.0f} s | {r['chars']/1000:5.1f}k chars | tools {r['tool']:4.0f} s | {' '.join(r['what'])[:130]}")
