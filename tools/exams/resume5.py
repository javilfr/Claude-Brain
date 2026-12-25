"""resume5.py <root name> <task> <arm> <run>: a build cut by a restart of the machine is taken up where it stood, in the same box, with one sentence.
The row says so ("continued": true) and holds price and minutes of both parts; the pause between them is not counted."""
import json, shutil, subprocess, sys, time, re, os
import datetime as dt
from pathlib import Path
import run5 as R
name, task, arm, run = sys.argv[1:5]
W, F, HERE = R.W, R.F, R.HERE
root = R.WORK / name; user = root / 'user'
recs = [f for f in (root / 'home/.claude/projects').glob('*/*.jsonl')]; sid = max(recs, key=lambda f: f.stat().st_size).stem
SAY = 'The machine was restarted: commands and helpers that ran in the background have stopped, everything they had written is still there. Continue.'
def spent():
    o = subprocess.run([sys.executable, str(HERE / 'live.py'), name], capture_output=True, text=True).stdout
    return float(re.search(r'(?m)^exam\S+ \$([\d.]+)', o).group(1))
p = lambda x: dt.datetime.fromisoformat(x.replace('Z', '+00:00'))
def minutes(f):
    t = re.findall(r'"timestamp":"(2026-[^"]+?)"', f.read_text(errors='replace')); return (p(max(t)) - p(min(t))).total_seconds() / 60
old = root / 'chat.stream.jsonl'; first = root / 'chat.part1.jsonl'
if not first.exists(): old.rename(first)
m1, c1 = minutes(first), spent(); print('first part', round(m1, 1), 'min', c1, '$', sid, flush=True)
env = {**W.clean_env(), 'HOME': str(root / 'home'), 'TMPDIR': str(root / 'tmp'), 'CLAUDE_CODE_TMPDIR': str(root / 'tmp'), 'CLAUDE_CODE_ADDITIONAL_DIRECTORIES_CLAUDE_MD': '1', 'GH_TOKEN': 'none', 'GH_HOST': 'github.invalid', 'CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS': '0'}
env.pop('CLAUDE_CONFIG_DIR', None); env['CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH'] = '1'; env['CLAUDE_AUTO_BACKGROUND_TASKS'] = 'true'
closed = ','.join(x for x in F.CLOSED.split(',') if x not in ('WebFetch', 'WebSearch', 'SendMessage')); branch = 'claude/new-chat-p5r2'
argv = ['claude', '--resume', sid, '-p', SAY, '--output-format', 'stream-json', '--verbose', '--model', R.MODEL, '--effort', R.EFFORT, '--max-turns', str(R.TURNS), '--max-budget-usd', f'{R.USD:g}',
        '--permission-mode', 'dontAsk', '--allowedTools', F.TOOLS + ',WebFetch,WebSearch,SendMessage', '--disallowedTools', closed + ',Bash(gh *),Bash(vercel *)', '--append-system-prompt', W.CLOUD_TEXT.format(branch=branch),
        '--add-dir', str(user / task), '--add-dir', str(user / W.BRAIN_DIR)]
t0 = time.time(); late = False
with open(old, 'w') as f:
    try: subprocess.run([str(HERE.parent / 'coming_back/isolate.sh'), str(root), str(user), *argv], cwd=user, env=env, stdin=subprocess.DEVNULL, stdout=f, stderr=subprocess.DEVNULL, timeout=150 * 60)
    except subprocess.TimeoutExpired: late = True
out = old.read_text(); res = W.parse_result(out) or {}; m2 = (time.time() - t0) / 60; c = spent()
second = root / 'chat.part2.jsonl'; old.rename(second)
with open(old, 'w') as f: f.write(first.read_text(errors='replace').rstrip('\n') + '\n' + out)
first.unlink(); second.unlink()
end = root / 'main'; shutil.rmtree(end, ignore_errors=True); subprocess.run(['git', 'clone', '-q', str(root / 'origin.git'), str(end)], capture_output=True)
kept = root / 'studio'
for f in [*(root / 'tmproot').rglob('*.png'), *(root / 'tmproot').rglob('*.jpg'), *(root / 'tmproot').rglob('*.md'), *(root / 'tmproot').rglob('*.py'), *(root / 'tmproot').rglob('*.json')]:
    rel = f.relative_to(root / 'tmproot')
    if f.is_file() and f.stat().st_size < 30e6 and not {'node_modules', 'ref', 'pieces', 'photos', 'ground'} & set(rel.parts):
        (kept / rel).parent.mkdir(parents=True, exist_ok=True); shutil.copy2(f, kept / rel)
recs = root / 'records'; recs.mkdir(exist_ok=True)  # the chats' own records are small and say where the money went
for f in (root / 'home/.claude/projects').rglob('*.jsonl'): shutil.copy2(f, recs / f.name)
for d in ('home', 'user', 'tmp', 'tmproot', W.BRAIN_DIR + '.git'): shutil.rmtree(root / d, ignore_errors=True)
row = {'id': root.name, 'run': run, 'task': task, 'arm': arm, 'trial': 1, 'continued': True, 'minutes': round(m1 + m2, 1), 'minutes_parts': [round(m1, 1), round(m2, 1)], 'late': late, 'subtype': res.get('subtype'), 'cost_usd': round(c, 2), 'cost_parts': [round(c1, 2), round(c - c1, 2)],
       'in_main': int(R.git(end, 'rev-list', '--count', 'HEAD')) > 1, 'said': str(res.get('result') or '')}
with open(HERE / f'{run}.jsonl', 'a') as f: f.write(json.dumps(row, ensure_ascii=False) + '\n')
print(task, arm, {k: v for k, v in row.items() if k not in ('said', 'id')}, flush=True)
