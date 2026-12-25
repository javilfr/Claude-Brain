"""now2.py <glob> [n]: builds with helpers: calls of the main chat and of each helper (type, minutes, rounds, pictures, last words), from the stream"""
import json,sys,glob
import datetime as dt
p=lambda s: dt.datetime.fromisoformat(s.replace('Z','+00:00'))
for d in sorted(glob.glob('TRIALS/looks/'+sys.argv[1])):
    L=[]
    for f in ('chat.part1.jsonl','chat.stream.jsonl'):
        try: L+=[json.loads(l) for l in open(d+'/'+f) if l.startswith('{')]
        except (FileNotFoundError,ValueError): pass
    A={None:dict(n='main',ids=set(),pics=0,first=None,last=None,say='',w=0)}; res=None
    for x in L:
        k=x.get('parent_tool_use_id'); m=x.get('message'); m=m if isinstance(m,dict) else {}; ts=x.get('timestamp')
        if x.get('type')=='result': res=x
        a=A.setdefault(k,dict(n='?',ids=set(),pics=0,first=None,last=None,say='',w=0))
        if ts: a['first']=a['first'] or ts; a['last']=ts
        if m.get('role')=='assistant':
            a['ids'].add(m.get('id'))
            for b in (m.get('content') if isinstance(m.get('content'),list) else []):
                if b.get('type')=='tool_use':
                    s=json.dumps(b['input']); a['w']+=len(s); a['say']=ts[11:19]+' '+b['name']+' '+str(b['input'].get('description') or b['input'].get('file_path') or '')[:80]
                    if b['name']=='Read' and s.rstrip('"}').endswith(('.png','.jpg','.webp','.jpeg')): a['pics']+=1
                    if b['name'] in('Agent','Task'): A.setdefault(b['id'],dict(n='?',ids=set(),pics=0,first=None,last=None,say='',w=0))['n']=str(b['input'].get('subagent_type'))
                elif b.get('type')=='text': a['say']=ts[11:19]+' says '+b['text'][:110].replace('\n',' ')
    print(d.split('/')[-1][8:30],'DONE $%.2f %s'%(res['total_cost_usd'],res.get('subtype')) if res else 'runs')
    for k,a in A.items():
        if a['first']: print('   %-6s %5.1f min %3d rounds %3d pics %4dk | %s'%(a['n'][:6],(p(a['last'])-p(a['first'])).total_seconds()/60,len(a['ids']),a['pics'],a['w']//1000,a['say']))
