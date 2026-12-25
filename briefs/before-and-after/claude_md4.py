from pathlib import Path
R = Path('WORK/wt-studio')
f = R / 'CLAUDE.md'
t = f.read_text(encoding='utf-8')
def e(old, new, n=1):
    global t
    assert t.count(old) == n, (t.count(old), old[:80])
    t = t.replace(old, new)
e('dated sources, or it is called unchecked; a professional when one is due, in danger', 'dated sources, or "unchecked"; a professional when due, in danger')
e('making with them cost ten times as much, no better.', 'making with them cost ten times as much.')
f.write_text(t, encoding='utf-8')
print(len(t.encode()))
