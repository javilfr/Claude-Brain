"""Fill the night report from evals/runs: python3 docs/plan/overnight/brochure/build.py"""
import json, datetime
from pathlib import Path
R = Path(__file__).resolve().parents[4]
groups = {'e1a': 'build', 'e1b': 'build', 'e1c': 'build', 'whole-sample': 'build', 'e4pre': 'build',
          'e3pre': 'continue', 'e2': 'quick', 'e5': 'research'}
out = []
for f, g in groups.items():
    p = R / 'evals' / 'runs' / f'{f}.jsonl'
    if not p.exists():
        continue
    for line in p.read_text().splitlines():
        r = json.loads(line)
        if r.get('infra_error'):
            continue
        why = r.get('why', '')
        mis = (not r['passed']) and r['arm'] != 'plain' and ('ANSWER.md missing' in why or ('met=0/' in why and 'cites_ok=0/0' in why))
        t = r['task'].replace('whole-', '').replace('ov-quick-', '').replace('ov-research-', '')
        out.append({'g': 'continue' if t == 'continue-cards' else g, 'a': r['arm'], 't': t, 'p': r['passed'],
                    'x': 1 if r.get('excluded') else 0, 'm': 1 if mis else 0,
                    'k': round((r['tokens'] or 0) / 1000), 'c': r['cost_usd'] or 0})
now = datetime.datetime.now(datetime.timezone.utc)
miami = (now - datetime.timedelta(hours=5)).strftime('%-I:%M %p Miami').lower().replace(' miami', ' Miami')
html = (Path(__file__).parent / 'template.html').read_text()
html = html.replace('__DATA__', json.dumps(out, separators=(',', ':'))).replace('__N__', str(len(out)))
html = html.replace('__WHEN__', now.strftime('%H:%M UTC') + f' ({miami})').replace('about 8:45 pm Miami', miami)
(Path(__file__).parent / 'index.html').write_text(html)
print(len(out), 'runs ->', Path(__file__).parent / 'index.html')
