"""Two ways of asking the outside eye for one opening: alone, or with the best six beside it."""
import json, re
S = 'WORK/'
src = open(S + 'looks/run5.py').read(); END = re.search(r'^END = "(.*)"$', src, re.M).group(1)
T = {k: re.search(rf'^    "{k}": "(.*)" \+ END', src, re.M).group(1) + END for k in ('cards', 'stones', 'jobs')}
P = {'cards': S + 'lab3/cards/m/phone.png', 'stones': S + 'lab3/stones/m/phone.png', 'jobs': S + 'lab3/jobs/h/phone.png'}
EYE = S + 'wt-studio/.claude/agents/eye.md'; LEVEL = S + 'wt-studio/kits/look/level.jpg'
base = "Read {eye} first: you are that eye, everything in it is what you do.\n\nThe request, word for word: \"{t}\"\n\nThe picture: {p}. One opening alone: the first screen on the phone, in one hand, for seconds. Nothing else of the app exists yet.\n\nYour answer is what eye.md asks for with one opening alone, as text."
more = "\n\nOpen {l} as well, right after the picture: six first screens of other apps. The person who asked has seen them, and wants a first screen of their own that they would take before any of these. After your two lines and the marks say in one line before how many of the six they would take this one. Then the ten points, worst first: they say what the ones before it have and this one lacks, and each names what has to be drawn there instead, as a thing of this subject, never a thing of theirs."
jobs = []
for k in T:
    b = base.format(eye=EYE, t=T[k], p=P[k])
    jobs += [{'k': k + ' alone', 'p': b}, {'k': k + ' level', 'p': b + more.format(l=LEVEL)}]
open('eye.js', 'w').write("export const meta = { name: 'eye-with-the-best-beside', description: 'The outside eye alone against the outside eye with the six best pictures beside it, on three openings', phases: [{ title: 'Look' }] }\nconst J = " + json.dumps(jobs) + "\nphase('Look')\nreturn await parallel(J.map(j => () => agent(j.p, { label: j.k, phase: 'Look', agentType: 'reader', effort: 'medium' }).then(r => ({ k: j.k, r }))))\n")
print(len(jobs), {k: len(v) for k, v in T.items()})
