import json,collections
O='SESSION'
j=json.load(open(O)); R=j if isinstance(j,list) else j['result']
json.dump(R,open('WORK/foren/audit2.json','w'))
print(len(R),[ (x['part'],list(x.keys())) for x in R][:2])
tot=collections.Counter(); adds=collections.Counter()
for x in R:
    c=collections.Counter()
    for row in x['r']['rows']:
        f=row.split('|'); 
        if len(f)<5: print('odd',row[:100]); continue
        c[f[3].strip()]+=1
        for a in f[1].split(','): adds[a.strip()]+=1
    tot.update(c); print(x['part'],dict(c),'contradictions',len(x['r']['contradictions']),'doubled',len(x['r']['doubled']),'missing',len(x['r']['missing']))
print(tot); print(adds)
v=[x for x in R if x.get('v')]
print(json.dumps((R[0].get('v') or R[0].get('verdicts') or {}))[:700])
