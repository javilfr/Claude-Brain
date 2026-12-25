"""leadsize.py <chat.stream.jsonl>: what the lead of a build has read and written, by kind, in characters (pictures counted)"""
import json, sys, collections, re
f = sys.argv[1]; inp = collections.Counter(); out = collections.Counter(); n = collections.Counter(); uses = {}; big = []
for l in open(f):
    try: d = json.loads(l)
    except Exception: continue
    if d.get('parent_tool_use_id'): continue
    if d.get('type') == 'assistant':
        for b in d['message']['content']:
            if b['type'] == 'tool_use':
                s = json.dumps(b['input'], ensure_ascii=False); uses[b['id']] = (b['name'], b['input']); out[b['name']] += len(s); n[b['name']] += 1
            elif b['type'] == 'text': out['text'] += len(b['text'])
            elif b['type'] == 'thinking': out['thinking'] += len(b.get('thinking', ''))
    if d.get('type') == 'user':
        c = d['message']['content']
        if isinstance(c, str): inp['message'] += len(c); continue
        for b in c:
            if b.get('type') == 'text': inp['message'] += len(b['text']); big.append((len(b['text']), 'message', b['text'][:90].replace('\n', ' ')))
            if b.get('type') == 'tool_result':
                nm, i = uses.get(b['tool_use_id'], ('?', {})); x = b['content']
                if isinstance(x, str): L = len(x)
                else: L = sum(len(y.get('text', '')) if y.get('type') == 'text' else 0 for y in x); inp['pictures'] += sum(y.get('type') == 'image' for y in x)
                inp[nm] += L; big.append((L, nm, (i.get('description') or i.get('file_path') or i.get('query') or i.get('to') or '')[:110] if isinstance(i, dict) else ''))
print('READ (characters)', dict(inp.most_common())); print('WRITTEN (characters)', dict(out.most_common()), 'calls', dict(n))
for x in sorted(big, reverse=True)[:16]: print('  ', *x)
