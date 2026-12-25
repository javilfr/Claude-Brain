"""resume8.py <root name> <task> <arm> [more minutes]: a build that my own time limit cut is taken up where it stood, with the one word he would type: Continue.
The row says so ("continued": true) and holds price and minutes of both parts."""
import json, shutil, subprocess, sys, time, re
from pathlib import Path
import run4 as R
sys.path.insert(0, str(R.HERE.parent / 'tool')); import told
name, task, arm = sys.argv[1:4]; more = int(sys.argv[4]) if len(sys.argv) > 4 else 60
W, F, WORK = R.W, R.F, R.WORK
root = WORK / name; user = root / 'user'; sid = next((root / 'home/.claude/projects').glob('*/*.jsonl')).stem
def spent():
    c = 0; ts = []
    for f in (root / 'home/.claude/projects').rglob('*.jsonl'):
        try: c += told.cost(str(f))[0]
        except ValueError: pass
    return c
def minutes(f):
    t = re.findall(r'"timestamp":"(2026-[^"]+?)"', f.read_text(errors='replace')); import datetime as dt
    p = lambda x: dt.datetime.fromisoformat(x.replace('Z', '+00:00')); return (p(max(t)) - p(min(t))).total_seconds() / 60
old = root / 'chat.stream.jsonl'; first = root / 'chat.part1.jsonl'
if not first.exists(): old.rename(first)
m1, c1 = minutes(first), spent()
env = {**W.clean_env(), 'HOME': str(root / 'home'), 'TMPDIR': str(root / 'tmp'), 'CLAUDE_CODE_TMPDIR': str(root / 'tmp'), 'CLAUDE_CODE_ADDITIONAL_DIRECTORIES_CLAUDE_MD': '1', 'GH_TOKEN': 'none', 'GH_HOST': 'github.invalid', 'CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS': '0'}
env.pop('CLAUDE_CONFIG_DIR', None); env.update({'FORCE_PROMPT_CACHING_5M': '1'} if arm.startswith('lean') else {})
closed = ','.join(x for x in F.CLOSED.split(',') if x not in ('WebFetch', 'WebSearch')); branch = 'claude/new-chat-p5r2'
argv = ['claude', '--resume', sid, '-p', '<task-notification>The background command "Wait for the table renders to finish" was stopped. Continue.</task-notification>' if False else 'Continue', '--output-format', 'stream-json', '--verbose', '--model', R.MODEL, '--effort', R.EFFORT, '--max-turns', str(R.TURNS), '--max-budget-usd', '12',
        '--permission-mode', 'dontAsk', '--allowedTools', F.TOOLS + ',WebFetch,WebSearch', '--disallowedTools', closed + ',Bash(gh *),Bash(vercel *)', '--append-system-prompt', W.CLOUD_TEXT.format(branch=branch),
        '--add-dir', str(user / task), '--add-dir', str(user / W.BRAIN_DIR)]
t0 = time.time(); late = False
with open(old, 'w') as f:
    try: subprocess.run([str(R.HERE.parent / 'coming_back/isolate.sh'), str(root), str(user), *argv], cwd=user, env=env, stdin=subprocess.DEVNULL, stdout=f, stderr=subprocess.DEVNULL, timeout=more * 60)
    except subprocess.TimeoutExpired: late = True
res = W.parse_result(old.read_text()) or {}; m2 = (time.time() - t0) / 60; c = spent()
end = root / 'main'; shutil.rmtree(end, ignore_errors=True); subprocess.run(['git', 'clone', '-q', str(root / 'origin.git'), str(end)], capture_output=True)
row = {'id': root.name, 'run': 'exam-13', 'task': task, 'arm': arm, 'trial': 1, 'continued': True, 'minutes': round(m1 + m2, 1), 'minutes_parts': [round(m1, 1), round(m2, 1)], 'late': late, 'subtype': res.get('subtype'), 'cost_usd': round(c, 2), 'cost_parts': [round(c1, 2), round(c - c1, 2)], 'in_main': int(R.git(end, 'rev-list', '--count', 'HEAD')) > 1, 'said': str(res.get('result') or '')}
with open(R.HERE / 'exam-13-more.jsonl', 'a') as f: f.write(json.dumps(row, ensure_ascii=False) + '\n')
print(task, arm, {k: v for k, v in row.items() if k not in ('said', 'id')}, flush=True)
