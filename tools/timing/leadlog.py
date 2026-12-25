"""leadlog.py <chat.stream.jsonl or session .jsonl> [chars]: what the leading chat did, call by call, with the tokens it wrote"""
import json, sys
n=int(sys.argv[2]) if len(sys.argv)>2 else 170; seen={}
for l in open(sys.argv[1], errors='replace'):
    try: j=json.loads(l)
    except Exception: continue
    if j.get('parent_tool_use_id') or j.get('isSidechain'): continue
    m=j.get('message') or {}
    if j.get('type')=='assistant':
        u=m.get('usage') or {}; t=(j.get('timestamp') or '')[11:19]
        for b in m.get('content') or []:
            if b.get('type')=='text' and b['text'].strip(): print(t,'SAYS',b['text'].replace('\n',' ')[:n*2])
            elif b.get('type')=='tool_use':
                i=b['input']; w=len(json.dumps(i,ensure_ascii=False)); print(t,f"{b['name']:12} {w:6d}", str(i.get('description') or i.get('file_path') or i.get('to') or i.get('query') or i.get('command') or i.get('prompt') or i)[:n].replace('\n',' '))
    elif j.get('type')=='user':
        c=m.get('content'); c=c if isinstance(c,str) else ' '.join(b.get('text','') for b in c or [] if isinstance(b,dict) and b.get('type')=='text')
        if c.strip(): print((j.get('timestamp') or '')[11:19],'  <<',c.replace('\n',' ')[:n])
