#!/usr/bin/env python3
"""Turns the illustrators' pictures into the files of the page: python3 tools/pictures.py views|towns <source folder>"""
import json, os, sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
what, src = sys.argv[1:3]
IMG = os.path.join(os.path.dirname(__file__), '..', 'img'); os.makedirs(IMG + '/bits', exist_ok=True); os.makedirs(IMG + '/towns', exist_ok=True)
def put(a, b, q=54, avif=True, size=None):
    im = Image.open(os.path.join(src, a + '.png')); im = im.convert('RGBA' if 'A' in im.getbands() else 'RGB')
    if size: im = im.resize(size, Image.LANCZOS)
    im.save(f'{IMG}/{b}.webp', quality=q + 22, method=4)
    if avif: im.save(f'{IMG}/{b}.avif', quality=q, speed=6)
jobs = []
if what == 'towns':
    for f in sorted(os.listdir(src)):
        if f.endswith('.png'): jobs.append((f[:-4], ('' if f.startswith('cloth') else 'towns/') + f[:-4], 50, not f.startswith('cloth')))
else:
    for n in ('', '-night'):
        for v in ('worth', 'weeks', 'map'):
            for d in ('phone', 'desk'): jobs.append((f'{v}/{d}{n}', f'{v}-{d}{n}'))
        jobs += [(f'worth/creek{n}', f'creek{n}', 54, False), (f'worth/creek-desk{n}', f'creek-desk{n}', 54, False)]
        for d in ('phone', 'desk'): jobs.append((f'weeks/creek-{d}{n}', f'weeks-creek-{d}{n}', 54, False))
        for i in range(1, 7): jobs += [(f'worth/strip-{i}{n}', f'strip-{i}-phone{n}', 54, False), (f'worth/strip-{i}-desk{n}', f'strip-{i}-desk{n}', 54, False)]
        for b in 'rope thread peg house house-dark wave wave-half wave-none'.split(): jobs.append((f'worth/{b}{n}', f'bits/{b}{n}', 66, False))
        for b in 'day-peg day-peg-red day-peg-today'.split(): jobs.append((f'weeks/{b}{n}', f'bits/{b}{n}', 66, False))
        for b in 'go out plain over home'.split(): jobs.append((f'map/pin-{b}{n}', f'bits/pin-{b}{n}', 66, False))
    icon = Image.open(src + '/icon.png').convert('RGB')
    for s in (180, 512): icon.resize((s, s), Image.LANCZOS).save(f'{IMG}/icon-{s}.png')
with ThreadPoolExecutor(3) as x: list(x.map(lambda j: put(*j), jobs))
