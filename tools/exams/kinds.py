# kinds.py <glob>: how much of what was written is the product, how much is tooling (photograph scripts, build scripts, tests, records), by characters, whole build (main chat and helpers)
import json,sys,re
from pathlib import Path
R=Path('TRIALS/looks')
def parts(c):
    # split a bash command into heredoc bodies by target name, and the rest
    out=[]; rest=c
    for m in re.finditer(r"(?:cat|tee)\s*>+\s*(\S+)\s*<<-?\s*['\"]?(\w+)['\"]?[^\n]*\n(.*?)\n\2\b",c,re.S):
        out.append((m.group(1),m.group(3))); rest=rest.replace(m.group(0),'')
    for m in re.finditer(r"(python3?|node)\s*-?\s*<<-?\s*['\"]?(\w+)['\"]?[^\n]*\n(.*?)\n\2\b",rest,re.S):
        out.append(('inline '+m.group(1),m.group(3))); rest=rest.replace(m.group(0),'')
    return out,rest
def kind(name,body):
    n=name.lower()
    if '.brain' in n or 'needs_you' in n or 'readme' in n or 'claude.md' in n: return 'records'
    if re.search(r'test|check|spec|smoke',n): return 'tests'
    if re.search(r'chromium|playwright|screenshot|proof\.js|shot\(',body) and not n.endswith(('.html','.css')): return 'photograph scripts'
    if n.startswith('inline'):
        if re.search(r'\.replace\(|re\.sub|write_text|open\([^)]*[\'"]w',body): return 'edits'
        return 'looking at data / small scripts'
    if re.search(r'build|pack|bundle|sw\.js|service|manifest|serve',n): return 'build scripts'
    if n.startswith('/tmp'): return 'scratch'
    return 'product: '+n.rsplit('.',1)[-1]
for d in sorted(R.glob(sys.argv[1])):
    K={}
    for l in open(d/'chat.stream.jsonl'):
        try:x=json.loads(l)
        except Exception: continue
        if x.get('type')!='assistant': continue
        for b in x['message'].get('content') or []:
            if b.get('type')!='tool_use': continue
            i=b['input']
            if b['name']=='Bash':
                hs,rest=parts(i.get('command',''))
                for n,t in hs: k=kind(n,t); K[k]=K.get(k,0)+len(t)
                K['commands']=K.get('commands',0)+len(rest)
            elif b['name']=='Write': k=kind(i.get('file_path',''),i.get('content','')); K[k]=K.get(k,0)+len(i.get('content',''))
            elif b['name'] in('Edit','MultiEdit'): K['edits']=K.get('edits',0)+len(json.dumps(i,ensure_ascii=False))
            elif b['name'] in('Agent','Task'): K['briefs']=K.get('briefs',0)+len(i.get('prompt',''))
    print(d.name[:26],'sum',round(sum(K.values())/1000),{k:round(v/1000,1) for k,v in sorted(K.items(),key=lambda a:-a[1]) if v>400})
