# calls.py <build glob> [main|all]: every call of the main chat: read / 5-min write / 1-h write / out, gap, and what came before it
import json,sys
from pathlib import Path
from datetime import datetime
R=Path('TRIALS/looks')
def T(s): return datetime.fromisoformat(s.replace('Z','+00:00')).timestamp()
for d in sorted(R.glob(sys.argv[1])):
    f=d/'chat.stream.jsonl'
    if not f.exists(): continue
    print('==',d.name); seen={}; prev=None; note=[]; lastt=None; n=0; brk=0; brkt=0
    for l in open(f):
        try:x=json.loads(l)
        except Exception: continue
        if x.get('parent_tool_use_id'): continue
        m=x.get('message') if isinstance(x.get('message'),dict) else {}
        ts=x.get('timestamp')
        if x.get('type')=='system': note.append('sys:'+str(x.get('subtype')))
        if x.get('type')=='user' and not isinstance(m.get('content'),list): note.append('USER')
        if x.get('type')=='user' and isinstance(m.get('content'),list):
            for b in m['content']:
                if b.get('type')=='text': note.append('usertext:'+b['text'][:60].replace('\n',' '))
        if x.get('type')=='result': note.append('RESULT')
        if x.get('type')=='assistant' and m.get('id'):
            for b in m.get('content') or []:
                if b.get('type')=='tool_use' and b['name'] in('Skill','Agent','Task'): note.append(b['name']+':'+str(b['input'].get('skill') or b['input'].get('description')))
            if m['id'] in seen: continue
            seen[m['id']]=1; n+=1
            u=m['usage']; c=u.get('cache_creation') or {}; r=u.get('cache_read_input_tokens',0); w=c.get('ephemeral_1h_input_tokens',0); w5=c.get('ephemeral_5m_input_tokens',0)
            gap=(T(ts)-lastt) if lastt and ts else 0
            flag=''
            if prev and r < prev*0.8: flag=f'  <== BREAK, {prev-r} read anew'; brk+=1; brkt+=prev-r
            print(f"{n:3} {(ts or '')[11:19]} gap {gap:5.0f} read {r:7} 1h {w:7} 5m {w5:7} in {u.get('input_tokens',0):6} {flag} {' ; '.join(note)[-170:] if flag or len(sys.argv)>2 else ''}")
            prev=r+w+w5+u.get('input_tokens',0); note=[]; lastt=T(ts) if ts else lastt
    print('breaks',brk,'tokens read anew',brkt)
