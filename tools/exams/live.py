"""live.py <pattern>: what a running or finished build has cost so far, chat by chat, and where the money went."""
import glob, json, sys, os
R='TRIALS/looks/'
def read(f):
    seen={}; order=[]; desc=''
    for l in open(f, errors='replace'):
        try: j=json.loads(l)
        except Exception: continue
        m=j.get('message') or {}
        if not desc and j.get('type')=='user':
            c=m.get('content'); c=c if isinstance(c,str) else ' '.join(b.get('text','') for b in c or [] if isinstance(b,dict)); desc=c[:70].replace('\n',' ')
        if j.get('type')=='assistant' and m.get('usage'):
            if m['id'] not in seen: order.append(m['id'])
            seen[m['id']]=(j.get('timestamp') or '',m['usage'])
    return seen,order,desc
for d in sorted(glob.glob(R+sys.argv[1])):
    fs=glob.glob(d+'/home/.claude/projects/*/*.jsonl')+glob.glob(d+'/home/.claude/projects/*/*/subagents/*.jsonl')
    total=0; rows=[]
    for f in sorted(fs, key=os.path.getmtime):
        seen,order,desc=read(f)
        if not order: continue
        out=rd=new=again=0; prev=0; waits=0
        for k in order:
            t,u=seen[k]; cc=u.get('cache_creation') or {}
            w1=cc.get('ephemeral_1h_input_tokens',0); w5=cc.get('ephemeral_5m_input_tokens',0) if cc else u.get('cache_creation_input_tokens',0)
            r=u.get('cache_read_input_tokens',0); w=w1+w5; rate=8 if w1>w5 else 5
            out+=u.get('output_tokens',0)*20; rd+=r*.2
            if prev and r<prev*.6: a=min(w,prev-r); again+=a*rate; new+=(w-a)*rate; waits+=1
            else: new+=w*rate
            new+=u.get('input_tokens',0)*4; prev=r+w
        s=(out+rd+new+again)/1e6; total+=s
        rows.append(f"  ${s:5.2f}  written {out/1e6:4.2f}  read again {rd/1e6:4.2f}  anew after waiting {again/1e6:4.2f} ({waits}x)  new {new/1e6:4.2f}  {len(order):3d} rounds  {seen[order[0]][0][11:16]}-{seen[order[-1]][0][11:16]}  {'main' if '/subagents/' not in f else ''} {desc}")
    print(os.path.basename(d), f'${total:.2f}'); print('\n'.join(rows))
