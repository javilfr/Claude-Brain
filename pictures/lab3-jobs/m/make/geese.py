"""Cleans the cut-outs of the barnacle geese once: foreign green, blue and yellow gone, a neutral plumage, one bird each. From ref/take and cut/ to cut/."""
import os, numpy as np, cv2, glob
from scipy import ndimage as N
H = os.path.dirname(os.path.abspath(__file__)); os.makedirs(H + '/geese', exist_ok=True)
def big(a):
    l, n = N.label(a > .4); k = 1 + np.argmax(N.sum(np.ones_like(l), l, range(1, n + 1))); m = N.binary_dilation(l == k, iterations=2); return a * m
def out(n, c, a):
    a = cv2.GaussianBlur(big(a).astype(np.float32), (0, 0), .7); a = np.clip((a - .25) / .6, 0, 1); y, x = np.nonzero(a > .05); s = np.s_[y.min():y.max() + 1, x.min():x.max() + 1]
    cv2.imwrite(f'{H}/geese/{n}.png', np.dstack([np.clip(c, 0, 255), a * 255]).astype(np.uint8)[s])
from PIL import Image
for p in glob.glob(H + '/cut/*'):
    n = os.path.basename(p)[:2]
    if n in ('a1', 'e1', 'e6', 'c1', 'd2'): continue
    q = np.asarray(Image.open(p).convert('RGBA')).astype(np.float32); c, a = q[..., 2::-1].copy(), q[..., 3] / 255; b, g, r = c[..., 0], c[..., 1], c[..., 2]
    if n[0] in 'bc': a = np.where((g > 1.06 * b) & (g > 1.0 * r) & (g > 60) | (r > 1.5 * b) & (r > 150), 0, a); a = N.grey_opening(a, 5)
    if n == 'b3': a[:, :int(.045 * a.shape[1])] = 0; a[int(.55 * a.shape[0]):, :int(.15 * a.shape[1])] = 0
    if n == 'b4': a[int(.38 * a.shape[0]):, :int(.13 * a.shape[1])] = 0
    if n[0] == 'e': a = np.where((b > 1.45 * r) & (b > 110), 0, a)
    y = c @ np.float32([.11, .59, .30]); k = .22 if n[0] in 'bce' else .7
    c = (y[..., None] + (c - y[..., None]) * k) * np.float32([.97, 1, 1.03])
    if n == 'a2': c = 255 * (np.clip(c, 0, 255) / 255) ** .68
    out(n, c, a)
im = cv2.imread(H + '/../ref/take/g-stand.jpg').astype(np.float32); h, w = im.shape[:2]; im = im[int(.29 * h):int(.93 * h), int(.10 * w):int(.70 * w)]
d = im.min(2); m = d < 226; m = N.binary_closing(np.pad(m, 20), iterations=9)[20:-20, 20:-20]; m = N.binary_fill_holes(m); m = N.binary_opening(m, iterations=2); out('a1', im, m.astype(np.float32))
f = sorted(glob.glob(H + '/geese/*')); S = Image.new('RGB', (1200, 600), (200, 120, 90))
for i, p in enumerate(f): t = Image.open(p); print(os.path.basename(p), t.size, end=' '); t.thumbnail((190, 190)); S.paste(t, (i % 6 * 200, i // 6 * 200), t)
S.save(H + '/../ref/cuts.png')
