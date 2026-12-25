from pathlib import Path
R = Path('WORK/wt-studio')
f = R / 'CLAUDE.md'
t = f.read_text(encoding='utf-8')
def e(old, new, n=1):
    global t
    assert t.count(old) == n, (t.count(old), old[:80])
    t = t.replace(old, new)
e('facts dated with their source or called unchecked; a professional when one is due, in danger the emergency number first. |', 'dated sources, or it is called unchecked; a professional when one is due, in danger the emergency number first. |')
e('; the names in the last column are skills.', '; `brain-…` is a skill.')
e('Before sending: `method/dod/writing-or-translation.md`.', 'Last: `method/dod/writing-or-translation.md`.')
e('Anything he will look at or call by name: names, icons, palettes, layouts', 'Anything he will look at: layouts, icons, palettes; names')
e('Before work of more than a few minutes two sentences on what you will do;', 'Before work of more than a few minutes two sentences on it;')
e('naming the unchecked; it ends the turn, and a background call wakes you for the work.', 'naming the unchecked; then end the turn, a background call wakes you.')
e('A question that needs reading several files', 'A question over several files')
e('Something that was running is down or misconfigured', 'Something running is down or misconfigured')
e('Taste: numbered pictures with your pick. Go on. Never', 'Taste: numbered pictures with your pick. Never')
e('Any question answerable in a few lines, any topic', 'Any question answerable in a few lines')
f.write_text(t, encoding='utf-8')
print(len(t.encode()))
