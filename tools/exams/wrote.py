"""wrote.py <pattern>: what the maker's written characters went into"""
import json,glob,sys,re
for d in sorted(glob.glob('TRIALS/'+('looks/' if '/' not in sys.argv[1] else '')+sys.argv[1])):
    L=[json.loads(l) for l in open(d+'/chat.stream.jsonl') if l.strip().startswith('{')]; seen=set(); tot={}; det=[]
    def add(k,n,w=''):
        tot[k]=tot.get(k,0)+n
        if n>1500: det.append((k,n,w))
    first=True
    for x in L:
        if x.get('type')!='assistant': continue
        side='maker' if x.get('parent_tool_use_id') else 'main'
        m=x.get('message') or {}
        for b in (m.get('content') if isinstance(m.get('content'),list) else []):
            if b.get('type')=='text': add(side+' says',len(b['text']))
            if b.get('type')!='tool_use' or b['id'] in seen: continue
            seen.add(b['id']); i=b['input']
            if b['name'] in('Write','Edit'): add(side+' file',len(json.dumps(i)),i.get('file_path','')[-40:]); continue
            if b['name']!='Bash': add(side+' '+b['name'],len(json.dumps(i))); continue
            c=i.get('command',''); rest=c
            for h in re.finditer(r"([^\n]*)<<-?\s*'?\"?(\w+)'?\"?([^\n]*)\n(.*?)\n\2(?=\n|$|\))",c,re.S):
                head,tag,tail,body=h.groups(); rest=rest.replace(h.group(0),'',1); n=len(body); line=(head+tail)
                t=re.search(r">\s*(\S+)",line); t=t.group(1) if t else ''
                if re.search(r'python3?\b',line) and not t:
                    k='edits by script' if re.search(r"\.replace\(|re\.sub\(|\bsub\(|R\(|\bw\(|write_text|open\([^)]*,\s*'w'",body) else 'measuring, sheets'
                elif re.search(r'shot|sheet|peek|snap|view|look|go\.sh|tune',t): k='picture scripts'
                elif re.search(r'test',t): k='tests'
                elif re.search(r'\.brain|STATUS|README|NEEDS|DECISION|\.md$',t): k='records'
                elif re.search(r'/tmp/.*\.py$|/tmp/.*fix|/tmp/.*e\d',t): k='edits by script'
                elif re.search(r'^/tmp',t): k='other scratch'
                else: k='app files'
                add(side+' '+k,n,t or line[:60])
            add(side+' commands',len(rest))
    s=sum(tot.values()); print('==',d.split('/')[-1][:34],s//1000,'k'); print('   ',', '.join(f'{k} {v/1000:.0f}k' for k,v in sorted(tot.items(),key=lambda q:-q[1]) if v>900))
    if len(sys.argv)>2:
        for k,n,w in det: print('      ',k,n,w)
