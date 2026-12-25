# timeuse.py '<pattern>': for each helper and the lead: minutes thinking/writing, minutes in tools (by kind), rounds, characters written
import glob,json,sys,datetime as D,collections
def T(s): return D.datetime.fromisoformat(s.replace('Z','+00:00')).timestamp()
for d in sorted(glob.glob('TRIALS/looks/'+sys.argv[1])):
    print('==',d.split('/')[-1])
    recs={}
    fs=glob.glob(d+'/home/.claude/projects/*/*.jsonl')+glob.glob(d+'/home/.claude/projects/*/*/subagents/*.jsonl')
    if fs:
        for f in fs: recs[f]=[l for l in open(f,errors='replace')]
    else:
        for l in open(d+'/chat.stream.jsonl',errors='replace'):
            try: j=json.loads(l)
            except Exception: continue
            recs.setdefault(j.get('parent_tool_use_id') or 'main',[]).append(l)
    for f,ls in recs.items():
        ev=[]; name=''
        for l in ls:
            try: j=json.loads(l)
            except Exception: continue
            if j.get('type') not in('user','assistant') or 'timestamp' not in j: continue
            c=(j.get('message') or {}).get('content')
            if j['type']=='user':
                if isinstance(c,str) or not any(isinstance(b,dict) and b.get('type')=='tool_result' for b in c or []):
                    txt=c if isinstance(c,str) else ' '.join(b.get('text','') for b in c or [] if isinstance(b,dict)); name=name or txt[:60].replace('\n',' '); ev.append((T(j['timestamp']),'msg',None))
                else: ev.append((T(j['timestamp']),'result',None))
            else:
                t=[b for b in c or [] if b.get('type')=='tool_use']; ev.append((T(j['timestamp']),'tool' if t else 'say',[(b['name'],str(b['input'])[:90]) for b in t]))
        if len(ev)<6: continue
        think=tool=away=0; kinds=collections.Counter(); prev=None; last=None
        for t,k,x in ev:
            if prev is not None:
                g=t-prev
                if k in('tool','say'): think+=g
                elif k=='result': tool+=g; kinds[last or '?']+=g
                elif k=='msg': away+=g
            if k=='tool': last=x[0][0]+' '+(('python' if 'python' in x[0][1] or 'make' in x[0][1] else 'node' if 'node' in x[0][1] else '') if x[0][0]=='Bash' else '')
            prev=t
        print(f"{name[:46]:46} total {(ev[-1][0]-ev[0][0])/60:5.1f}  writes {think/60:5.1f}  tools {tool/60:5.1f}  asleep {away/60:5.1f}  rounds {sum(k=='tool' for _,k,_ in ev):3}", '; '.join(f'{a} {b/60:.1f}' for a,b in kinds.most_common(3)))
