"""pairsum.py <name> <workflow output or journal>: who was chosen, letters turned into names."""
import json, sys, collections
name, f = sys.argv[1], sys.argv[2]; K = json.load(open(f'TRIALS/keys/pair-{name}.json'))
t = open(f).read(); rows = []
try:
    d = json.loads(t); rows = d.get('result', d) if isinstance(d, dict) else d
except Exception:
    for l in t.split('\n'):
        try: x = json.loads(l)
        except Exception: continue
        if isinstance(x.get('result'), dict) and 'wants' in x['result']: rows.append(x['result'])
T = collections.defaultdict(lambda: collections.defaultdict(list)); W = collections.defaultdict(list)
for x in rows:
    k = K[x['file']]; r = x['r']; pair = tuple(sorted((k['A'], k['B'])))
    for q in ('first_glance', 'detail', 'creativity', 'execution', 'wants'):
        v = r[q]; s = 0 if v['which'] == 'equal' else v['by'] * (1 if k[v['which']] == pair[1] else -1); T[(k['app'], pair)][q].append(s)
    W[(k['app'], pair)].append((r['wants']['which'] != 'equal' and k[r['wants']['which']], r['why'], r['worst_of_the_loser']))
for (app, p), q in T.items():
    print(f"\n{app}: {p[0]}  (minus)  against  {p[1]}  (plus)")
    for n, v in q.items(): print(f"   {n:13} {sum(v) / len(v):+.2f}   {' '.join(f'{x:+d}' for x in v)}   for {p[1]}: {sum(x > 0 for x in v)}, for {p[0]}: {sum(x < 0 for x in v)}")
    if '-w' in sys.argv: [print('     ', w[0], '|', w[1][:260], '|', w[2][:200]) for w in W[(app, p)]]
