# split.py: every exam build: money by kind (output, reads, writes) and by whom (main chat, helpers); minutes
import json,sys
from pathlib import Path
from datetime import datetime
R=Path('TRIALS/looks')
def T(s): return datetime.fromisoformat(s.replace('Z','+00:00')).timestamp()
rows=[]
for d in sorted(R.glob(sys.argv[1] if len(sys.argv)>1 else 'exam-8-*')):
    f=d/'chat.stream.jsonl'
    if not f.exists(): continue
    res=[];t0=t1=None;steps=0;ids=set();hs=0;hids=set();imgs=0;himgs=0;ag=0
    for l in open(f):
        try:x=json.loads(l)
        except Exception: continue
        ts=x.get('timestamp') or x.get('written_at')
        if ts: t0=t0 or ts; t1=ts
        if x.get('type')=='result': res.append(x)
        m=x.get('message') if isinstance(x.get('message'),dict) else {}
        if x.get('type')=='assistant' and m.get('id'):
            (hids if x.get('parent_tool_use_id') else ids).add(m['id'])
        for b in (m.get('content') if isinstance(m.get('content'),list) else []):
            if b.get('type')=='tool_use' and b['name'] in('Agent','Task') and not x.get('parent_tool_use_id'): ag+=1
            if b.get('type')=='tool_result' and isinstance(b.get('content'),list):
                n=sum(1 for q in b['content'] if q.get('type')=='image')
                if x.get('parent_tool_use_id'): himgs+=n
                else: imgs+=n
    if not res: continue
    mu=[(k,v) for k,v in (res[-1].get('modelUsage') or {}).items() if 'opus' in k]
    u=mu[0][1]; M=dict(o=0,r=0,w1=0,w5=0,th=0)
    for r in res:
        q=r['usage']; cc=q.get('cache_creation') or {}
        M['o']+=q['output_tokens']; M['r']+=q['cache_read_input_tokens']; M['w1']+=cc.get('ephemeral_1h_input_tokens',0); M['w5']+=cc.get('ephemeral_5m_input_tokens',0); M['th']+=(q.get('output_tokens_details') or {}).get('thinking_tokens',0)
    A=dict(o=u['outputTokens'],r=u['cacheReadInputTokens'],w1=u.get('cacheCreationEphemeral1hInputTokens',0),w5=u.get('cacheCreationEphemeral5mInputTokens',0),th=u.get('thinkingTokens',0))
    c=lambda a:(a['o']*20+a['r']*.2+a['w1']*8+a['w5']*5)/1e6
    H={k:A[k]-M[k] for k in A}
    print(f"{d.name[:28]:28} ${res[-1]['total_cost_usd']:6.2f} {(T(t1)-T(t0))/60:5.0f} min | main ${c(M):5.2f}: out {M['o']/1e3:4.0f}k(th {M['th']/1e3:3.0f}k) read ${M['r']*.2/1e6:4.2f} write ${(M['w1']*8+M['w5']*5)/1e6:4.2f} steps {len(ids):3} img {imgs:3} | helpers {ag} ${c(H):5.2f}: out {H['o']/1e3:4.0f}k read ${H['r']*.2/1e6:4.2f} write ${(H['w1']*8+H['w5']*5)/1e6:4.2f} steps {len(hids):3} img {himgs}")
