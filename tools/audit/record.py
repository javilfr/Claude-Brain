"""record.py: one readable text per recorded build: every sentence, call and answer with its minute, helpers' work included (indented), long code cut to its head."""
import json, sys, re, datetime as dt
from pathlib import Path
R = Path('TRIALS/looks'); O = Path('WORK/foren/records'); O.mkdir(exist_ok=True)
P = lambda s: dt.datetime.fromisoformat(s.replace('Z', '+00:00'))
def rec(d, head=1400, res=700):
    f = d / 'chat.stream.jsonl'; out = []; t0 = t = None; names = {}; big = 0
    for l in [x for g in (*sorted(d.glob('chat.part*.jsonl')), f) for x in open(g, encoding='utf-8', errors='replace')]:  # a build that was cut and continued has its first hour in chat.part1.jsonl
        try: r = json.loads(l)
        except Exception: continue
        ts = r.get('timestamp') or r.get('written_at')
        if ts: t = P(ts); t0 = t0 or t
        mn = f"{(t - t0).total_seconds() / 60:5.1f}" if t else '  ?  '
        side = r.get('parent_tool_use_id'); pre = f"{mn} {('    [' + names.get(side, 'helper') + '] ') if side else ''}"
        m = r.get('message') if isinstance(r.get('message'), dict) else {}; c = m.get('content')
        if r.get('type') == 'assistant':
            for b in c or []:
                if b.get('type') == 'text' and b['text'].strip(): out.append(f"{pre}SAYS {b['text'].strip()[:4000]}")
                if b.get('type') == 'tool_use':
                    i = b['input']; n = b['name']
                    if n in ('Agent', 'Task'):
                        names[b['id']] = str(i.get('subagent_type') or 'helper'); out.append(f"{pre}CALLS {names[b['id']]}: {i.get('prompt', '')[:6000]}")
                    elif n == 'Bash':
                        k = i.get('command', ''); big += len(k) if len(k) > 1500 else 0
                        out.append(f"{pre}BASH ({len(k)} chars) {i.get('description', '')}: {k[:head]}" + (' […]' if len(k) > head else ''))
                    elif n == 'Write': out.append(f"{pre}WRITE {i.get('file_path')} ({len(i.get('content', ''))} chars): {i.get('content', '')[:head]}")
                    elif n == 'Edit': out.append(f"{pre}EDIT {i.get('file_path')}: -{i.get('old_string', '')[:160]!r} +{i.get('new_string', '')[:300]!r}")
                    else: out.append(f"{pre}{n.upper()} {json.dumps(i, ensure_ascii=False)[:700]}")
        elif r.get('type') == 'user' and isinstance(c, list):
            for b in c:
                if b.get('type') == 'tool_result':
                    x = b.get('content'); im = 0
                    if isinstance(x, list): im = sum(1 for y in x if isinstance(y, dict) and y.get('type') == 'image'); x = ' '.join(y.get('text', '') for y in x if isinstance(y, dict))
                    x = x or ''; helper = b.get('tool_use_id') in names; lim = 9000 if helper or 'drawn by lot' in x or 'overall' in x[:6000] else res
                    out.append(f"{pre}  <- {'[picture] ' * im}{x[:lim]}" + (' […]' if len(x) > lim else ''))
                elif b.get('type') == 'text' and side is None and len(b.get('text', '')) > 0: out.append(f"{pre}TOLD {b['text'][:1500]}")
        elif r.get('type') == 'result': out.append(f"RESULT ${r.get('total_cost_usd')} {r.get('duration_ms', 0) / 6e4:.1f} min")
    dec = d / 'main' / '.brain' / 'DECISIONS.md'
    if dec.exists(): out.append('\n==== .brain/DECISIONS.md of the finished app\n' + dec.read_text(errors='replace')[:7000])
    (O / (d.name + '.txt')).write_text('\n'.join(out))
    return len('\n'.join(out))
pats = sys.argv[1:] or ['exam-8-*-newest-*', 'exam-8-*-today-*', 'exam-8-*-without-*', 'exam-13-*', 'exam-14-*', 'exam-15-*', 'exam-16-*', 'exam-17-*', 'exam-18-*', 'exam-19-*', 'exam-21-*', 'exam-22-*']
for p in pats:
    for d in sorted(R.glob(p)):
        if (d / 'chat.stream.jsonl').exists(): print(d.name, rec(d))
