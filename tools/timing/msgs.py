"""msgs.py <chat.stream.jsonl> <from hh:mm:ss> <to> : what the leading chat said to its helpers (Agent, SendMessage), whole, and what they answered"""
import json, sys
f, a, b = sys.argv[1:4]
for l in open(f, errors='replace'):
    try: j = json.loads(l)
    except Exception: continue
    t = (j.get('timestamp') or '')[11:19]
    if not (a <= t <= b) or j.get('parent_tool_use_id'): continue
    m = j.get('message') or {}
    c = m.get('content')
    if j.get('type') == 'assistant':
        for x in c or []:
            if x.get('type') == 'tool_use' and x['name'] in ('Agent', 'SendMessage'):
                print('=====', t, x['name']); print(json.dumps(x['input'], ensure_ascii=False, indent=0).replace('\\n', '\n'))
    elif j.get('type') == 'user' and not isinstance(c, list): print('===== IN', t); print(str(c)[:6000])
    elif j.get('type') == 'user':
        for x in c:
            if x.get('type') == 'text': print('===== IN', t); print(x['text'][:6000])
