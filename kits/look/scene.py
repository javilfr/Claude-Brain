#!/usr/bin/env python3
"""Makes the illustrator's folder into a screen: small files, and one map of what lies where, for scene.js.

  python3 scene.py <the illustrator's folder> --to <app>/img/lake

reads  phone.png  desk.png               the whole picture as it stands before anybody touches it: what the joined screen is held against
       ground/phone.png  ground/desk.png  the same without the pieces that live and without words that change; missing, the whole picture is the ground
       pieces/phone/<name>.<state>.png    a picture of the full size, clear but for this one piece with its shadow; `<name>.<state>.2.png`, `.3.png`:
                                          more prints of the same, shown in turn, for what stirs. desk/ the same way
       -night after phone or desk         the same by night: phone-night.png, ground/phone-night.png, pieces/phone-night/
       pieces/pieces.json                 {"keep": {"phone": [50, 690]},                  what may not be cut, from .. to, in points from the top; a picture
                                                                                          longer than any screen needs none: one scrolls to its foot
                                           "stone-1": {"says": "the green stone, flat and light", "over": 3, "first": "lying"},
                                           "splash": {"says": "a splash", "over": 4, "first": null},       null: not there until the app shows it
                                           "words": {"line": {"phone": [24, 118, 342], "desk": [90, 210, 420], "font": "Alegreya Sans", "weight": 600,
                                                              "size": 19, "colour": "#17324a", "night": "#e9e2cf", "align": "left"}}}
writes scene.json, every picture as .avif and .webp, and the small ones of each form together in <form>.json. Sizes are points: the phone's picture is 390 wide at three pixels each, the desk's 1440 at two.
It says how large each file is, where a piece does not lie in the joined screen as it lies in the whole picture, and what a thumb cannot hit.
"""
import argparse, base64, io, json, os, re, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image

WIDE = {'phone': 390, 'desk': 1440}
AIR = 12  # points between the edge of a window and a thing that has to be seen whole
CELL = 6  # points: how finely a finger's place on a piece is known
SMALL = 7000  # bytes: a smaller piece travels with the others in one file, a number, a ring, a stone in flight


def near_the_cut(view, words, form):
    """What a low window would cut by a hair: large things and words that begin just above "keep", or end just at its foot. Whatever reaches further out was meant to be cut."""
    a, b = view['keep']
    for name, it in view['pieces'].items():
        x, y, w, h = it['states'][it['first'] or next(iter(it['states']))][0]['at']
        if it['first'] is not None and w * h > 6000:
            yield name, y, y + h
    for name, w in words.items():
        at = w.get(form) or w.get(form.split('-')[0]) if isinstance(w, dict) else None
        if at:
            yield f'the words "{name}"', at[1], at[1] + 1.25 * (at[3] if len(at) > 3 else w.get('size', 17))


def cut(view, words, form):
    a, b = view['keep']
    return [n for n, y, z in near_the_cut(view, words, form) if a - 40 < y < a + AIR / 2 < z or y < b - AIR / 2 < z <= b + AIR]


def whole_things(view, words, form):
    (a, b), names = view['keep'], cut(view, words, form)
    for n, y, z in near_the_cut(view, words, form):
        if n in names:
            if a - 40 < y < view['keep'][0] + AIR / 2:
                a = min(a, max(0, round(y - AIR, 1)))
            if view['keep'][1] - AIR / 2 < z <= view['keep'][1] + AIR:
                b = max(b, min(view['size'][1], round(z + AIR, 1)))
    return a, b


def save(im, path, q):
    im.save(path + '.avif', quality=q, speed=6)
    im.save(path + '.webp', quality=q + 20, method=5)
    return os.path.getsize(path + '.avif')


def hexa(row):
    return '#%02x%02x%02x' % tuple(int(round(v)) for v in row)


def mask(alpha, k):
    """Where the thing itself is, not its shadow: rows of cells as whole numbers."""
    c = max(1, int(round(CELL * k)))
    h, w = alpha.shape
    H, W = -(-h // c), -(-w // c)
    a = np.zeros((H * c, W * c), np.float32)
    a[:h, :w] = alpha > 150
    cells = a.reshape(H, c, W, c).mean((1, 3)) > .3
    return [W, [format(int(''.join('1' if v else '0' for v in r), 2), 'x') for r in cells]]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('folder'), ap.add_argument('--to', required=True)
    o = ap.parse_args()
    src, to = o.folder, o.to
    os.makedirs(to, exist_ok=True)
    note = {}
    p = os.path.join(src, 'pieces', 'pieces.json')
    if os.path.exists(p):
        note = json.load(open(p, encoding='utf-8'))
    keep, words = note.pop('keep', {}), note.pop('words', {})
    out, jobs, trouble, seen = {'words': words}, [], [], set()
    for form in ('phone', 'desk', 'phone-night', 'desk-night'):
        whole = os.path.join(src, form + '.png')
        ground = os.path.join(src, 'ground', form + '.png')
        base = ground if os.path.exists(ground) else whole
        if not os.path.exists(base):
            continue
        im = Image.open(base).convert('RGB')
        k = im.width / WIDE[form.split('-')[0]]
        size = [WIDE[form.split('-')[0]], round(im.height / k, 2)]
        a = np.asarray(im, np.float32)
        band = max(1, int(3 * k))
        t = im.resize((36, max(1, round(36 * im.height / im.width))), Image.LANCZOS)
        b = io.BytesIO()
        t.save(b, 'WEBP', quality=60)
        view = out[form] = {'size': size, 'keep': keep.get(form) or keep.get(form.split('-')[0]) or [0, size[1]], 'file': form,
                            'top': hexa(np.median(a[:band].reshape(-1, 3), 0)), 'bottom': hexa(np.median(a[-band:].reshape(-1, 3), 0)),
                            'tiny': 'data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode(), 'pieces': {}}
        jobs.append((form, im, 58, None))
        joined = im.convert('RGBA')
        there = os.path.join(src, 'pieces', form)
        files = sorted(os.listdir(there)) if os.path.isdir(there) else []
        order = {}
        for f in files:
            m = re.fullmatch(r'([\w-]+)\.([\w-]+?)(?:\.(\d+))?\.png', f)
            if not m:
                trouble.append(f'{form}/{f}: the name is not <name>.<state>.png')
                continue
            name, state, n = m[1], m[2], int(m[3] or 1)
            q = Image.open(os.path.join(there, f)).convert('RGBA')
            if q.size != im.size:
                trouble.append(f'{form}/{f} is {q.size[0]} x {q.size[1]}, the picture is {im.size[0]} x {im.size[1]}')
                continue
            box = q.getchannel('A').point(lambda v: 255 if v > 6 else 0).getbbox()
            if not box:
                trouble.append(f'{form}/{f} is empty')
                continue
            box = (max(0, box[0] - 2), max(0, box[1] - 2), min(q.width, box[2] + 2), min(q.height, box[3] + 2))
            c = q.crop(box)
            al = np.asarray(c.getchannel('A'))
            w = note.get(name, {})
            it = view['pieces'].setdefault(name, {'says': w.get('says', ''), 'over': w.get('over', 1), 'first': w.get('first', ''), 'states': {}})
            file = f'{form}-{name}.{state}' + (f'.{n}' if n > 1 else '')
            it['states'].setdefault(state, []).append({'file': file, 'at': [round(box[0] / k, 2), round(box[1] / k, 2), round(c.width / k, 2), round(c.height / k, 2)], 'mask': mask(al, k)})
            jobs.append((file, c, 62, (form, name)))
            if n == 1:
                order.setdefault(name, []).append((state, c, box[:2]))
            seen.add(name)
        for name, it in view['pieces'].items():
            if it['first'] is not None and it['first'] not in it['states']:
                it['first'] = 'rest' if 'rest' in it['states'] else next(iter(it['states']))
            if not it['says']:
                trouble.append(f'{form}: {name} has no "says" in pieces.json: what is it for somebody who cannot see it?')
        for name in sorted(order, key=lambda n: view['pieces'][n]['over']):
            for state, c, at in order[name]:
                if state == view['pieces'][name]['first']:
                    joined.alpha_composite(c, at)
        if base == ground and os.path.exists(whole):
            w = np.asarray(Image.open(whole).convert('RGB'), np.float32)
            if w.shape == a.shape:
                j = np.asarray(joined.convert('RGB'), np.float32)
                c = max(1, int(24 * k))
                d = np.abs(w - j).mean(2)
                H, W = d.shape[0] // c, d.shape[1] // c
                d = d[:H * c, :W * c].reshape(H, c, W, c).mean((1, 3))
                bad = [(d[y, x], x, y) for y, x in zip(*np.where(d > 14))]
                if bad:
                    v, x, y = max(bad)
                    trouble.append(f'{form}: joined again it is not the whole picture in {len(bad)} of {H * W} places of 24 points, most at {x * 24 + 12}, {y * 24 + 12} (words that change left out of the ground are fine)')
            else:
                trouble.append(f'{form}: ground and whole picture have two sizes')
            joined.convert('RGB').resize((im.width // 2, im.height // 2), Image.LANCZOS).save(os.path.join(src, f'joined-{form}.jpg'), quality=88)
        a_, b_ = whole_things(view, words, form)
        if view['size'][1] > view['size'][0] * (.8 if form.startswith('desk') else 2.4):  # a page: scene.js cuts nothing of it
            view['keep'] = [0, view['size'][1]]
            continue
        if [a_, b_] != view['keep']:
            trouble.append(f'{form}: "keep" would have cut {" and ".join(cut(view, words, form))}: it goes from {a_} to {b_} now')
            view['keep'] = [a_, b_]
        if form.startswith('phone') and (b_ - a_) > 700:
            trouble.append(f'{form}: {round(b_ - a_)} points may not be cut; a phone in Safari shows about 700 at once: say in "keep" what truly has to be seen')
    for day, form in (('phone', 'phone-night'), ('desk', 'desk-night')):  # without pieces of its own the night borrows those of the day
        if day in out and form in out:
            lent = [n for n in out[day]['pieces'] if n not in out[form]['pieces']]
            out[form]['pieces'].update({n: out[day]['pieces'][n] for n in lent})
            if lent:
                trouble.append(f'{form}: {", ".join(lent)} as by day, no picture of them after dark')
    if 'phone' in out and 'desk' in out:
        a, b = (set(out[f]['pieces']) for f in ('phone', 'desk'))
        for form, lost in (('desk', a - b), ('phone', b - a)):
            if lost:
                trouble.append(f'{form}: no picture of {", ".join(sorted(lost))}, which the other one has: nothing to tap there')
    for name in sorted(set(note) - seen):
        trouble.append(f'{name} stands in pieces.json, but there is no picture of it')
    if len(out) == 1:
        sys.exit(f'no phone.png in {src}')
    with ThreadPoolExecutor(3) as ex:
        sizes = list(ex.map(lambda j: (j[0], save(j[1], os.path.join(to, j[0]), j[2])), jobs))
    for form in [f for f in out if f != 'words']:
        pack = {}
        for file, *_ in jobs:
            p = os.path.join(to, file)
            if re.match(form + r'-(?!night)', file) and os.path.getsize(p + '.webp') < SMALL:
                with open(p + '.webp', 'rb') as one:
                    pack[file] = 'data:image/webp;base64,' + base64.b64encode(one.read()).decode()
                os.remove(p + '.webp'), os.remove(p + '.avif')
        if pack:
            json.dump(pack, open(os.path.join(to, form + '.json'), 'w'), separators=(',', ':'))
            for v in [v for f, v in out.items() if f != 'words']:
                if any(s['file'] in pack for p in v['pieces'].values() for t in p['states'].values() for s in t):
                    v.setdefault('small', []).append(form)
    json.dump(out, open(os.path.join(to, 'scene.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    for form in [f for f in out if f != 'words']:
        mine = [s for f, s in sizes if f == form or re.match(form + r'-(?!night)', f)]
        print(f"{form}: {out[form]['size'][0]} x {out[form]['size'][1]:g} points, the picture {sizes[[f for f, _ in sizes].index(form)][1] // 1024} KB, {len(mine) - 1} pieces {sum(mine[1:]) // 1024} KB: " + ', '.join(f"{n} ({', '.join(i['states'])})" for n, i in out[form]['pieces'].items()))
    for t in trouble:
        print('- ' + t)


if __name__ == '__main__':
    main()
