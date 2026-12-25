"""partchat.py prepare|run <box>: one building chat of a long project (the project alone, as his chats have it), made with the brain at builders/next. A trial of the way, not an exam."""
import json, os, shutil, subprocess, sys, time
from pathlib import Path
S = Path('WORK'); B = S / 'wt-studio'; sys.path.insert(0, str(B)); sys.dont_write_bytecode = True
from evals import run_whole as W            # noqa: E402
from evals.fleet import run as F            # noqa: E402
WORK = Path('TRIALS/part')
def sh(d, *a, inp=None, env=None):
    r = subprocess.run(a, cwd=d, input=inp, env=env, capture_output=True, text=True, timeout=300)
    if r.returncode: raise SystemExit(f'{a[:4]}: {r.stdout[-700:]}{r.stderr[-900:]}')
    return r.stdout.strip()
BRIEF = """The request, written for this trial: "New part for the archive: the plants on my terrace, my list is in data/plants.json. I want to see at a glance which one needs water today, and each gets its own page. When I water one or get a new one I tell you here. It has to look like it was made for exactly this, full of detail but calm, and never vibe coded."

## Goal

The part `apps/plants/` stands as a small app of its own at `/apps/plants/`: he opens it on his phone on the terrace in the morning, one hand free, sees in two seconds which plant is thirsty today, and opens a page for each of the plants in `data/plants.json`. Plain HTML, CSS and JavaScript without a build step; nothing is loaded from another server. The data file stays where it is and is read, never changed.

## Decided

- Its hand is gouache (`.brain/look/hands/paint.py`).
- Its place is the terrace itself, seen as he sees it with the can in his hand, the south corner and the west wall as the list says.
- It opens with the plants, never with a menu. The way back to the archive is the link `/`.

## Done when

- `node --test apps/plants/test/` passes: which plant is due on which day, for all of the list, also in a year's time, and the next three weeks.
- Phone and computer, light and dark, every page.
"""
def prepare():
    root = WORK / f'studio-part-{int(time.time())}'; user = root / 'user'
    for d in (user, root / 'home', root / 'tmp'): d.mkdir(parents=True)
    (root / 'home/.gitconfig').write_text('[user]\n\tname = Claude\n\temail = noreply@example.invalid\n')
    env = {**W.clean_env(), 'HOME': str(root / 'home'), 'PATH': os.environ['PATH']}
    src = root / 'src'; shutil.copytree(S / 'looks/plants', src)
    (src / 'index.html').write_text('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>The archive</title><h1>The archive</h1><p><a href="/apps/plants/">Plants</a></p></html>\n')
    W._git(src, 'What there is so far'); origin = root / 'origin.git'; sh(root, 'git', 'clone', '-q', '--bare', str(src), str(origin)); shutil.rmtree(src)
    sha = sh(B, 'git', 'rev-parse', 'HEAD'); brain = W.brain_origin(sha, root, B)
    sh(user, 'git', 'clone', '-q', str(brain), str(user / 'Claude-Brain')); sh(user, 'git', 'clone', '-q', str(origin), str(user / 'archive'))
    P = user / 'archive'; sh(P, 'git', 'checkout', '-q', '-b', 'claude/main-chat-a1'); C = [sys.executable, str(user / 'Claude-Brain/bin/brain')]
    print(sh(P, *C, 'init', '--help', env=env)[:600])
    print(sh(P, *C, 'boot', '--project', str(P), env=env)[-900:])
    return root
if __name__ == '__main__' and sys.argv[1] == 'prepare': print(prepare())
def brief(root):
    user = root / 'user'; P = user / 'archive'; C = [sys.executable, str(user / 'Claude-Brain/bin/brain')]; env = {**W.clean_env(), 'HOME': str(root / 'home'), 'PATH': os.environ['PATH']}
    print(sh(P, *C, 'adopt', str(P), env=env)[-300:]); sh(P, 'git', 'add', '-A'); subprocess.run(['git', 'commit', '-qm', 'The brain comes in'], cwd=P); sh(P, 'git', 'push', '-q', 'origin', 'HEAD:main', 'HEAD')
    print(sh(P, *C, 'chats', 'new', 'plants', '--project', str(P), '--paths', 'apps/plants', '--check', 'node --test apps/plants/test/', '--title', 'Plants', inp=BRIEF, env=env)[-900:])
    out = sh(P, *C, 'chats', 'open', 'plants', '--project', str(P), env=env); (root / 'open.txt').write_text(out); print(out[:3500])
if __name__ == '__main__' and sys.argv[1] == 'brief': brief(Path(sys.argv[2]))
def again(root):
    user = root / 'user'; P = user / 'archive'; C = [sys.executable, str(user / 'Claude-Brain/bin/brain')]; env = {**W.clean_env(), 'HOME': str(root / 'home'), 'PATH': os.environ['PATH']}
    f = P / '.brain/chats/plants.md'; f.write_text(f.read_text().replace('## Acceptance', '## Done when')); sh(P, 'git', 'add', '-A'); sh(P, 'git', 'commit', '-qm', 'Brief')
    out = sh(P, *C, 'chats', 'open', 'plants', '--project', str(P), env=env); (root / 'open.txt').write_text(out); print(out[:4500])
if __name__ == '__main__' and sys.argv[1] == 'again': again(Path(sys.argv[2]))
def run(root, usd):
    """the chat itself: its own clone in a box of its own (home, tmp, no brain in sight)"""
    msg = json.loads(next(l for l in (root / 'open.txt').read_text().splitlines() if l.startswith('{')))
    box = WORK / f'{root.name}-chat'; (box / 'home').mkdir(parents=True); (box / 'tmp').mkdir(); shutil.copy2(root / 'home/.gitconfig', box / 'home/.gitconfig')
    shutil.copytree(root / 'origin.git', box / 'origin.git'); P = box / 'user/archive'; P.parent.mkdir(); sh(box, 'git', 'clone', '-q', '-b', msg['source_revision'], str(box / 'origin.git'), str(P)); sh(P, 'git', 'checkout', '-q', '-b', msg['outcome_branch'])
    env = {**W.clean_env(), 'HOME': str(box / 'home'), 'TMPDIR': str(box / 'tmp'), 'CLAUDE_CODE_TMPDIR': str(box / 'tmp'), 'GH_TOKEN': 'none', 'GH_HOST': 'github.invalid', 'IS_SANDBOX': '1'}; env.pop('CLAUDE_CONFIG_DIR', None)
    closed = ','.join(x for x in F.CLOSED.split(',') if x not in ('WebFetch', 'WebSearch', 'SendMessage'))
    argv = ['claude', '-p', msg['prompt'], '--output-format', 'stream-json', '--verbose', '--model', msg['model'], '--effort', msg['effort'], '--max-turns', '300', '--max-budget-usd', usd, '--permission-mode', 'dontAsk',
            '--allowedTools', F.TOOLS + ',WebFetch,WebSearch,SendMessage', '--disallowedTools', closed + ',Bash(gh *),Bash(vercel *)', '--append-system-prompt', W.CLOUD_TEXT.format(branch=msg['outcome_branch'])]
    t0 = time.time()
    with open(box / 'chat.stream.jsonl', 'w') as f:
        try: subprocess.run([str(S / 'coming_back/isolate.sh'), str(box), str(P), *argv], cwd=P, env=env, stdin=subprocess.DEVNULL, stdout=f, stderr=subprocess.DEVNULL, timeout=95 * 60)
        except subprocess.TimeoutExpired: print('cut by time')
    res = W.parse_result((box / 'chat.stream.jsonl').read_text()) or {}; print(box, res.get('subtype'), res.get('total_cost_usd'), res.get('num_turns'), round((time.time() - t0) / 60, 1), 'min'); print(str(res.get('result'))[:1500])
if __name__ == '__main__' and sys.argv[1] == 'run': run(Path(sys.argv[2]), sys.argv[3])
