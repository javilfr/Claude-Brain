"""costs.py <glob of chat streams>: where the money of a chat went, per kind of token and per phase"""
import glob,json,sys
for f in sorted(glob.glob(sys.argv[1])):
    u={'in':0,'write':0,'read':0,'out':0}; seen={}; res={}; steps=0
    for l in open(f):
        try: e=json.loads(l)
        except Exception: continue
        if e.get('type')=='assistant' and e.get('message',{}).get('usage'):
            m=e['message']; seen[m['id']]=(m['usage'],e.get('parent_tool_use_id'))
        if e.get('type')=='result': res=e
    a={'main':dict(u),'helper':dict(u)}; peak=0; n={'main':0,'helper':0}
    for x,par in seen.values():
        k='helper' if par else 'main'; n[k]+=1; w=x.get('cache_creation_input_tokens',0); r=x.get('cache_read_input_tokens',0)
        a[k]['in']+=x.get('input_tokens',0); a[k]['write']+=w; a[k]['read']+=r; a[k]['out']+=x.get('output_tokens',0)
        if k=='main': peak=max(peak,w+r+x.get('input_tokens',0))
    mu=(res.get('modelUsage') or {}); tot={k:(v.get('inputTokens'),v.get('cacheCreationInputTokens'),v.get('cacheReadInputTokens'),v.get('outputTokens'),round(v.get('costUSD',0),2)) for k,v in mu.items()}
    print(f.split('/')[-2][:44],'| $',round(res.get('total_cost_usd') or 0,2),'| replies',n,'| largest context',peak//1000,'k |',tot)
