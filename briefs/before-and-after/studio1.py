"""The studio way in every place that described the old way (one maker, drawn lots). Runs once, in wt-studio."""
import json
import re
import sys
from pathlib import Path

R = Path('WORK/wt-studio')
done = []


def edit(rel, *pairs):
    f = R / rel
    t = f.read_text(encoding='utf-8')
    for old, new in pairs:
        n = t.count(old)
        if n != 1:
            print(f'{rel}: {n} times: {old[:90]!r}')
            sys.exit(1)
        t = t.replace(old, new)
    f.write_text(t, encoding='utf-8')
    done.append(rel)


def bullet(text, start):
    """One bullet of a list, from its first words to the end of its line."""
    m = re.search(r'(?m)^' + re.escape(start) + r'.*$', text)
    if not m:
        print('no bullet', start[:60])
        sys.exit(1)
    return m.group(0)


# ---- brain-chats
f = R / '.claude/skills/brain-chats/SKILL.md'
t = f.read_text(encoding='utf-8')
new = {
    '- **A chat of its own** gets': '- **A chat of its own** gets every part that is independent, can be checked by itself and is worth an hour or more, or that he wants to talk to himself: as many chats as there are such parts. '
        'Where he will look at the part, its chat leads a small studio of its own (`.brain/look/README.md`): the illustrators, the eyes that choose, the last hour. '
        'It starts with 64,000 tokens before it has read a word of its brief, and pays for them again in every round.',
    '- **A smaller part that he will look at** goes': '- **A smaller part that he will look at** you lead here, as `brain-create` says, two at once at most: brief, three `illustrator`s in the background, choice, joining, each part in a folder of its own; '
        'while they draw you go on with the rest. When it stands, commit its folder by name, release, and give it its last hour. What has no look of its own goes to a `builder`, a small piece you do yourself.',
    '- **Finished parts that should look better** need': None,
    '- Settle here what decides the structure and the look': '- Settle here what decides the structure and the look, before anyone builds on it. A look that many chats will build on is chosen among pictures, never among plans: '
        'strangers who read plans picked no better than chance, among finished screens they were right in nine of ten pairs. So make that opening here as `brain-create` says: its three pictures are the choice, '
        'and you send him all three with the pick of the eyes; what he then calls good stands, whatever they said. Meanwhile open the chats that do not depend on it. A part with a look of its own makes its opening in its own chat.',
    '- Before any brief, one table of all parts': '- Before any brief, one table of all parts: its place or thing, its hand (`LOOK/hands.jpg` shows those there are), the COLOUR of its ground (measured in the subject itself, his photographs first), its loud thing. '
        'No two rows share one: in a real round two parts came out on the same salmon.',
}
for start, text in new.items():
    old = bullet(t, start)
    if text is None:  # the bullet on finished parts: only its first sentences and its place in brain-create change
        text = old.replace('need no chats and no new design (`brain-create`, "An app that stands already").',
                           'need no chats and no new design (`brain-create`, "An app that stands already"); one whose pictures are what is thin gets new ones there first.')
        assert text != old
    t = t.replace(old, text)
old = bullet(t, '   - **Decided**: each decision')
t = t.replace(old, '   - **Decided**: each decision with its reason, so nobody reopens it. For anything visible: the part\'s row of the table, the rows of its neighbours, what all parts share, and which pictures you want to see first. '
              'How it is made stands in the common brief: write no order of work of your own beside it (a round\'s own rules once said another one, and nobody showed his opening to a stranger). Do not design the part for them.')
f.write_text(t, encoding='utf-8')
done.append('brain-chats')

# ---- the common brief
edit('contract/template/.brain/chats/README.md',
     (bullet((R / 'contract/template/.brain/chats/README.md').read_text(encoding='utf-8'), '- **You build it yourself, and the drawing comes first.**'),
      '- **You lead it and build it yourself, and the pictures come first.** Detail, creativity and how well both are carried out decide: no picture is left out, made smaller or made simpler to save money or minutes. '
      'The illustrators, the eyes and the last hour that `.brain/look/README.md` asks for, the one look at your diff under "Finished", and no other helper: each starts by reading everything once more, '
      'and in one night the chats that worked with many of them cost five to ten times as much as those that worked alone. Only what is large, dull and independent (forty records to look up) goes to agents, one first, then at most four, '
      'and to more only while ultracode is switched on. Each has a kind, also in a workflow (`agentType`): `illustrator`, `reader`, `eye`, `guest`, `builder`, `reviewer`; one without carries all your tools, thinks as hard as you, '
      'and costs six times as much for the same finds. One message does all that needs no answer in between: write, build, photograph, and the look at the sheet. Nothing is read or looked at twice that has not changed.'),
     ('Anything he will look at is made as `.brain/look/README.md` says: read it before the first line of CSS or the first drawing. Conditions that stand in your brief were drawn for your part, so that no two parts look alike.',
      'Anything he will look at is made as `.brain/look/README.md` says: read it before the first line of CSS or the first drawing. The hand, the ground and the place that stand in your brief are yours alone: the other parts have others.'),
     ('It judges nothing: look as step 7 of "One screen" there says, at the sheet and at double-size crops of what is drawn, and repair what you would be ashamed of.',
      'It judges nothing: look at the sheet and at double-size crops of what is drawn, and repair what you would be ashamed of.'))

# ---- what travels into a project
edit('engine/contract.py',
     ('# names its faults, what shows the model its own handwriting and draws the lots, what puts photographs of things on one sheet.\n',
      '# names its faults, the hands an illustrator draws in, what puts photographs of things on one sheet, what joins a picture into a screen.\n'),
     ('                                        if (p.suffix in (".js", ".json", ".md") or p.name == "cut.py") and p.name not in ("choose.js", "package-lock.json")\n'
      '                                        and not {"node_modules", "out", ".dev"} & set(p.relative_to(LOOK).parts)}}\n'
      'LOTS = ".brain/lots.jsonl"  # the conditions drawn so far (kits/look/lot.js): a chat that draws must know what the others got\n',
      '                                        if p.suffix in (".js", ".json", ".md", ".py", ".jpg") and p.name not in ("choose.js", "package-lock.json", "measure.py")\n'
      '                                        and not {"node_modules", "out", ".dev", "show", "__pycache__"} & set(p.relative_to(LOOK).parts)}}\n'),
     ('for a in ("builder", "eye", "guest", "reader")}}', 'for a in ("builder", "eye", "guest", "illustrator", "reader", "reviewer")}}'),
     ('def kit_text(rel: str, source: Path) -> str:\n    """What one file of the kit says in a project: agents and the skill lose\n    their head, the skill also the parts between "main chat" and "end", and\n    the tools are named by their place there."""\n    text = c.read_text(source)\n',
      'def kit_text(rel: str, source: Path) -> str | bytes:\n    """What one file of the kit says in a project: agents and the skill lose\n    their head, the skill also the parts between "main chat" and "end", and\n    the tools are named by their place there. A picture comes as it is."""\n    if source.suffix == ".jpg":\n        return source.read_bytes()\n    text = c.read_text(source)\n'),
     ('GONE = (".brain/look/meter.js",)  # tools the brain once put into projects and gives no longer', 'GONE = (".brain/look/meter.js", ".brain/look/lot.js")  # tools the brain once put into projects and gives no longer'),
     ('def _create(path: Path, text: str, made: list[str], root: Path) -> None:\n    """Create a file only if it does not exist: init never overwrites."""\n    if not path.exists():\n        c.write_text(path, text)\n',
      'def _put(path: Path, what: str | bytes) -> None:\n    if isinstance(what, str):\n        c.write_text(path, what)\n        return\n    path.parent.mkdir(parents=True, exist_ok=True)\n    path.write_bytes(what)\n\n\n'
      'def _create(path: Path, text: str | bytes, made: list[str], root: Path) -> None:\n    """Create a file only if it does not exist: init never overwrites."""\n    if not path.exists():\n        _put(path, text)\n'),
     ('def _update(path: Path, text: str, changed: list[str], root: Path) -> None:\n    if c.read_text(path) != text:\n        c.write_text(path, text)\n',
      'def _update(path: Path, text: str | bytes, changed: list[str], root: Path) -> None:\n    there = c.read_text(path) if isinstance(text, str) else path.read_bytes() if path.is_file() else b""\n    if there != text:\n        _put(path, text)\n'))
edit('engine/chats.py', ('[FOLDER, *switched] + [f for f in (lessons.FILE, contract.LOTS) if (project / f).exists()]', '[FOLDER, *switched] + [f for f in (lessons.FILE,) if (project / f).exists()]'))

# ---- the check that sends a helper without a kind back
edit('.claude/hooks/named_helpers.py',
     ('"writer": "long prose", "maker": "makes what he will look at"}', '"writer": "long prose", "illustrator": "makes one picture he will look at"}'),
     ("{offer(['maker'])}. What he will look at is no work for a workflow: \"\n                   + (\"one `maker` makes it, started with the Agent tool.\" if \"maker\" in have else \"you make it yourself.\"))",
      "{offer(['illustrator'])}. What he will look at is no work for a workflow: \"\n                   + (\"`illustrator`s make its pictures, started with the Agent tool, and you join them.\" if \"illustrator\" in have else \"you make it yourself.\"))"))

# ---- lists of helpers
for d in sorted((R / 'evals/variants').glob('*/DELETE')):
    s = d.read_text(encoding='utf-8')
    if '.claude/agents/maker.md\n' in s:
        d.write_text(s.replace('.claude/agents/maker.md\n', '.claude/agents/illustrator.md\n'), encoding='utf-8')
edit('.claude-plugin/plugin.json', ('"./.claude/agents/maker.md"', '"./.claude/agents/illustrator.md"'))
edit('memory/models.json', ('    "maker": {"model": "opus", "effort": "medium", "fixed": true},\n', '    "illustrator": {"model": "opus", "effort": "high", "fixed": true},\n'))
edit('method/models.md', ('Eye, guest, maker and reader are fixed as well', 'Eye, guest, illustrator and reader are fixed as well'),
     (bullet((R / 'method/models.md').read_text(encoding='utf-8'), '| maker | Opus 5.6, medium |'),
      '| illustrator | Opus 5.6, high | One picture he will look at and nothing else; seven of them against everything built before: 22 of 22 comparisons won, $3 to $5 each without the hands of `kits/look/hands`, about a third with them (D-101) |'))
edit('tests/test_models.py', ('"maker": ("claude-opus-5-6", "medium")', '"illustrator": ("claude-opus-5-6", "high")'))
edit('tests/test_helpers.py', ('for a in ("reviewer (", "maker", "researcher ("):', 'for a in ("reviewer (", "illustrator", "researcher ("):'))

# ---- two repositories
s = (R / 'docs/TWO_REPOS.md').read_text(encoding='utf-8')
edit('docs/TWO_REPOS.md',
     (bullet(s, '| Somebody from outside looks at finished pictures |'),
      '| Pictures, and somebody from outside who looks at them | the chat starts its `illustrator`s, the `eye`, the `guest` and the last `builder` itself and wakes them with `SendMessage`: a helper has no helpers in a cloud chat | the same, with the kinds in the project\'s `.claude/agents/` |'),
     ('and `reader`, `eye`, `guest`, `builder` in the project\'s `.claude/agents/`', 'and `reader`, `eye`, `guest`, `builder`, `illustrator`, `reviewer` in the project\'s `.claude/agents/`'),
     ('- 24 December, live: in this chat a `maker` had no tool for starting helpers, though its file names one.', '- 24 December, live: in this chat a helper had no tool for starting helpers, though its file named one.'))

# ---- before and after: any picture of the same name in both folders
edit('kits/look/proof.js',
     ('''// Width to height of a PNG; any other picture counts as square.
function shape(f) {
  const b = Buffer.alloc(24);
  const d = fs.openSync(f, 'r');
  fs.readSync(d, b, 0, 24, 0);
  fs.closeSync(d);
  return b.toString('latin1', 12, 16) === 'IHDR' ? b.readUInt32BE(16) / b.readUInt32BE(20) : 1;
}''', '''// Width to height of a picture, out of its head: PNG, WebP, JPEG; any other counts as square.
function shape(f) {
  const b = fs.readFileSync(f);
  if (b.toString('latin1', 12, 16) === 'IHDR') return b.readUInt32BE(16) / b.readUInt32BE(20);
  if (b.toString('latin1', 0, 4) === 'RIFF') {
    const kind = b.toString('latin1', 12, 16);
    if (kind === 'VP8X') return (1 + b.readUIntLE(24, 3)) / (1 + b.readUIntLE(27, 3));
    if (kind === 'VP8L') return (1 + (b.readUInt32LE(21) & 0x3fff)) / (1 + ((b.readUInt32LE(21) >> 14) & 0x3fff));
    return (b.readUInt16LE(26) & 0x3fff) / (b.readUInt16LE(28) & 0x3fff);
  }
  if (b[0] === 0xff && b[1] === 0xd8)
    for (let i = 2; i < b.length - 9 && b[i] === 0xff; i += 2 + b.readUInt16BE(i + 2))
      if (b[i + 1] >= 0xc0 && b[i + 1] <= 0xcf && ![0xc4, 0xc8, 0xcc].includes(b[i + 1])) return b.readUInt16BE(i + 7) / b.readUInt16BE(i + 5);
  return 1;
}'''),
     ("// This tool's own pictures in a folder, view by view: the opening, then each page behind it or each named step, in the order they were taken. The dark: one of each view.\nfunction views(dir) {",
      "// The pictures in a folder, view by view: this tool's own, the opening, then each page behind it or each named step, in the order they were taken, one of each view in the dark;\n// and those of any other tool by their name, upright ones with the phone's, wide ones with the computer's.\nfunction views(dir) {"),
     ("    if (!kind) continue;\n    const key = `${(name || 'opening').replace(/-/g, ' ')}${dark ? ', dark' : ''}`;",
      "    if (!kind) {\n      if (!/\\.(png|webp|jpe?g)$/i.test(f) || /^(sheet|pairs|small|words)\\b/.test(f)) continue;\n      found[shape(path.join(dir, f)) > 1 ? 'wide' : 'phone'].set(f.replace(PICTURE, ''), [path.join(dir, f)]);\n      continue;\n    }\n    const key = `${(name || 'opening').replace(/-/g, ' ')}${dark ? ', dark' : ''}`;"),
     ("const PICTURE = /\\.(png|jpe?g|webp|svg|gif|avif)$/i;", "const PICTURE = /\\.(png|jpe?g|webp|svg|gif|avif)$/i;\nconst OWN = /^(phone|wide)(-dark)?-\\d+(-.+)?\\.(png|webp)$/; // a picture this tool took"),
     ("stop(`${d} holds no picture this tool took (phone-1.png, wide-1.png)`)", "stop(`${d} holds no picture that could stand beside another`)"),
     ("      const same = young[kind].has(k) ? k : k.endsWith(', dark') ? undefined : left.find((x) => !x.endsWith(', dark'));",
      "      const same = young[kind].has(k) ? k : k.endsWith(', dark') || !OWN.test(path.basename(was[0])) ? undefined : left.find((x) => !x.endsWith(', dark') && OWN.test(path.basename(young[kind].get(x)[0])));"))

# ---- the last hour
edit('kits/look/hour.md',
     (' You did not make it. You have the list', ' You have the list'),
     ('A thing that is wrong is drawn anew, from the features by which its lovers know it, not patched.',
      'A thing that is wrong is drawn anew, from the features by which its lovers know it, not patched. Where a program beside the app made the picture, it is repaired there, in its hand, and joined again (`python3 LOOK/scene.py`).'),
     ('Look at the sheets and at crops at double size of every repaired place. Repair what broke or still stands on the lists, one more sheet, stop.',
      'Look at the sheets and at crops at double size of every repaired place. Repair what broke or still stands on the lists; between two repairs `node LOOK/see.js` photographs only the views you name. After the last change of all one more run of `proof.js`, and look at that sheet: then stop.'),
     ('What worked still works, no fact and no number has changed, and it opens', 'What worked still works, no fact and no number has changed or gone, and it opens'))

# ---- what the model does by itself
j = json.loads((R / 'kits/look/taken.json').read_text(encoding='utf-8'))
def line(part, old, new):
    hit = [k for k, x in enumerate(j[part]) if old in x]
    assert len(hit) == 1, (old, len(hit))
    j[part][hit[0]] = j[part][hit[0]].replace(old, new)
line('hand', 'Instead: marks follow the form, crowd in the shadow, stop in the light, and some ground stays bare.', 'Instead: marks follow the form, crowd in the shadow, grow few and faint in the light, and lie close in tone on quiet ground.')
line('hand', 'Instead: one loud place, less contrast elsewhere, one area truly empty.', 'Instead: one loud place, less contrast elsewhere, one large still area whose own marks are so close in tone that it lies calm.')
j['hand'].insert(2, 'leaves the largest surface flat, water, sky, wall, cloth, sand, land, and puts its work into the things upon it (25 of 40 builds of 22 to 24 December). Instead: that surface first, made of its own marks, light and depth, until it could hang by itself.')
(R / 'kits/look/taken.json').write_text(json.dumps(j, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
edit('kits/look/measure.py', ('which lot.js prints above every draw. Run it', 'against which an illustrator holds the first sketch (picture.md). Run it'))
edit('kits/look/picture.md',
     ('Under it the hardest thing somebody would say who has seen ten thousand generated pictures. Then the better idea that answers it. That one you draw.',
      'Under it the hardest thing somebody would say who has seen ten thousand generated pictures (`taken.json` lists what you design and draw when nobody stops you). Then the better idea that answers it. That one you draw.'))
print('done', done)
