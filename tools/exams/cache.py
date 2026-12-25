"""cache.py <pattern>: per round of the maker, what was read from the cache and what was written to it; an expiry shows as a fall of what is read"""
import json,glob,sys
for d in sorted(glob.glob('TRIALS/'+('looks/' if '/' not in sys.argv[1] else '')+sys.argv[1])):
    seen={}; order=[]
    for l in open(d+'/chat.stream.jsonl'):
        try: x=json.loads(l)
        except Exception: continue
        if x.get('type')!='assistant': continue
        m=x.get('message') or {}; k=(x.get('parent_tool_use_id') or '',m.get('id')); u=m.get('usage') or {}
        if k not in seen: order.append(k)
        seen[k]=(x.get('timestamp','')[11:19],u.get('cache_read_input_tokens') or 0,u.get('cache_creation_input_tokens') or 0,u.get('input_tokens') or 0,(u.get('cache_creation') or {}))
    print('==',d.split('/')[-1][:40])
    sides={}
    for k in order: sides.setdefault(k[0],[]).append(seen[k])
    for s,v in sides.items():
        w=sum(a[2] for a in v); r=sum(a[1] for a in v); top=max(a[1]+a[2]+a[3] for a in v); lost=0; prev=0; where=[]
        for a in v:
            if a[1]<prev*0.7 and prev>8000: lost+=prev-a[1]; where.append(f'{a[0]} -{(prev-a[1])//1000}k')
            prev=a[1]+a[2]
        h=sum((a[4].get('ephemeral_1h_input_tokens') or 0) for a in v)
        print('   ','main  ' if not s else 'helper',len(v),'rounds, largest context',top//1000,'k; written',w//1000,'k (1 h:',h//1000,'k), read',r//1000,'k; written again because it was gone',lost//1000,'k',where)
