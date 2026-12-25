"""readers.py <transcript dir>: found of the planted errors, price and minutes of each kind of helper."""
import glob, json, os, sys
D=sys.argv[1]; KEY=json.load(open('WORK/looks/planted.json'))
P={'opus':(4,20,.2,8,5),'haiku':(1,5,.1,2,1.25)}
rows={}; res={}
for l in open(D+'/journal.jsonl'):
    x=json.loads(l)
    if x.get('type')=='result': res[x.get('agentId') or x.get('agent_id') or x.get('key')]=x
KINDS=['default as inherited','named, high','named, medium','named, low','scout, haiku','one named reader for all, medium']
import re
for f in sorted(glob.glob(D+'/agent-*.jsonl')):
    a=os.path.basename(f)[6:-6]; m=json.load(open(f[:-6]+'.meta.json')); pre=json.load(open(f[:-6]+'.prefix.json'))['state'] if os.path.exists(f[:-6]+'.prefix.json') else {}
    seen={}; ts=[]; q=''; out=None
    for l in open(f):
        try: x=json.loads(l)
        except Exception: continue
        if x.get('timestamp'): ts.append(x['timestamp'])
        g=x.get('message') or {}
        if x.get('type')=='user' and not q:
            c=g.get('content'); q=c if isinstance(c,str) else ' '.join(b.get('text','') for b in c if isinstance(b,dict))
        if x.get('type')=='assistant':
            if g.get('usage') and g.get('id'): seen[g['id']]=(g['usage'],g.get('model',''))
            for b in g.get('content') or []:
                if b.get('type')=='tool_use' and b.get('name')=='StructuredOutput': out=b['input']
    usd=0; o=0; r=0; start=0
    for n,(u,mod) in enumerate(seen.values()):
        p=next((v for k,v in P.items() if k in mod),P['opus']); cc=u.get('cache_creation') or {}; w1=cc.get('ephemeral_1h_input_tokens',0); w5=cc.get('ephemeral_5m_input_tokens',0) or (0 if w1 else u.get('cache_creation_input_tokens',0))
        usd+=(u.get('input_tokens',0)*p[0]+u.get('output_tokens',0)*p[1]+u.get('cache_read_input_tokens',0)*p[2]+w1*p[3]+w5*p[4])/1e6; o+=u.get('output_tokens',0)
        if not n: start=u.get('input_tokens',0)+u.get('cache_read_input_tokens',0)+u.get('cache_creation_input_tokens',0)
    from datetime import datetime
    t=lambda s: datetime.fromisoformat(s.replace('Z','+00:00')).timestamp()
    apps=set(re.findall(r'archive/([\w-]+)',q)); found=[]; extra=[]
    for z in (out or {}).get('findings',[]):
        hit=[k['id'] for k in KEY if z['file'].endswith(k['file']) or k['file'].endswith(z['file'].split('archive/')[-1])]
        near=[k for k in KEY if (z['file'].endswith(k['file'])) and abs(k['line']-z['line'])<=14]
        # which of the planted ones near it: by the words
        txt=(z['says']+' '+z['against']).lower(); 
        W={'W1':'44','W2':'1986','W3':'24','C1':'retired','G1':'1863','G2':'141','L1':'85','L2':'twenty-five','B1':'eight','B2':'11','B3':'11','F1':'ten','F2':'monday','F3':'25 march','P1':'appendix','P2':'150','T1':'june','T2':'twentieth','O1':'fifteen','O2':'7'}
        n=[k['id'] for k in near if W[k['id']] in txt or (k['id'] in('G1',) and '1863' in txt) or (k['id']=='G2' and '141' in txt)]
        (found.extend(n) if n else extra.append(f"{z['file'].split('archive/')[-1]}:{z['line']} {z['says'][:90]} || {z['against'][:120]}"))
    label=m.get('label') or m.get('description') or m.get('name') or ''
    rows[a]=dict(label=label,agent=m.get('agentType') or m.get('subagent_type') or '',effort=pre.get('effortValue'),model=(list(seen.values())[0][1] if seen else ''),usd=usd,out=o,rounds=len(seen),start=start,sec=(t(ts[-1])-t(ts[0])) if ts else 0,apps=sorted(apps),found=sorted(set(found)),extra=extra,done=out is not None)
json.dump(rows,open('WORK/looks/readers-out.json','w'),indent=1)
from collections import defaultdict
G=defaultdict(list)
for a,r in rows.items(): G[(r['model'][7:],r['agent'],r['effort'],len(r['apps'])>5)].append(r)
for k,v in sorted(G.items(),key=lambda z:str(z)):
    f=sorted(set(sum((r['found'] for r in v),[])))
    print(k,'helpers',len(v),'done',sum(r['done'] for r in v),'| found',len(f),'of 20 | extra',sum(len(r['extra']) for r in v),'| $%.2f'%sum(r['usd'] for r in v),'| longest %.1f min'%(max(r['sec'] for r in v)/60),'| out',sum(r['out'] for r in v),'rounds',sum(r['rounds'] for r in v)); print('     missed:',[x['id'] for x in KEY if x['id'] not in f])
