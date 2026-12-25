"""The outside eye on three small studies, before anything is finished: does it say at once what the eye says on the finished picture?"""
import json, re
S = 'WORK/'
src = open(S + 'looks/run5.py').read(); END = re.search(r'^END = "(.*)"$', src, re.M).group(1)
T = {k: re.search(rf'^    "{k}": "(.*)" \+ END', src, re.M).group(1) + END for k in ('cards', 'stones', 'jobs')}
P = {'cards': 'cards/m', 'stones': 'stones/m', 'jobs': 'jobs/h'}
base = """You have led design for twenty years and know the subject of this request by heart. Somebody asked a studio for an app:

"{t}"

{p} shows three rough little studies side by side for its first screen on the phone, held in one hand, for seconds. They are only blocked in: plain masses, no detail yet, that is meant so. One of them will be finished by a very good illustrator over the next quarter of an hour; every tree, hand and card will then be drawn with great care, so say nothing about how roughly they are drawn. Now, and only now, the picture itself can still be changed for nothing: what is large, what is there at all, from where one looks, where the light comes from.

Open it with Read, and answer in under 1,500 characters:
1. Which of the three (left, middle, right) becomes the screen this person would show to somebody, and why in one sentence.
2. For that one, with its words covered: what is it, after two seconds? Is it this app and no other?
3. What is the one thing one would remember of it? If there is none, or several of the same weight: what has to grow, and what has to go.
4. What was asked for and is nowhere to be seen there; as which thing of that place could it stand there?
5. What is wrong with where one looks from, the sizes of things against the person, and the light.
6. What of the other two belongs into it."""
jobs = [{'k': k, 'p': base.format(t=T[k], p=S + 'lab3/' + P[k] + '/studies.jpg')} for k in T]
open('early.js', 'w').write("export const meta = { name: 'eye-on-three-studies', description: 'A fresh look at three rough studies before one of them is finished', phases: [{ title: 'Look' }] }\nconst J = " + json.dumps(jobs) + "\nphase('Look')\nreturn await parallel(J.map(j => () => agent(j.p, { label: j.k, phase: 'Look', agentType: 'reader', effort: 'medium' }).then(r => ({ k: j.k, r }))))\n")
print(len(jobs))
