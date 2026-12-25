"""scripts.py <pattern>: the picture scripts makers wrote for themselves (whole text)"""
import json,glob,sys,re
for d in sorted(glob.glob('TRIALS/'+('looks/' if '/' not in sys.argv[1] else '')+sys.argv[1])):
    n=0
    for l in open(d+'/chat.stream.jsonl'):
        try: x=json.loads(l)
        except Exception: continue
        if x.get('type')!='assistant': continue
        m=x.get('message') or {}
        for b in (m.get('content') if isinstance(m.get('content'),list) else []):
            if b.get('type')!='tool_use' or b['name']!='Bash': continue
            c=b['input'].get('command','')
            for h in re.finditer(r"([^\n]*)<<-?\s*'?\"?(\w+)'?\"?([^\n]*)\n(.*?)\n\2(?=\n|$|\))",c,re.S):
                head,tag,tail,body=h.groups()
                if re.search(r'screenshot|proof\.js|shot\(',body) and re.search(r'newContext|newPage|launch',body) and 'test' not in head:
                    n+=1; print('==',d.split('/')[-1][:30],x.get('timestamp','')[11:19],head.strip()[-60:],len(body)); print(body[:int(sys.argv[2]) if len(sys.argv)>2 else 1500]); print()
