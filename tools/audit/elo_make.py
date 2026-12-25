"""elo_make.py <name> <comparisons per opening>: openings of all builds, also of different apps, two by two beside each other; who looks more like made by a great team"""
import json, os, random, sys, glob
from PIL import Image
S='WORK/'; SH=S+'looks/shots2/'; name,k=sys.argv[1],int(sys.argv[2]); rnd=random.Random(name)
REQ=json.load(open('BRAIN/evals/looks/requests.json'))['tasks']
F=[]
for a in ('cards','jobs','photos','closed','stones'):
    m='ex8m' if a=='stones' else 'ex8'
    F+= [f'{m}-{a}-{w}' for w in ('newest','today','without')]
    F+= [os.path.basename(x) for x in sorted(glob.glob(SH+f'ex1[3-9]-{a}-*')+glob.glob(SH+f'ex2[0-9]-{a}-*'))]
F=[f for f in F if os.path.exists(SH+f+'/phone-1.png')]
print(len(F),F)
app=lambda f:f.split('-')[1]
best=None
for t in range(300):
    c={f:0 for f in F}; P=[]; seen=set(); ok=True
    while min(c.values())<k:
        a=min(F,key=lambda f:(c[f],rnd.random())); cand=[f for f in F if f!=a and frozenset((a,f)) not in seen]
        b=min(cand,key=lambda f:(c[f],rnd.random())); seen.add(frozenset((a,b))); P.append((a,b)); c[a]+=1; c[b]+=1
    if best is None or len(P)<len(best): best=P
P=best; D=S+f'foren/pairs/{name}'; os.makedirs(D,exist_ok=True); jobs=[]; key={}; cache={}
def pic(f):
    if f not in cache:
        i=Image.open(SH+f+'/phone-1.png').convert('RGB'); cache[f]=i.resize((round(i.width*1400/i.height),1400),Image.LANCZOS)
    return cache[f]
for n,(a,b) in enumerate(P):
    if rnd.random()<.5: a,b=b,a
    x,y=pic(a),pic(b); s=Image.new('RGB',(x.width+y.width+60,1440),(22,24,28)); s.paste(x,(20,20)); s.paste(y,(x.width+40,20)); f=f'{D}/{n:03d}.jpg'; s.save(f,quality=90)
    key[f'{n:03d}.jpg']=dict(A=a,B=b); jobs.append(dict(file=f,a=REQ[app(a)]['request'],b=REQ[app(b)]['request'],same=app(a)==app(b)))
json.dump(key,open(f'TRIALS/keys/elo-{name}.json','w'))
js='''export const meta = { name: 'which-was-made-by-hand', description: 'Openings of all recorded builds two by two, also of different apps: a scale that does not depend on marks', phases: [{ title: 'Choose' }] }
const JOBS = '''+json.dumps(jobs,ensure_ascii=False)+''';
const side = { type: 'object', required: ['which', 'by'], properties: { which: { type: 'string', enum: ['A', 'B', 'equal'] }, by: { type: 'integer', minimum: 0, maximum: 3, description: '0 equal, 1 a little, 2 clearly, 3 much' } } };
const SCHEMA = { type: 'object', required: ['detail', 'creativity', 'execution', 'whole', 'why'], properties: { detail: side, creativity: side, execution: side, whole: side, why: { type: 'string', description: 'one sentence' } } };
const prompt = (j) => (j.same ? `Somebody asked for this and got two versions:

"${j.a}"

` : `Two people each asked for an app.
A was asked for with these words: "${j.a}"
B was asked for with these words: "${j.b}"

`) + `${j.file} shows the first screen on the phone, A on the left, B on the right. Open it with Read. You do not know who made them; nothing on either is a hint.

Judge as somebody who is no designer but loves things that look as if a very good, creative team had made them by hand, with attention to every detail, true to the real thing and calm as a whole, and who rejects what looks generated, thin, flat or empty. First two seconds for both, then look closely, part by part, at what is really drawn on each.
` + (j.same ? '' : `The subjects differ, and that does not count, nor does which app you would rather have: only how well each was made for what was asked.
`) + `Choose for detail (how much there is to discover, and how true), for creativity, for execution (how well idea and detail are carried out), and at last which of the two is the better work as a whole. "equal" only if you really cannot choose.`;
phase('Choose');
const out = await parallel(JOBS.map((j, i) => () => agent(prompt(j), { label: `pair ${i + 1}`, agentType: 'reader', effort: 'medium', schema: SCHEMA }).then((r) => ({ file: j.file.split('/').pop(), r }))));
return out.filter(Boolean);
'''
open(S+f'foren/elo-{name}.js','w').write(js); print(len(jobs),'pairs, same app in',sum(j['same'] for j in jobs))
