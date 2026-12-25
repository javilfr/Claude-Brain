"""pieces.py: the whole brain in single pieces. Every sentence somebody reads, every lot, command, function, hook, setting, test gets an id, its place, its reader, the version it came with.
Writes pieces.json; prints how many of which kind."""
import ast, json, os, re, subprocess, sys, collections
W = 'WORK/wt-studio'
OUT = 'WORK/foren/pieces.json'
os.chdir(W)
sh = lambda *a: subprocess.run(a, capture_output=True, text=True).stdout
P = []
def add(kind, file, line, text, reader, name=''):
    P.append(dict(id=f'{kind[0].upper()}{len(P) + 1:04d}', kind=kind, file=file, line=line, reader=reader, name=name, text=text.strip()))
ABBR = re.compile(r'(?:e\.g|i\.e|etc|vs|Dr|No|St|approx|Dec|Nov|Oct)\.$')
def sentences(text):
    """Splits a paragraph where a sentence ends; code between backticks and quoted lines stay whole."""
    out, cur, code, q = [], '', False, 0
    i = 0
    while i < len(text):
        ch = text[i]; cur += ch
        if ch == '`': code = not code
        if not code and ch in '.!?' and (i + 1 == len(text) or text[i + 1] in ' \n"*)”') and not ABBR.search(cur) and not re.search(r'\b\d+\.$', cur.strip()[-4:]):
            j = i + 1
            while j < len(text) and text[j] in '"*)”': cur += text[j]; j += 1
            i = j - 1
            nxt = text[j + 1:j + 2]
            if j >= len(text) or nxt == '' or nxt.isupper() or nxt in '`*"“[(-<' or nxt.isdigit(): out.append(cur.strip()); cur = ''
        i += 1
    if cur.strip(): out.append(cur.strip())
    return [s for s in out if len(s) > 2]
READER = {'CLAUDE.md': 'every chat with the brain, every round', '.claude/rules/owner.md': 'every chat with the brain, every round', 'contract/template/CLAUDE.stub.md': 'every chat of a project',
          'contract/template/.brain/chats/README.md': 'every building chat, once', 'kits/look/hour.md': 'the builder of the last hour'}
texts = ['CLAUDE.md', '.claude/rules/owner.md'] + sorted(f for f in sh('git', 'ls-files', '.claude/skills', '.claude/agents').split('\n') if f.endswith('.md')) + ['contract/template/CLAUDE.stub.md', 'contract/template/.brain/chats/README.md', 'kits/look/hour.md'] + \
    sorted(f for f in sh('git', 'ls-files', 'method').split('\n') if f.endswith('.md'))
for f in texts:
    if not os.path.exists(f): continue
    raw = open(f, encoding='utf-8').read(); body = raw; off = 0
    m = re.match(r'---\n(.*?)\n---\n', raw, re.S)
    reader = READER.get(f) or (f'who uses the skill {f.split("/")[-2]}' if 'skills/' in f else f'the helper {os.path.basename(f)[:-3]}' if 'agents/' in f else 'who looks it up')
    if m:
        for k in re.finditer(r'(?m)^(\w[\w-]*): (.+)$', m.group(1)): add('setting', f, raw[:k.start()].count('\n') + 1, f'{k.group(1)}: {k.group(2)}', reader, k.group(1))
        body = raw[m.end():]; off = raw[:m.end()].count('\n')
    ln = off + 1; head = ''
    for block in re.split(r'(\n)', body):
        if block == '\n': ln += 1; continue
        if not block.strip() or block.startswith('<!--') or re.fullmatch(r'\|[-| :]+\|', block.strip()): continue
        if block.startswith('#'): head = block.strip('# '); add('heading', f, ln, block, reader, head); continue
        if block.lstrip().startswith('|'): add('sentence', f, ln, block, reader, head); continue
        for s in sentences(block): add('sentence', f, ln, s, reader, head)
# lots and mirror
lot = open('kits/look/lot.js', encoding='utf-8').read()
for m in re.finditer(r"(?m)^\s+'((?:[^'\\]|\\.)*)',?$", lot): add('lot', 'kits/look/lot.js', lot[:m.start()].count('\n') + 1, m.group(1), 'who draws a new screen')
tk = json.load(open('kits/look/taken.json'))
for k in ('taken', 'hand'):
    for s in tk.get(k, []): add('mirror', 'kits/look/taken.json', 0, s, 'who draws a new screen', k)
# code
src = lambda pat: [f for f in sh('git', 'ls-files').split('\n') if re.match(pat, f)]
for f in src(r'(engine|bin|\.claude/hooks|kits|contract/template|evals|tools|scripts)/?.*(\.py|/brain)$'):
    try: t = ast.parse(open(f, encoding='utf-8').read())
    except Exception: continue
    for n in ast.walk(t):
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)): add('function', f, n.lineno, (ast.get_docstring(n) or '').split('\n')[0][:200], 'code', n.name)
for f in src(r'(kits|evals)/.*\.js$'):
    t = open(f, encoding='utf-8').read()
    for m in re.finditer(r'(?m)^(?:async )?function\*? (\w+)|^const (\w+) = (?:async )?(?:\([^)]*\)|\w+) =>', t): add('function', f, t[:m.start()].count('\n') + 1, '', 'code', m.group(1) or m.group(2))
for f in src(r'tests/test_.*\.py$'):
    for n in ast.walk(ast.parse(open(f, encoding='utf-8').read())):
        if isinstance(n, ast.FunctionDef) and n.name.startswith('test'): add('test', f, n.lineno, n.name.replace('_', ' ')[5:], 'the gate', n.name)
# commands
h = subprocess.run([sys.executable, 'bin/brain', '--help'], capture_output=True, text=True).stdout
for m in re.finditer(r'(?m)^    ([a-z][\w-]+)(?:\s{2,}(.*))?$', h): add('command', 'bin/brain', 0, m.group(2) or '', 'who works with the brain', m.group(1))
for f in ('.claude/settings.json', 'contract/template/.claude/settings.json'):
    if os.path.exists(f):
        for ev, hs in json.load(open(f)).get('hooks', {}).items():
            for x in hs: add('hook', f, 0, json.dumps(x)[:300], 'the machine', ev)
json.dump(P, open(OUT, 'w'), ensure_ascii=False, indent=0)
c = collections.Counter(p['kind'] for p in P); print(len(P), dict(c))
by = collections.Counter((p['file']) for p in P if p['kind'] == 'sentence'); print(by.most_common(60))
