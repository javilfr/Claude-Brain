"""ranks.py: the blind readers' orders of all builds, letters turned into names."""
import json, collections, sys
K = json.load(open('TRIALS/keys/blindall.json'))
f = 'CLAUDE_FILES'
rows = []; labels = {}
for l in open(f):
    try: r = json.loads(l)
    except Exception: continue
    rows.append(r)
# started entries carry the label and key; results the key
lab = {}
for r in rows:
    k = r.get('key') or r.get('agentId') or r.get('id')
    if r.get('label'): lab[k] = r['label']
import re, glob, os
D = os.path.dirname(f)
def label_of(r):
    a = r.get('agentId')
    p = f'{D}/agent-{a}.jsonl'
    if not a or not os.path.exists(p): return None
    t = open(p).read(200000); m = re.search(r'blind/(\w+-r\d)/', t); return m.group(1) if m else None
seen = {}
for r in rows:
    x = r.get('result')
    if isinstance(x, dict) and 'order_whole' in x:
        s = label_of(r); seen[s] = x
places = collections.defaultdict(lambda: collections.defaultdict(list)); marks = collections.defaultdict(lambda: collections.defaultdict(lambda: collections.defaultdict(list)))
for s, x in sorted(seen.items()):
    app = s.split('-')[0]; k = K[s]
    for o in ('order_opening', 'order_whole', 'order_detail', 'order_creativity', 'order_execution'):
        for i, l in enumerate(x[o]): places[(app, o)][k.get(l[:1], l)].append(i + 1)
    for b in x['builds']:
        n = k.get(b['label'][:1], b['label'])
        for m in ('detail', 'creativity', 'execution', 'overall'): marks[app][n][m].append(b[m])
for (app, o), d in places.items():
    print(app, o, '  '.join(f"{n}:{'/'.join(map(str, v))}" for n, v in sorted(d.items(), key=lambda z: sum(z[1]) / len(z[1]))))
for app, d in marks.items():
    print(app); [print('   ', n, {m: round(sum(v) / len(v), 2) for m, v in z.items()}) for n, z in sorted(d.items(), key=lambda q: -sum(q[1]['overall']) / len(q[1]['overall']))]
json.dump({s: x for s, x in seen.items()}, open('WORK/foren/pictures.json', 'w'))
