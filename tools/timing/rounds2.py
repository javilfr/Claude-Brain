"""rounds2.py <pattern> [nth helper by start]: round by round: minute, price, tokens written, visible characters, new input, what"""
import glob, json, sys, os
R='TRIALS/looks/'
for d in sorted(glob.glob(R+sys.argv[1])):
    fs=glob.glob(d+'/home/.claude/projects/*/*/subagents/*.jsonl'); L=[]
    for f in fs:
        seen={}; order=[]; vis={}; what={}; res={}; first=''; desc=''
        for l in open(f, errors='replace'):
            try: j=json.loads(l)
            except Exception: continue
            m=j.get('message') or {}
            if not desc and j.get('type')=='user': c=m.get('content'); desc=(c if isinstance(c,str) else ' '.join(b.get('text','') for b in c or [] if isinstance(b,dict)))[:60].replace('\n',' ')
            if j.get('type')=='assistant' and m.get('usage'):
                k=m['id']
                if k not in seen: order.append(k)
                seen[k]=(j.get('timestamp') or '',m['usage'])
                for b in m.get('content') or []:
                    if b.get('type')=='tool_use': s=json.dumps(b['input'],ensure_ascii=False); vis[k]=vis.get(k,0)+len(s); what.setdefault(k,[]).append(b['name']+': '+str(b['input'].get('description') or b['input'].get('file_path') or b['input'].get('query') or '')[:80])
                    elif b.get('type')=='text': vis[k]=vis.get(k,0)+len(b['text']); what.setdefault(k,[]).append('says')
        if order: L.append((seen[order[0]][0],f,seen,order,vis,what,desc))
    L.sort(); pick=[L[int(sys.argv[2])]] if len(sys.argv)>2 else L
    for t0,f,seen,order,vis,what,desc in pick:
        print('==',os.path.basename(d),t0[11:19],desc)
        for k in order:
            t,u=seen[k]; w=u.get('cache_creation_input_tokens',0); r=u.get('cache_read_input_tokens',0); o=u.get('output_tokens',0)
            print(f"{t[11:19]}  ${(o*20+w*5+r*.2)/1e6:5.2f}  out {o:6d}  seen {vis.get(k,0):6d} ch  new {w:6d}  ctx {(r+w)//1000:4d}k  {' + '.join(what.get(k,['-']))[:150]}")
