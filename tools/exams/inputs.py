"""inputs.py <pattern>: what the maker's context is filled with besides its own writing: per round the added input tokens and what came in"""
import json,glob,sys
for d in sorted(glob.glob('TRIALS/looks/'+sys.argv[1])):
    order=[];U={};calls={};res={};who=None;name={}
    for l in open(d+'/chat.stream.jsonl'):
        try: x=json.loads(l)
        except Exception: continue
        p=x.get('parent_tool_use_id') or ''
        m=x.get('message') if isinstance(x.get('message'),dict) else {}
        if not p: continue
        if x.get('type')=='assistant':
            k=(p,m['id'])
            if k not in U: order.append(k); calls[k]=[]
            U[k]=m.get('usage') or {}
            for b in m['content']:
                if b.get('type')=='tool_use': calls[k].append(b['id']); name[b['id']]=(b['name'],b['input'])
        elif x.get('type')=='user':
            for b in (m.get('content') if isinstance(m.get('content'),list) else []):
                if b.get('type')=='tool_result':
                    c=b.get('content'); t=0;i=0
                    if isinstance(c,str): t=len(c)
                    elif isinstance(c,list):
                        for q in c:
                            if q.get('type')=='text': t+=len(q['text'])
                            elif q.get('type')=='image': i+=1
                    res[b['tool_use_id']]=(t,i)
    P={}
    for k in order: P.setdefault(k[0],[]).append(k)
    print('==',d.split('/')[-1][:40])
    for p,ks in P.items():
        if len(ks)<8: continue
        prev=None;tot=0;by={}
        for n,k in enumerate(ks):
            u=U[k]; ctx=(u.get('cache_read_input_tokens') or 0)+(u.get('cache_creation_input_tokens') or 0)+(u.get('input_tokens') or 0)
            if prev:
                pc,po,pk=prev; add=ctx-pc-po; what=[]
                T=I=0
                for c in calls[pk]:
                    t,i=res.get(c,(0,0)); T+=t;I+=i; nm=name[c][0]; by.setdefault(nm,[0,0,0]); by[nm][0]+=1; by[nm][1]+=t; by[nm][2]+=i
                print(f'  {n:2} ctx {ctx/1e3:5.0f}k  added {add/1e3:5.1f}k (text {T/1e3:5.1f}k ch, {I} img) out {po/1e3:5.1f}k', ', '.join(f"{name[c][0]}:{str(name[c][1].get('description') or name[c][1].get('file_path','').split('/')[-1] or '')[:34]}" for c in calls[pk])[:150])
            else: print(f'   0 ctx {ctx/1e3:5.0f}k start')
            prev=(ctx,u.get('output_tokens') or 0,k)
        print('  ',by)
