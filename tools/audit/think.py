"""think.py: how much each build thought. All output tokens (from the result) against the tokens of what it visibly wrote."""
import json, glob, re, sys
from pathlib import Path
R = Path('TRIALS/looks')
rows = []
for g in sys.argv[1:] or ['exam-8-*', 'exam-13-*', 'exam-14-*', 'exam-15-*', 'exam-16-*', 'exam-17-*', 'exam-18-*', 'exam-19-*', 'exam-21-*', 'exam-22-*']:
    for d in sorted(R.glob(g)):
        f = d / 'chat.stream.jsonl'
        if not f.exists(): continue
        vis = {'main': 0, 'help': 0}; outs = {}; res = None; res_all = []
        for l in open(f, errors='replace'):
            try: r = json.loads(l)
            except Exception: continue
            if r.get('type') == 'assistant':
                m = r['message']; k = 'help' if r.get('parent_tool_use_id') else 'main'
                for b in m.get('content') or []:
                    if b.get('type') == 'text': vis[k] += len(b['text'])
                    if b.get('type') == 'tool_use': vis[k] += len(json.dumps(b['input'], ensure_ascii=False))
                u = m.get('usage') or {}; outs.setdefault((k, m.get('id')), 0); outs[(k, m.get('id'))] = max(outs[(k, m.get('id'))], u.get('output_tokens', 0))
            if r.get('type') == 'result': res = r; res_all.append(r)
        mu = (res or {}).get('modelUsage') or {}; tot = sum(v.get('outputTokens', 0) for v in mu.values()); usd = sum(v.get('costUSD', 0) for v in mu.values())
        rows.append((d.name[:30], tot, vis['main'], vis['help'], sum(v for (k, _), v in outs.items() if k == 'main'), sum(v for (k, _), v in outs.items() if k == 'help'), usd, len(res_all)))
print(f"{'build':30} {'out tok':>8} {'main chars':>10} {'help chars':>10} {'main tok*':>9} {'help tok*':>9}  hidden=out-chars/2.9  usd")
for n, tot, a, b, x, y, usd, k in rows: print(f"{n:30} {tot:8} {a:10} {b:10} {x:9} {y:9}  {tot - (a + b) / 2.9:8.0f}   ${usd:.2f} r{k}")
