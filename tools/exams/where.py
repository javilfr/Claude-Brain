# where.py <build folder names…>: money and minutes of a build by who spent them and on what (list price: input 4, output 20, cache read .2, 5-minute write 5, one-hour write 8 $ per million)
import json,sys,re,glob
from pathlib import Path
from datetime import datetime
R=Path('TRIALS/looks')
P=dict(i=4,o=20,r=.2,w5=5,w1=8)
def T(s): return datetime.fromisoformat(s.replace('Z','+00:00')).timestamp()
def one(d):
    seen={}; who={}; name={'main':'main'}; first={}; last={}; tools={}; imgs={}
    for line in open(d/'chat.stream.jsonl'):
        try: x=json.loads(line)
        except Exception: continue
        p=x.get('parent_tool_use_id') or 'main'; m=x.get('message') if isinstance(x.get('message'),dict) else {}
        ts=x.get('timestamp')
        if ts: first.setdefault(p,ts); last[p]=ts
        c=m.get('content')
        if isinstance(c,list):
            for b in c:
                if b.get('type')=='tool_use':
                    tools.setdefault(p,{}); tools[p][b['name']]=tools[p].get(b['name'],0)+1
                    if b['name'] in ('Agent','Task'): name[b['id']]=(b['input'].get('subagent_type') or 'general')+': '+(b['input'].get('description') or '')
                if b.get('type')=='tool_result' and isinstance(b.get('content'),list):
                    imgs[p]=imgs.get(p,0)+sum(1 for q in b['content'] if q.get('type')=='image')
        u=m.get('usage'); mid=m.get('id')
        if x.get('type')=='assistant' and u and mid:
            cc=u.get('cache_creation') or {}; w1=cc.get('ephemeral_1h_input_tokens',0); w5=cc.get('ephemeral_5m_input_tokens',0)
            if not cc: w5=u.get('cache_creation_input_tokens',0)
            seen[(p,mid)]=dict(i=u.get('input_tokens',0),o=u.get('output_tokens',0),r=u.get('cache_read_input_tokens',0),w5=w5,w1=w1)
    tot={}
    for (p,mid),u in seen.items():
        t=tot.setdefault(p,dict(n=0,i=0,o=0,r=0,w5=0,w1=0,peak=0)); t['n']+=1
        for k in u: t[k]+=u[k]
        t['peak']=max(t['peak'],u['i']+u['r']+u['w5']+u['w1'])
    return tot,name,first,last,tools,imgs
if __name__=='__main__':
    for n in sys.argv[1:]:
        d=next(R.glob(n)); tot,name,first,last,tools,imgs=one(d)
        allc=0; print('==',d.name)
        for p,t in sorted(tot.items(),key=lambda a:first.get(a[0],'')):
            c={k:t[k]*P[k]/1e6 for k in P}; s=sum(c.values()); allc+=s
            mins=(T(last[p])-T(first[p]))/60 if p in first else 0
            print(f"  ${s:6.2f} {mins:5.1f} min from {first.get(p,'')[11:16]} steps {t['n']:3} peak {t['peak']//1000:4}k out {t['o']//1000:4}k | out ${c['o']:.2f} read ${c['r']:.2f} write ${c['w5']+c['w1']:.2f} in ${c['i']:.2f} | img {imgs.get(p,0):3} | {name.get(p,p)[:60]}")
        print(f'  sum ${allc:.2f}')
