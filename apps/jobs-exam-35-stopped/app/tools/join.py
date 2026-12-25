#!/usr/bin/env python3
"""Joins the illustrator's folders to the app: python3 tools/join.py <views folder> [id or view ...]   (what has all four pictures; the rest is named)"""
import json, os, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
views, only = sys.argv[1], sys.argv[2:]
here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
scene = os.path.join(here, '../Claude-Brain/kits/look/scene.py')
todo = [('job/' + i) for i in sorted(os.listdir(views + '/job')) if os.path.isdir(f'{views}/job/{i}')] + ['worth', 'weeks', 'where']
# the grain of the chalk makes heavy files: a little more pressed than the tool does it by itself, WebP only as the spare for old browsers
SMALLER = """
import os, sys; sys.argv = sys.argv[1:]; sys.path.insert(0, os.path.dirname(sys.argv[0])); import scene
def save(im, path, q):
    big = im.width * im.height > 4e5
    im.save(path + '.avif', quality=q - 14 if big else q, speed=7); im.save(path + '.webp', quality=42 if big else q + 10, method=4)
    return os.path.getsize(path + '.avif')
scene.save = save; scene.main()"""
def one(k):
    src, to = f'{views}/{k}', f'{here}/site/img/{k}'
    if not all(os.path.exists(f'{src}/ground/{f}.png') for f in ('phone', 'desk')) or not os.path.exists(src + '/pieces/pieces.json') or not os.path.exists(src + '/desk.told.json'): return k + ': not drawn yet'
    os.makedirs(to, exist_ok=True)
    if k in ('worth', 'weeks'):  # these words the page sets by itself, each day anew
        note = json.load(open(src + '/pieces/pieces.json')); note['words'] = {n: v for n, v in note['words'].items() if n.split('.')[0] not in ('name', 'group', 'item')}; note['keep'] = {'phone': [36, 690], 'desk': [10, 890]}
        json.dump(note, open(src + '/pieces/pieces.json', 'w'), ensure_ascii=False)
    r = subprocess.run([sys.executable, '-c', SMALLER, scene, src, '--to', to], capture_output=True, text=True)
    if k.startswith('job/') and k != 'job/new':
        w = json.load(open(src + '/phone.told.json'))['W']; j = json.load(open(views + '/make/facts.json')); j = j[k[4:]] if isinstance(j, dict) else next(x for x in j if x['id'] == k[4:])
        json.dump({**{n: w[n]['text'] for n in ('way', 'water') if n in w}, 'drawn': {n: j[n] for n in ('from', 'to', 'homeDays', 'city')}}, open(to + '/spots.json', 'w'), ensure_ascii=False)
    else: shutil.copy(src + '/places.json', to + '/spots.json')
    for f in os.listdir(src):
        if f.startswith('joined-'): os.remove(f'{src}/{f}')
    return f'{k}: {r.returncode} ' + ' | '.join((r.stdout + r.stderr).strip().split('\n')[-3:])[:400]
with ThreadPoolExecutor(2) as ex:
    for line in ex.map(one, [k for k in todo if not only or k.split('/')[-1] in only]): print(line, flush=True)
