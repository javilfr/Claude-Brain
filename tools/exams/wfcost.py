"""wfcost.py <transcript dir>: what each helper of a workflow cost: rounds, start, tokens, price at list."""
import glob, json, os, sys
P={'opus':(4,20,.2,8,5),'haiku':(1,5,.1,2,1.25),'sonnet':(2,10,.2,4,2.5)}
tot=0
for f in sorted(glob.glob(sys.argv[1]+'/agent-*.jsonl'),key=os.path.getmtime):
    seen={}; first=None; q=''
    for l in open(f):
        try: x=json.loads(l)
        except Exception: continue
        m=x.get('message') or {}
        if x.get('type')=='user' and not q:
            c=m.get('content'); q=(c if isinstance(c,str) else ' '.join(b.get('text','') for b in c if isinstance(b,dict)))[:60]
        u=m.get('usage')
        if x.get('type')=='assistant' and u and m.get('id'): seen[m['id']]=(u,m.get('model',''),x.get('timestamp'))
    if not seen: continue
    k=next(iter(seen.values())); mod=k[1]; p=next((v for n,v in P.items() if n in mod),P['opus'])
    s=dict(i=0,o=0,r=0,w1=0,w5=0)
    for u,_,_ in seen.values():
        cc=u.get('cache_creation') or {}; w1=cc.get('ephemeral_1h_input_tokens',0); w5=cc.get('ephemeral_5m_input_tokens',0)
        if not (w1 or w5): w5=u.get('cache_creation_input_tokens',0)
        s['i']+=u.get('input_tokens',0); s['o']+=u.get('output_tokens',0); s['r']+=u.get('cache_read_input_tokens',0); s['w1']+=w1; s['w5']+=w5
    usd=(s['i']*p[0]+s['o']*p[1]+s['r']*p[2]+s['w1']*p[3]+s['w5']*p[4])/1e6; tot+=usd
    u=k[0]; start=u.get('input_tokens',0)+u.get('cache_read_input_tokens',0)+u.get('cache_creation_input_tokens',0)
    print(f"{os.path.basename(f)[6:16]} {mod[7:20]:13} rounds {len(seen):3} start {start:7} out {s['o']:6} read {s['r']:8} write {s['w5']+s['w1']:7} ${usd:.3f} | {q}")
print(f'together ${tot:.2f}')
