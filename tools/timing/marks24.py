# rows of the reading all24 for evals/looks/marks.jsonl;  --go writes
import json, sys
from pathlib import Path
from statistics import mean
OUT = Path('WORK/wt-studio/evals/looks/marks.jsonl')
Q = ['overall','looks_generated','detail','calm','true_to_the_thing','own_character','made_for_each_device']
C = {'a': ('maker','0.13.12',None,'medium',{'cards':(6.44,34.7),'jobs':(4.34,24.1),'photos':(5.41,45.7),'stones':(5.94,30.2),'closed':(11.53,63.0)}),
     'b': ('newest','0.13.3',None,'high',{'cards':(11.57,61.9),'jobs':(6.47,28.9),'photos':(9.78,64.8),'stones':(5.25,26.3),'closed':(20.85,106)}),
     'c': ('before','0.12.0',None,'high',{'cards':(7.66,36.5),'jobs':(5.90,21.2),'photos':(6.16,39.0),'stones':(6.80,29.9),'closed':(8.52,33.8)}),
     'd': ('alone',None,None,'high',{'cards':(3.64,20.9),'jobs':(3.72,13.9),'photos':(2.58,23.2),'stones':(5.94,39.8),'closed':(8.78,35.5)})}
K = {r: json.loads(Path(f'TRIALS/keys/looks-all24-r{r}.json').read_text()) for r in (1,2,3)}; T = {}
for x in json.load(open('WORK/looks/judged-all24.json')):
    k = K[x['reader']][x['t']]
    for b in x['r']['builds']: T.setdefault((x['t'], k[b['label']]), []).append((b, x['r']['ranking'].index(b['label']) + 1))
rows = []
for (t, a), v in sorted(T.items()):
    maker, brain, commit, effort, cost = C[a]; brain = '0.13.9' if (t, a) == ('closed', 'a') else brain; row = {'exam': 'all-four-makers', 'date': '2026-12-24', 'task': t, 'maker': maker, 'brain': brain, 'commit': commit, 'model': 'claude-opus-5-6', 'effort': effort}
    for q in Q: row[q] = round(mean(b[q] for b, _ in v), 3)
    row['readers'] = [b['overall'] for b, _ in v]; row['places'] = [p for _, p in v]; row['price_usd'], row['minutes'] = cost[t]; rows.append(row)
    print(t, maker, brain, round(row['overall'], 2), row['places'])
have = {json.loads(l)['exam'] for l in open(OUT)}
if '--go' in sys.argv and 'all-four-makers' not in have:
    with open(OUT, 'a') as f: [f.write(json.dumps(r) + '\n') for r in rows]
    print(len(rows), 'added')
