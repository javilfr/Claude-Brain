#!/usr/bin/env python3
"""One thing out of a printed page or a photograph: the paper made white, the thing cut out with a clear ground.

  python3 cut.py page.jpg out.webp                                        the whole page, its paper made white (lay it on with mix-blend-mode: multiply)
  python3 cut.py page.jpg out.webp --box .1,.2,.9,.8 --at .5,.4 .3,.6     the thing that lies under these points
  python3 cut.py page.jpg out.webp --box … --at … --not .8,.7             … without what lies under those

All numbers are parts of the page, from its left and upper edge. Two to five points, well apart, all on the thing (head, body, tail), find it best.
It needs onnxruntime, numpy and Pillow, which the cloud machine has, and fetches a small model once (SlimSAM, 40 MB, Apache 2.0).
"""
import argparse
import json
import os
import sys
import tempfile
import urllib.request

import numpy as np
from PIL import Image, ImageDraw, ImageFont

Image.MAX_IMAGE_PIXELS = None
HOME = os.path.join(tempfile.gettempdir(), 'cut-model')
FROM = 'https://huggingface.co/Xenova/slimsam-77-uniform/resolve/main/onnx/'
PARTS = {'eye': 'vision_encoder.onnx', 'hand': 'prompt_encoder_mask_decoder.onnx'}
_ready = {}


def model():
    if not _ready:
        import onnxruntime as ort
        os.makedirs(HOME, exist_ok=True)
        opts = ort.SessionOptions()
        opts.log_severity_level = 3
        for key, name in PARTS.items():
            path = os.path.join(HOME, name)
            if not os.path.exists(path):
                part = f'{path}.{os.getpid()}'
                urllib.request.urlretrieve(FROM + name, part)
                os.replace(part, path)
            _ready[key] = ort.InferenceSession(path, opts, providers=['CPUExecutionProvider'])
    return _ready


def spread(a, r):
    """Mean over a square of 2r+1, for one channel."""
    r = int(max(1, r))
    p = np.pad(a, ((r + 1, r), (r + 1, r)), mode='edge').astype(np.float64).cumsum(0).cumsum(1)
    n = 2 * r + 1
    return ((p[n:, n:] - p[:-n, n:] - p[n:, :-n] + p[:-n, :-n]) / (n * n)).astype(np.float32)


def whiten(page):
    """Old paper is yellow and darker towards its edges: divide the page by its own paper, so that the paper is white and the inks are what they were."""
    small = page.copy()
    small.thumbnail((720, 720))
    a = np.asarray(small, dtype=np.float32)
    h, w = a.shape[:2]
    g = 12
    rows, cols = max(1, h // g), max(1, w // g)
    blocks = a[:rows * g, :cols * g].reshape(rows, g, cols, g, 3).transpose(0, 2, 1, 3, 4).reshape(rows, cols, g * g, 3)
    order = blocks.sum(3).argsort(2)[:, :, int(g * g * .75):int(g * g * .97)]
    field = np.take_along_axis(blocks, order[..., None], 2).mean(2)
    light = field.mean(2)
    usual = np.percentile(light, 85)
    ok = (light > usual * .9).astype(np.float32)
    if usual < 110 or ok.mean() < .04:      # no paper here: a dark photograph
        return page, np.array([255, 255, 255], np.float32)
    mean = (field * ok[..., None]).sum((0, 1)) / ok.sum()
    paper = np.stack([(spread(field[..., c] * ok, 3) + mean[c] * .02) / (spread(ok, 3) + .02) for c in range(3)], 2)
    full = np.stack([np.asarray(Image.fromarray(paper[..., c]).resize(page.size, Image.BILINEAR)) for c in range(3)], 2)
    out = np.clip(np.asarray(page, dtype=np.float32) / np.maximum(full, 60) * 258, 0, 255)
    return Image.fromarray(out.astype(np.uint8)), mean


def find(crop, points, wrong):
    """The model's opinion, as a soft mask over the crop: what lies under all points together, and what lies under each alone."""
    m = model()
    k = 1024 / max(crop.size)
    size = (max(1, round(crop.width * k)), max(1, round(crop.height * k)))
    small = np.asarray(crop.resize(size, Image.BICUBIC), dtype=np.float32) / 255
    square = np.zeros((1, 3, 1024, 1024), np.float32)
    square[0, :, :size[1], :size[0]] = ((small - (.485, .456, .406)) / (.229, .224, .225)).transpose(2, 0, 1)
    seen, where = m['eye'].run(None, {'pixel_values': square})
    high, wide = max(1, round(size[1] / 4)), max(1, round(size[0] / 4))
    ink = np.asarray(Image.fromarray((1 - small.min(2))).resize((wide, high), Image.BOX)) > .06
    yes, no = [[(x * size[0], y * size[1]) for x, y in ps] for ps in (points, wrong)]
    under = lambda mask, ps: np.array([mask[min(high - 1, max(0, int(y / 4))), min(wide - 1, max(0, int(x / 4)))] > 0 for x, y in ps], bool)

    def ask(groups, no=no):
        """For each group of points the best of the model's three answers; None where each of them is paper, or runs out of the picture."""
        n = max(len(g) for g in groups) + len(no)
        pts = np.array([[(g + no + [g[0]] * n)[:n] for g in groups]], np.float32)
        labels = np.array([[([1] * len(g) + [0] * len(no) + [1] * n)[:n] for g in groups]], np.int64)
        scores, masks = m['hand'].run(None, {'input_points': pts, 'input_labels': labels, 'image_embeddings': seen, 'image_positional_embeddings': where})
        best = []
        for g, sc, ms in zip(groups, scores[0], masks[0][:, :, :high, :wide]):
            worth = []
            for s1, one in zip(sc, ms):
                on = one > 0
                rim = np.concatenate([on[0], on[-1], on[:, 0], on[:, -1]]).mean()
                full = (ink & on).sum() / max(1, on.sum())
                worth.append(s1 + under(one, g).mean() - 1.5 * (under(one, no).mean() if no else 0) - 2 * rim - max(0, .55 - full) * 3 + .15 * on.mean())
            i = int(np.argmax(worth))
            best.append(ms[i] if worth[i] > .9 else None)
        return best

    inked = [p for p in yes if not (ink_of(small, p) < .05)] or yes       # a white breast is bare paper too: such a point counts, but it is not trusted alone
    groups = [yes] + ([inked] if len(inked) < len(yes) else []) + ([[p] for p in inked] if len(yes) > 1 else [])
    got = ask(groups)
    joint = [x for x in got[:len(groups) - (len(inked) if len(yes) > 1 else 0)] if x is not None]
    alone = [x for x in got[len(groups) - (len(inked) if len(yes) > 1 else 0):] if x is not None]
    if not joint and not alone:
        raise ValueError('the points lie on paper, or on something that runs out of the box: give a larger box or other points')
    whole = max(joint, key=lambda m: (under(m, yes).mean(), -(m > 0).sum())) if joint else alone[0]
    extra = np.zeros(whole.shape, bool)
    for one in alone:      # a red breast and a green back are two things for the model and one for us
        if (one > 0).sum() < 1.6 * max(1, (whole > 0).sum()):
            extra |= one > 0
    extra &= ~(whole > 0)
    paper = extra & ~ink                                        # … but paper that hangs together with the paper outside is not part of it
    open_ = np.zeros_like(paper)
    out = ~(extra | (whole > 0))
    while True:
        grown = out | open_
        near = paper & ~open_ & (np.roll(grown, 1, 0) | np.roll(grown, -1, 0) | np.roll(grown, 1, 1) | np.roll(grown, -1, 1))
        if not near.any():
            break
        open_ |= near
    whole = np.where(extra & ~open_, np.maximum(whole, np.max(alone, 0) if alone else whole), whole)
    if no:      # what lies under a wrong point goes, as far as the model sees it as a thing of its own
        for one in ask([[p] for p in no], yes):
            if one is not None and (one > 0).sum() < .8 * (whole > 0).sum():
                whole = np.where((one > 1) & ~near_any(yes, high, wide), -6, whole)
    label, sizes = pieces(whole > 0)      # only the pieces that hold a point, no crumbs elsewhere
    held = [n for n in {label[min(high - 1, max(0, int(y / 4))), min(wide - 1, max(0, int(x / 4)))] for x, y in yes} if n] or [int(np.argmax(sizes))]
    mine = np.isin(label, held)
    gaps, big = pieces(~mine)      # a small gap within it is a white feather, a large one the air under a wing
    mine |= np.isin(gaps, [n for n in range(1, len(big)) if big[n] < .015 * mine.sum() and not (gaps[0] == n).any() and not (gaps[-1] == n).any() and not (gaps[:, 0] == n).any() and not (gaps[:, -1] == n).any()])
    whole = np.where(mine, np.maximum(whole, 6 * (whole <= 0)), np.minimum(whole, 0) - 1)
    return np.asarray(Image.fromarray(1 / (1 + np.exp(-np.clip(whole, -20, 20))).astype(np.float32)).resize(crop.size, Image.BICUBIC), dtype=np.float32).clip(0, 1)


def near_any(points, high, wide):
    v, u = np.mgrid[:high, :wide]
    return np.any([np.hypot(v * 4 - y, u * 4 - x) < 24 for x, y in points], 0)


def ink_of(a, p):
    """How dark the picture is around a point, against white paper."""
    x, y, r = int(p[0]), int(p[1]), max(3, round(max(a.shape) * .008))
    part = a[max(0, y - r):y + r, max(0, x - r):x + r]
    return float((1 - part.min(2)).mean()) if part.size else 0


def pieces(on):
    """What hangs together: a number for each piece, and the size of each."""
    high, wide = on.shape
    label, sizes = np.zeros(on.shape, np.int32), [0]
    for y0, x0 in zip(*np.nonzero(on)):
        if label[y0, x0]:
            continue
        n, todo, size = len(sizes), [(y0, x0)], 0
        label[y0, x0] = n
        while todo:
            y, x = todo.pop()
            size += 1
            for v, u in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
                if 0 <= v < high and 0 <= u < wide and on[v, u] and not label[v, u]:
                    label[v, u] = n
                    todo.append((v, u))
        sizes.append(size)
    return label, np.array(sizes)


def larger(a, size):
    return np.asarray(Image.fromarray(a.astype(np.float32)).resize(size, Image.BILINEAR), dtype=np.float32)


def guided(full, low, mask, r, eps):
    """The mask drawn to the edges of the picture (He, Sun, Tang: Guided image filtering), worked out on the small copy."""
    out, size = 0, (full.shape[1], full.shape[0])
    for c in range(3):
        i = low[..., c]
        mi, mp = spread(i, r), spread(mask, r)
        k = (spread(i * mask, r) - mi * mp) / (spread(i * i, r) - mi * mi + eps)
        out = out + larger(spread(k, r), size) * full[..., c] + larger(spread(mp - k * mi, r), size)
    return out / 3


def cut(page, box, points, wrong=(), side=1600):
    """RGBA of the thing under the points, trimmed; and what was odd about the points."""
    if max(page.size) > side * 2.2:
        page = page.copy()
        page.thumbnail((round(side * 2.2),) * 2, Image.LANCZOS)
    page = whiten(page)[0]
    w, h = page.size
    l, t, r, b = [int(round(v)) for v in (box[0] * w, box[1] * h, box[2] * w, box[3] * h)]
    crop = page.crop((l, t, r, b))
    if max(crop.size) > side * 1.25:
        crop.thumbnail((round(side * 1.25),) * 2, Image.LANCZOS)
    a = np.asarray(crop, dtype=np.float32) / 255
    dark = 1 - a.min(2)                                         # 0 where the paper is
    within = lambda ps: [((x * w - l) / (r - l), (y * h - t) / (b - t)) for x, y in ps]
    good, odd = [], []
    for n, (x, y) in enumerate(within(points) or [(.5, .5)], 1):
        if not (0 <= x < 1 and 0 <= y < 1):
            odd.append(f'point {n} lies outside the box')
            continue
        good.append((x, y))
        if ink_of(a, (x * crop.width, y * crop.height)) < .05:
            odd.append(f'point {n} lies on bare paper (right only if the thing is white there)')
    if not good:
        raise ValueError('; '.join(odd))
    soft = find(crop, good, within(wrong))
    s = max(1, round(max(crop.size) / 512))
    size = (max(1, crop.width // s), max(1, crop.height // s))
    low, less = np.asarray(crop.resize(size, Image.BOX), dtype=np.float32) / 255, larger(soft, size)
    unit = max(size) / 256
    fine = np.clip((guided(a, low, less, unit * 2.2, 2e-4) - .5) * 2.6 + .5, 0, 1)
    sure = np.clip((larger(spread((less > .5).astype(np.float32), unit * 1.8), crop.size) - .86) / .12, 0, 1)      # well inside: a white breast stays
    near = larger(spread((less > .3).astype(np.float32), unit * 2.2), crop.size) > .01       # the rim in which paper counts as paper, and a thin bill as the thing
    bare = np.clip((larger(spread((1 - low.min(2) < .07).astype(np.float32), unit * 6), crop.size) - .25) / .3, 0, 1)      # how much of the surroundings is bare paper
    ink = np.clip((dark - .05) / .16, 0, 1)
    onpaper = np.maximum(np.minimum(ink, np.clip(soft * 2.4, 0, 1)), np.clip((soft - .75) * 4, 0, 1))
    alpha = np.maximum(sure, np.where(near, bare * onpaper + (1 - bare) * fine, 0))
    alpha = np.where(alpha > .97, 1, np.where(alpha < .04, 0, alpha)).astype(np.float32)[..., None]
    white = (1 - alpha) * bare[..., None]                        # the share of paper in a half-clear point is taken out of its colour
    rgb = np.where((alpha > 0) & (alpha < 1), np.clip((a - white) / np.maximum(1 - white, .05), 0, 1), a)
    out = Image.fromarray((np.dstack([rgb, alpha]) * 255 + .5).astype(np.uint8), 'RGBA')
    out = out.crop(out.getchannel('A').point(lambda v: 255 if v > 24 else 0).getbbox() or (0, 0) + out.size)
    if max(out.size) > side:
        out.thumbnail((side, side), Image.LANCZOS)
    return out, odd


def ruled(page, box, points, wrong, tall):
    """The page with a line at every tenth, so that boxes and points can be read off it."""
    im = page.copy()
    im.thumbnail((tall * 2, tall), Image.LANCZOS)
    d, (w, h) = ImageDraw.Draw(im), im.size
    font = ImageFont.load_default(15)
    for i in range(1, 10):
        for line in ((i * w / 10, 0, i * w / 10, h), (0, i * h / 10, w, i * h / 10)):
            d.line(line, fill='#1f8fff' if i != 5 else '#ff2f7d', width=1)
        d.text((i * w / 10 + 2, 0), f'.{i}', fill='#d0004f', font=font)
        d.text((1, i * h / 10), f'.{i}', fill='#d0004f', font=font)
    if box:
        d.rectangle([box[0] * w, box[1] * h, box[2] * w - 1, box[3] * h - 1], outline='#000', width=2)
    for ps, colour in ((points, '#00c030'), (wrong, '#e00000')):
        for n, (x, y) in enumerate(ps, 1):
            d.ellipse([x * w - 7, y * h - 7, x * w + 7, y * h + 7], fill=colour, outline='#fff', width=2)
            d.text((x * w - 4, y * h - 8), str(n), fill='#fff', font=font)
    return im


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('page', help='a picture, or - for a list of jobs as JSON on standard input')
    p.add_argument('out', nargs='?')
    p.add_argument('--box')
    p.add_argument('--at', nargs='*', default=[])
    p.add_argument('--not', nargs='*', default=[], dest='wrong')
    p.add_argument('--side', type=int, default=1600)
    p.add_argument('--sheet', help='all results on one picture, on two grounds, to look at')
    a = p.parse_args()
    pair = lambda s: tuple(float(v) for v in s.split(','))
    jobs = json.load(sys.stdin) if a.page == '-' else [{'page': a.page, 'out': a.out, 'box': pair(a.box) if a.box else None, 'at': [pair(s) for s in a.at], 'not': [pair(s) for s in a.wrong]}]
    done = []
    for j in jobs:
        name = os.path.basename(j['out'])
        try:
            page = Image.open(j['page']).convert('RGB')
            if j.get('box') or j.get('at'):
                got, odd = cut(page, j.get('box') or (0, 0, 1, 1), j.get('at') or [], j.get('not') or [], a.side)
            else:
                got, odd = whiten(page)[0], []
                got.thumbnail((a.side * 1.25,) * 2, Image.LANCZOS)
            got.save(j['out'], quality=88, method=4)
            done.append((name, page, j, got))
            print(f"{j['out']}  {got.width} x {got.height}  {os.path.getsize(j['out']) // 1024} KB{''.join('  ' + o for o in odd)}")
        except Exception as e:      # one bad page does not stop the others
            print(f"{j['out']}: not made. {str(e)[:200] or type(e).__name__}")
            try:
                done.append((f'{name}: not made', page, j, None))
            except NameError:
                pass
    if a.sheet and done:
        tall, rows, row, used = 620, [], [], 0
        for name, page, j, got in done:
            left = ruled(page, j.get('box'), j.get('at') or [], j.get('not') or [], tall)
            pair_ = [left]
            if got and got.mode == 'RGBA':
                small = got.copy()
                small.thumbnail((620, tall - 24), Image.LANCZOS)
                tile = Image.new('RGB', (small.width + 24, tall), '#c9cfc4')
                tile.paste('#33414d', (tile.width // 2, 0, tile.width, tall))      # a light half and a dark half: a rim shows on one of them
                tile.paste(small, (12, (tall - small.height) // 2), small)
                pair_.append(tile)
            wide = sum(i.width for i in pair_) + 24
            if used and used + wide > 2300:
                rows.append(row)
                row, used = [], 0
            row.append((name, pair_))
            used += wide
        rows.append(row)
        width = max(sum(sum(i.width for i in p) + 24 for _, p in r) for r in rows)
        sheet = Image.new('RGB', (width, len(rows) * (tall + 34)), '#666')
        for y, r in enumerate(rows):
            x = 0
            for name, pair_ in r:
                ImageDraw.Draw(sheet).text((x + 4, y * (tall + 34) + 6), name, fill='#fff', font=ImageFont.load_default(22))
                for i in pair_:
                    sheet.paste(i, (x, y * (tall + 34) + 34))
                    x += i.width
                x += 24
        sheet.save(a.sheet, quality=88)
        print(f'LOOK AT  {a.sheet}')


if __name__ == '__main__':
    main()
