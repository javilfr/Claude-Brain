"""pair2.py <name> <readers> <app>:<view>=<pictures a>|<pictures b> ...   like pair.py, for any view of two finished apps.
view: phone, inside, night (side by side), desk (one above the other), all (several pictures each, comma separated, one row above the other).
A picture is a file or <folder below shots2>/<name>. Writes composites, key and foren/pair-<name>.js; read with pairsum.py."""
import json, os, random, sys
from PIL import Image
S = 'WORK/'; SH = S + 'looks/shots2/'
name, n = sys.argv[1], int(sys.argv[2])
REQ = json.load(open('BRAIN/evals/looks/requests.json'))['tasks']
D = S + f'foren/pairs/{name}'; os.makedirs(D, exist_ok=True); jobs, key = [], {}
WHAT = {'phone': 'shows the first screen of each on the phone, A on the left, B on the right',
        'inside': 'shows one page behind the first screen of each, on the phone, A on the left, B on the right',
        'night': 'shows the first screen of each on the phone after dark, A on the left, B on the right',
        'desk': 'shows the first screen of each on the computer, A above, B below',
        'all': 'shows the same screens of each, A in the upper row, B in the lower row: the first screen on the phone, pages behind it, and the computer'}
HOW = {'desk': 'They sit before their computer and have minutes', 'all': 'They go through all of it on their phone and at the computer'}
def pic(f):
    f = f if f.startswith('/') else SH + f
    return Image.open(f if f.endswith(('.png', '.jpg')) else f + '.png').convert('RGB')
def fit(im, h=None, w=None):
    return im.resize((round(im.width * h / im.height), h) if h else (w, round(im.height * w / im.width)), Image.LANCZOS)
def row(files, h):
    ims = [fit(pic(f), h=h) for f in files]; o = Image.new('RGB', (sum(i.width for i in ims) + 14 * (len(ims) - 1), h), (22, 24, 28)); x = 0
    for i in ims: o.paste(i, (x, 0)); x += i.width + 14
    return o
for p in sys.argv[3:]:
    head, two = p.split('=', 1); app, view = head.split(':'); a, b = two.split('|')
    for i in range(n):
        l, r = (a, b) if i % 2 == 0 else (b, a)
        if view in ('phone', 'inside', 'night'):
            ims = [fit(pic(x), h=1500) for x in (l, r)]; s = Image.new('RGB', (ims[0].width + ims[1].width + 60, 1540), (22, 24, 28)); s.paste(ims[0], (20, 20)); s.paste(ims[1], (ims[0].width + 40, 20))
        else:
            ims = [fit(pic(x), w=1700) for x in (l, r)] if view == 'desk' else [row(x.split(','), 900) for x in (l, r)]
            w = max(i.width for i in ims); s = Image.new('RGB', (w + 40, ims[0].height + ims[1].height + 70), (22, 24, 28)); s.paste(ims[0], (20, 20)); s.paste(ims[1], (20, ims[0].height + 50))
        f = f'{D}/{app}-{view}-{len(jobs):03d}.jpg'; s.save(f, quality=92); key[os.path.basename(f)] = dict(app=f'{app} {view}', A=l, B=r)
        jobs.append(dict(file=f, app=f'{app} {view}', request=REQ[app]['request'], what=WHAT[view], how=HOW.get(view, 'They look at it on their own phone')))
json.dump(key, open(f'TRIALS/keys/pair-{name}.json', 'w'))
js = '''export const meta = { name: 'which-of-two', description: 'Fresh readers choose between two versions of one app, a view at a time', phases: [{ title: 'Choose' }] }
const JOBS = ''' + json.dumps(jobs, ensure_ascii=False) + ''';
const side = { type: 'object', required: ['which', 'by'], properties: { which: { type: 'string', enum: ['A', 'B', 'equal'] }, by: { type: 'integer', minimum: 0, maximum: 3, description: '0 equal, 1 a little, 2 clearly, 3 much' } } };
const SCHEMA = { type: 'object', required: ['first_glance', 'detail', 'creativity', 'execution', 'wants', 'why', 'worst_of_the_loser', 'best_of_the_winner', 'worst_of_the_winner'], properties: { first_glance: side, detail: side, creativity: side, execution: side, wants: side,
  why: { type: 'string', description: 'one sentence, in the words of somebody who is no designer' }, worst_of_the_loser: { type: 'string' }, best_of_the_winner: { type: 'string' }, worst_of_the_winner: { type: 'string' } } };
const prompt = (j) => `Somebody asked for this, word for word:

"${j.request}"

They got two versions. ${j.file} ${j.what}. ${j.how}: first both together for two seconds, then they zoom into one and the other. They are no designer. They love things that look as if a very good, creative team had made them by hand, with attention to every detail, true to the real thing and calm as a whole; they reject what looks generated, thin, flat or empty.

Open the picture with Read. Choose first as they would after two seconds (first_glance). Then look closely, part by part, at what is really drawn on each, and choose for detail (how much there is to discover, and how true it is), for creativity, for execution (how well idea and detail are carried out), and at last which of the two they would want. Say "equal" only when you really cannot choose. You do not know who made them; nothing on either is a hint.`;
phase('Choose');
const out = await parallel(JOBS.map((j, i) => () => agent(prompt(j), { label: `${j.app} ${i + 1}`, agentType: 'reader', effort: 'medium', schema: SCHEMA }).then((r) => ({ file: j.file.split('/').pop(), r }))));
return out.filter(Boolean);
'''
open(S + f'foren/pair-{name}.js', 'w').write(js); print(len(jobs), 'readers', S + f'foren/pair-{name}.js')
