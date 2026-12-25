"""calls.py <record.jsonl> <from> <to> [n chars | save <folder>]: every Bash/Write/Edit call of one helper, in order"""
import json, sys, os
f, a, b = sys.argv[1:4]; mode = sys.argv[4] if len(sys.argv) > 4 else '200'
n = 0
for l in open(f, errors='replace'):
    try: j = json.loads(l)
    except Exception: continue
    t = (j.get('timestamp') or '')[11:19]
    if not (a <= t <= b) or j.get('type') != 'assistant': continue
    for x in (j.get('message') or {}).get('content') or []:
        if x.get('type') != 'tool_use' or x['name'] not in ('Bash', 'Write', 'Edit'): continue
        n += 1; i = x['input']; c = i.get('command') or json.dumps(i, ensure_ascii=False)
        if mode == 'save':
            os.makedirs(sys.argv[5], exist_ok=True); open(f'{sys.argv[5]}/{n:02d}-{t.replace(":","")}.sh', 'w').write(c + '\n')
        print(n, t, x['name'], len(c), c[:int(mode)].replace('\n', ' ⏎ ') if mode != 'save' else '')
