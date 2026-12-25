import json,os,glob
L='TRIALS/looks/'; SH='WORK/looks/shots2/'
B=[('exam-19-stones-maker','ex19-stones-maker'),('exam-8-stones-newest','ex8m-stones-newest'),('exam-21-stones-maker','ex21-stones-maker'),('exam-14-stones-maker','ex14-stones-maker'),('exam-13-stones-lean-','ex13-stones-lean'),
('exam-8-jobs-newest','ex8-jobs-newest'),('exam-17-jobs-maker','ex17-jobs-maker'),('exam-21-jobs-maker','ex21-jobs-maker'),('exam-22-jobs-maker','ex22-jobs-maker'),('exam-13-jobs-lean-','ex13-jobs-lean'),
('exam-17-cards-maker','ex17-cards-maker'),('exam-22-cards-maker','ex22-cards-maker'),('exam-8-cards-newest','ex8-cards-newest'),
('exam-21-closed-maker','ex21-closed-maker'),('exam-18-closed-maker','ex18-closed-maker'),('exam-8-closed-newest','ex8-closed-newest'),
('exam-15-photos-maker','ex15-photos-maker'),('exam-18-photos-maker','ex18-photos-maker')]
J=[]
for b,s in B:
    d=sorted(glob.glob(L+b+'*/main')); assert d,b; assert os.path.isdir(SH+s),s
    J.append(dict(name=s,dir=d[0],shots=SH+s,pics=sorted(os.path.basename(p) for p in glob.glob(SH+s+'/*.png'))[:14]))
js='''export const meta = { name: 'harvest-of-techniques', description: 'Which drawing functions the best builds wrote, which of them serve any subject, and what came out crude for want of one', phases: [{ title: 'Read' }] }
const JOBS = '''+json.dumps(J)+''';
const S = { type: 'object', required: ['machinery_chars', 'content_chars', 'functions', 'crude', 'saved'], properties: {
  machinery_chars: { type: 'integer', description: 'characters of drawing code that knows nothing of this subject (noise, polygons, stitches, paper shadows, water, light, type in the hand, scatter)' },
  content_chars: { type: 'integer', description: 'characters of drawing code that is about this subject' },
  functions: { type: 'array', maxItems: 14, items: { type: 'object', required: ['file', 'line', 'name', 'chars', 'what', 'general', 'looks', 'seen', 'needs'], properties: {
    file: { type: 'string' }, line: { type: 'integer' }, name: { type: 'string' }, chars: { type: 'integer' },
    what: { type: 'string', description: 'what it draws and by which trick, one or two sentences' },
    general: { type: 'integer', minimum: 0, maximum: 3, description: '3 works for any subject as it stands, 2 after small changes, 1 only for kin, 0 only here' },
    looks: { type: 'integer', minimum: 1, maximum: 5, description: 'how convincing its result looks in the pictures, 5 as if made by hand by somebody very good' },
    seen: { type: 'string', description: 'picture and place where one sees it' },
    needs: { type: 'string', description: 'the other functions and data it needs' } } } },
  crude: { type: 'array', maxItems: 8, items: { type: 'object', required: ['thing', 'seen', 'why'], properties: { thing: { type: 'string' }, seen: { type: 'string' }, why: { type: 'string', description: 'why it came out crude, from the code' } } } },
  saved: { type: 'string', description: 'if a good library of techniques had been there, what would this maker not have had to write, and what would it have drawn with the characters it saved' } } };
const prompt = (j) => `A program for the phone and the computer was drawn by code. Its folder: ${j.dir} (its own code; leave out node_modules, .brain and font files). Photographs of the finished app: ${j.shots}/ with ${j.pics.join(', ')}.

First open phone-1.png, desk-1.png and three or four others of the pictures and look closely at how things are drawn. Then read all the drawing code, whole.

I am looking for techniques that would serve somebody who draws quite another subject: a way to lay thread, card, ink lines, felt, leather, water with reflections, pebbles under water, foliage, clouds, light and shadow, tiles, lettering in the material, a scatter without repetition, contour or hatch along the form, relief from heights. Name the functions that carry the look of these pictures, best first, with their exact place, their size, the trick each uses, what it needs, how convincing the result is in the pictures (be strict: 5 only if a very good illustrator or craftsman could have made it), and how far it would serve another subject. Then name what came out crude or generic in the pictures, with the reason you find in the code (for instance: one shape stamped ten times, an ellipse for a head, a gradient for a sky). Judge what you see, not what the comments promise.`;
phase('Read');
const out = await parallel(JOBS.map((j) => () => agent(prompt(j), { label: j.name, agentType: 'reader', effort: 'medium', schema: S }).then((r) => ({ name: j.name, dir: j.dir, r }))));
return out.filter(Boolean);
'''
open('WORK/foren/harvest.js','w').write(js); print(len(J))
