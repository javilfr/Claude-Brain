"""eyes.py <pattern>: what the strangers inside the builds said: marks, and minutes when"""
import json,glob,sys,re
for d in sorted(glob.glob('TRIALS/'+('looks/' if '/' not in sys.argv[1] else '')+sys.argv[1])):
    use={}
    for l in open(d+'/chat.stream.jsonl'):
        try: x=json.loads(l)
        except Exception: continue
        m=x.get('message'); m=m if isinstance(m,dict) else {}
        for b in (m.get('content') if isinstance(m.get('content'),list) else []):
            if b.get('type')=='tool_use' and b['name']=='Agent' and 'eye' in json.dumps(b['input'])[:4000] and 'maker' not in str(b['input'].get('subagent_type')): use[b['id']]=x.get('timestamp','')[11:19]
            if b.get('type')=='tool_result' and b.get('tool_use_id') in use:
                t=b.get('content'); t=' '.join(q.get('text','') for q in t) if isinstance(t,list) else str(t)
                g=dict(re.findall(r'(made_by_people|idea|true_to_the_thing|detail|calm|for_the_moment|overall)\W{1,8}(\d+(?:\.\d)?)',t))
                print(d.split('/')[-1][5:32],use[b['tool_use_id']],'→',x.get('timestamp','')[11:19],g)
                if len(sys.argv)>2: print(t[:int(sys.argv[2])]); print()
