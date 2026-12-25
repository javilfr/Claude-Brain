# phases.py '<pattern>': cost of every helper between its hand-backs, with thinking tokens against written ones
import glob,json,sys,datetime as D
P=dict(i=4,o=20,r=.2,w5=5,w1=8)
def T(s): return D.datetime.fromisoformat(s.replace('Z','+00:00')).timestamp()
for d in sorted(glob.glob('TRIALS/looks/'+sys.argv[1])):
    print('==',d.split('/')[-1])
    fs=glob.glob(d+'/home/.claude/projects/*/*.jsonl')+glob.glob(d+'/home/.claude/projects/*/*/subagents/*.jsonl'); recs={f:list(open(f,errors='replace')) for f in fs}
    if not fs:
        for l in open(d+'/chat.stream.jsonl',errors='replace'):
            try: j=json.loads(l)
            except Exception: continue
            recs.setdefault(j.get('parent_tool_use_id') or 'main',[]).append(l)
    t0=None
    for f,ls in recs.items():
        for l in ls:
            try: j=json.loads(l)
            except Exception: continue
            if 'timestamp' in j and j.get('type') in('user','assistant'): t0=min(t0 or 9e9,T(j['timestamp'])); break
    for f,ls in recs.items():
        seen={}; order=[]; name=''; marks=[]
        for l in ls:
            try: j=json.loads(l)
            except Exception: continue
            m=j.get('message') or {}; c=m.get('content')
            if j.get('type')=='user':
                if isinstance(c,str) or not any(isinstance(b,dict) and b.get('type')=='tool_result' for b in c or []):
                    txt=c if isinstance(c,str) else ' '.join(b.get('text','') for b in c or [] if isinstance(b,dict)); name=name or txt[:50].replace('\n',' '); marks.append((T(j['timestamp']),txt[:70].replace('\n',' ')))
            elif j.get('type')=='assistant' and m.get('usage'):
                k=m.get('id'); u=m['usage']; cc=u.get('cache_creation') or {}
                if k not in seen: order.append(k)
                w1=cc.get('ephemeral_1h_input_tokens',0); w5=cc.get('ephemeral_5m_input_tokens',u.get('cache_creation_input_tokens',0)-w1)
                vis=sum(len(json.dumps(b.get('input'))) if b.get('type')=='tool_use' else len(b.get('text','')) for b in c or [] if isinstance(b,dict))
                o=seen.get(k,[0]*7); seen[k]=[T(j['timestamp']),u.get('input_tokens',0),max(o[2],u.get('output_tokens',0)),u.get('cache_read_input_tokens',0),w5,w1,o[6]+vis]
        if len(order)<8: continue
        print(' ',name)
        rows=[seen[k] for k in order]; marks=marks or [(rows[0][0],'')]
        for i,(t,txt) in enumerate(marks):
            e=marks[i+1][0] if i+1<len(marks) else 9e12; r=[x for x in rows if t<=x[0]<e]
            if not r: continue
            usd=sum(x[1]*P['i']+x[2]*P['o']+x[3]*P['r']+x[4]*P['w5']+x[5]*P['w1'] for x in r)/1e6; out=sum(x[2] for x in r); vis=sum(x[6] for x in r)
            print(f"    {(t-t0)/60:5.1f}-{(r[-1][0]-t0)/60:5.1f} min  ${usd:5.2f}  rounds {len(r):3}  out {out/1000:5.1f}k  written {vis/1000:5.1f}k chars (~{vis/3.4/1000:4.1f}k tok)  {txt[:60]}")
