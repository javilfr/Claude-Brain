"""lead_rounds.py <pattern>: the lead of a build, round by round: price at one-hour cache prices, tokens, what"""
import glob, json, os, sys
R='TRIALS/looks/'
for d in sorted(glob.glob(R+sys.argv[1])):
    fs=[f for f in glob.glob(d+'/home/.claude/projects/*/*.jsonl')]
    if not fs: fs=[d+'/chat.stream.jsonl']
    f=max(fs,key=os.path.getsize); seen={}; order=[]; vis={}; what={}
    for l in open(f,errors='replace'):
        try: j=json.loads(l)
        except Exception: continue
        if j.get('parent_tool_use_id') or j.get('isSidechain'): continue
        m=j.get('message') or {}
        if j.get('type')=='assistant' and m.get('usage'):
            k=m['id']
            if k not in seen: order.append(k)
            seen[k]=(j.get('timestamp') or '',m['usage'])
            for b in m.get('content') or []:
                if b.get('type')=='tool_use': s=json.dumps(b['input'],ensure_ascii=False); vis[k]=vis.get(k,0)+len(s); what.setdefault(k,[]).append(b['name']+': '+str(b['input'].get('description') or b['input'].get('file_path') or b['input'].get('query') or '')[:80])
                elif b.get('type')=='text': vis[k]=vis.get(k,0)+len(b['text']); what.setdefault(k,[]).append('says')
    tot=[0]*4; print('==',os.path.basename(d))
    for k in order:
        t,u=seen[k]; c=u.get('cache_creation') or {}; w5=c.get('ephemeral_5m_input_tokens',0); w=u.get('cache_creation_input_tokens',0); w1=w-w5; r=u.get('cache_read_input_tokens',0); o=u.get('output_tokens',0)
        a=(o*20/1e6, (w1*8+w5*5)/1e6, r*.2/1e6); tot[0]+=a[0]; tot[1]+=a[1]; tot[2]+=a[2]
        print(f"{t[11:19]} ${sum(a):5.2f} out {o:6d} seen {vis.get(k,0):6d} new {w:6d} ctx {(r+w)//1000:4d}k {' + '.join(what.get(k,['-']))[:170]}")
    print('written %.2f new %.2f again %.2f'%tuple(tot[:3]))
