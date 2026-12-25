"""a kitchen windowsill: herbs in pots, a cup, a cat that looks out"""
import sys, math, numpy as np
from thread import *
px = int(sys.argv[1]) if len(sys.argv) > 1 else 1
s = Sheet(390, 844, px, seed=3, cloth=['#efe3cc', '#eadbc0'])
A, B = font('Young Serif'), font('Alegreya', 600)
L, T, R, D = 26, 176, 364, 640                     # the opening of the window
# outside: sky, a cloud, hills, the wood, a garden
s.sky(['#8fb6c9', '#bcd3d0', '#eadfc0'], T - 4, 470)
s.cloud(212, 304, 136, 58, seed=3); s.cloud(44, 420, 128, 36, seed=8, w_=.9)
s.hills(496, 74, colours=['#8c9a5c', '#7f8f58', '#6f8066'], haze='#c6d0cf', seed=4, x0=L - 6, x1=R + 6)
s.woods(L, R, 512, 26, haze='#a9b4ae', seed=3, kinds=('summer', 'summer', 'poplar', 'spruce'))
s.ground((500, D + 4), ('#7f9450', '#a9b066', '#c3bd74'), 8)
s.house(236, 540, 42, 'plaster', '#efe2c8', roof='#a8573f', seed=2, long=.9)
s.tree('blossom', 206, 566, 82, seed=4); s.tree('summer', 340, 572, 92, seed=7)
# the frame, over what hangs across its edge
W, W2 = '#f4ecdb', '#d9ccb2'
for q in (box(-6, T - 6, L + 6, D - T + 12), box(R, T - 6, 40, D - T + 12), box(-6, -6, 402, T + 6)): s.area(q, '#ead9ba', 0, 'laid', w=1.4, length=40, flat=.8, vary=.02, pad=0)
s.bar(L - 9, T - 4, R + 9, T - 4, 12, W); s.bar(L - 3, T + 2, L - 3, D, 12, W); s.bar(R + 3, T + 2, R + 3, D, 12, W)
s.bar(L + 3, 322, R - 3, 322, 6, W); s.bar(195, T + 2, 195, D, 7, W)
# the sill
s.area([(-6, 634), (396, 634), (396, 676), (-6, 676)], lambda x, y: ramp(['#c59a68', '#d9b27e', '#b98a58'], drift(x / 60, y / 3, 3)), 0, w=1.2, length=22, wild=.02)
s.area(box(-6, 676, 402, 15), '#a87a4c', 0, w=1.2, length=22, wild=.01, pad=1)
s.area(box(-6, 691, 402, 160), '#ead9ba', 0, 'laid', w=1.4, length=40, flat=.8, vary=.02)
# herbs, cup, cat
for k, x, y, h, c, ph in (('rosemary', 44, 654, 92, '#e4d8c0', 44), ('basil', 108, 662, 84, '#c0683f', 46), ('chives', 166, 656, 78, '#4f7d86', 38)):
    w = ph * .42; s.vessel(x, y, [(w * .72, 0), (w, ph * .86), (w * 1.1, ph * .88), (w * 1.12, ph)], c, glaze=.25 if c == '#c0683f' else .5); s.plant(k, x, y - ph + 2, h, seed=5)
s.after('../cut/cat.png', 196, 446, 158, fine=[(.60, .16, .05)], tones=28, pop=1., warm=.75, lift=.10)
s.vessel(212, 672, [(9, 0), (15, 7), (17, 27)], '#f1ead9', handle=(.3, .85), band_=[(.58, .72, '#3a6a8a')], inside_='#6b4428')
s.words('Good morning', A, 44, 195, 74, ['#8a4a34', '#6e3426'], 'middle')
s.words('The basil is thirsty, the rest can wait.', B, 18, 195, 110, '#5a4334', 'middle')
s.words('Water the basil', B, 20, 195, 760, '#6e3426', 'middle')
s.words('Next: chives on Sunday', B, 15, 195, 786, '#7a6350', 'middle')
s.save('../p2.png')
