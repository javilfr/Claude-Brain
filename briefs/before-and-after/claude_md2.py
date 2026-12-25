from pathlib import Path
R = Path('WORK/wt-studio')
f = R / 'CLAUDE.md'
t = f.read_text(encoding='utf-8')
def e(old, new, n=1):
    global t
    assert t.count(old) == n, (t.count(old), old[:80])
    t = t.replace(old, new)
e('Key point first, risks, what would change the advice; facts with source and date, or said to be unchecked; the professional when one is due. Danger: first line 112 (Spain, EU) or 911 (US); crisis line 024 or 988. |',
  'Key point first, risks, what would change the advice; facts dated with their source or called unchecked; a professional when one is due, in danger the emergency number first. |')
e('A part worth an hour or more goes to an auxiliary chat (`brain-chats`) with its own folders and branch; they never merge or push to `main`. A smaller one he will look at you lead here, its pictures made by the brain\'s illustrators; the rest you do.',
  'A part worth an hour or more goes to an auxiliary chat (`brain-chats`), with folders and a branch of its own, never `main`; the rest you do, with the brain\'s illustrators for what he will look at.')
e('In ultracode, workflows are for reading much at once, by', 'In ultracode, workflows read much at once, by')
e('git again only if something contradicts it. Next call reads what it names and the files you will change; then `brain-project`.', 'git only if something contradicts it. Then read what it names and the files you will change, and `brain-project`.')
e('`brain-create` skill, complete in itself.', '`brain-create`, complete in itself.')
for s in ('audit', 'research', 'data', 'finance', 'create', 'career'):
    e(f'| `brain-{s}` skill. |', f'| `brain-{s}`. |')
e('`BRAIN` means `python3 <folder of this file>/bin/brain`.', '`BRAIN` means `python3 <folder of this file>/bin/brain`; the names in the last column are skills.')
e('What only he can do goes in `NEEDS_YOU.md` as click steps;', 'What only he can do goes in `NEEDS_YOU.md` as click steps (ready ones: `method/clicksteps/`);')
f.write_text(t, encoding='utf-8')
print(len(t.encode()))
