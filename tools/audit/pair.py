"""pair.py <name> <readers> <app>=<folder below shots2>:<folder below shots2> ...   two finished apps, the opening on the phone side by side as he saw them, for readers who choose.
Writes the composites, the key and a workflow script foren/pair-<name>.js."""
import json, os, random, sys
from PIL import Image
S = 'WORK/'; SH = S + 'looks/shots2/'
name, n = sys.argv[1], int(sys.argv[2]); rnd = random.Random(name)
REQ = json.load(open('BRAIN/evals/looks/requests.json'))
def request(app): return REQ['tasks'][app]['request']
D = S + f'foren/pairs/{name}'; os.makedirs(D, exist_ok=True); jobs = []; key = {}
for p in sys.argv[3:]:
    app, two = p.split('=', 1); a, b = two.split(':')
    pic = lambda f: Image.open(f if f.endswith(('.png', '.jpg')) else SH + f + '/phone-1.png').convert('RGB')
    for i in range(n):
        l, r = (a, b) if i % 2 == 0 else (b, a); h = 1500
        ims = [pic(x) for x in (l, r)]; ims = [x.resize((round(x.width * h / x.height), h), Image.LANCZOS) for x in ims]
        s = Image.new('RGB', (ims[0].width + ims[1].width + 60, h + 40), (22, 24, 28)); s.paste(ims[0], (20, 20)); s.paste(ims[1], (ims[0].width + 40, 20))
        f = f'{D}/{app}-{len(jobs):03d}.jpg'; s.save(f, quality=92); key[os.path.basename(f)] = dict(app=app, A=l, B=r)
        jobs.append(dict(file=f, app=app, request=request(app)))
json.dump(key, open(f'TRIALS/keys/pair-{name}.json', 'w'))
js = '''export const meta = { name: 'which-of-two', description: 'Fresh readers choose between two openings side by side, as he does on his phone', phases: [{ title: 'Choose' }] }
const JOBS = ''' + json.dumps(jobs, ensure_ascii=False) + ''';
const side = { type: 'object', required: ['which', 'by'], properties: { which: { type: 'string', enum: ['A', 'B', 'equal'] }, by: { type: 'integer', minimum: 0, maximum: 3, description: '0 equal, 1 a little, 2 clearly, 3 much' } } };
const SCHEMA = { type: 'object', required: ['first_glance', 'detail', 'creativity', 'execution', 'wants', 'why', 'worst_of_the_loser', 'best_of_the_winner'], properties: { first_glance: side, detail: side, creativity: side, execution: side, wants: side,
  why: { type: 'string', description: 'one sentence, in the words of somebody who is no designer' }, worst_of_the_loser: { type: 'string' }, best_of_the_winner: { type: 'string' } } };
const prompt = (j) => `Somebody asked for this, word for word:

"${j.request}"

They got two versions. ${j.file} shows the first screen of each on the phone, A on the left, B on the right. They look at it on their own phone: first both together for two seconds, then they zoom into one and the other. They are no designer. They love things that look as if a very good, creative team had made them by hand, with attention to every detail, true to the real thing and calm as a whole; they reject what looks generated, thin, flat or empty.

Open the picture with Read. Choose first as they would after two seconds (first_glance). Then look closely, part by part, at what is really drawn on each, and choose for detail (how much there is to discover, and how true it is), for creativity, for execution (how well idea and detail are carried out), and at last which of the two they would want. Say "equal" only when you really cannot choose. You do not know who made them; nothing on either is a hint.`;
phase('Choose');
const out = await parallel(JOBS.map((j, i) => () => agent(prompt(j), { label: `${j.app} ${i + 1}`, agentType: 'reader', effort: 'medium', schema: SCHEMA }).then((r) => ({ file: j.file.split('/').pop(), r }))));
return out.filter(Boolean);
'''
open(S + f'foren/pair-{name}.js', 'w').write(js); print(len(jobs), 'readers', S + f'foren/pair-{name}.js')
