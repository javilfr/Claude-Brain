"""story.py <build prefix> [n]: what a chat did, one line each: time, tool, the first words; its own texts in full up to 600 letters"""
import json,sys,glob,datetime as dt
pre=sys.argv[1]; n=int(sys.argv[2]) if len(sys.argv)>2 else 40
f=sorted(glob.glob(f'TRIALS/looks/{pre}*/chat.stream.jsonl')+glob.glob(f'TRIALS/return/{pre}*/chat.stream.jsonl'))[-1]; out=[]
for l in open(f):
    try: e=json.loads(l)
    except Exception: continue
    m=e.get('message') or {}; who='  sub ' if e.get('parent_tool_use_id') else ''
    if e.get('type')!='assistant': continue
    for c in m.get('content') or []:
        if c.get('type')=='text' and c['text'].strip(): out.append(f"{who}SAYS {c['text'].strip()[:600]}")
        if c.get('type')=='tool_use':
            i=c['input']; d=i.get('description') or i.get('file_path') or i.get('skill') or i.get('query') or ''
            extra=(i.get('command') or i.get('prompt') or i.get('content') or '')
            out.append(f"{who}{c['name']} {d} | {extra[:int(sys.argv[3]) if len(sys.argv)>3 else 200]!r}")
print(f); print('\n'.join(out[-n:]))
