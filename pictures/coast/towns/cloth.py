"""the linen on which the long text is read: a weave in sage, by night in deep blue, with a few long threads of the same dye; runs on without a seam on all four sides"""
import sys; sys.path.insert(0, '/tmp/nora/towns/make'); from town import *
from PIL import Image
def linen(base, thread, out, night, amp, seed=5):
    N, q = 1200, 2; M_ = N * q; n = 200; p = M_ / n; r = np.random.default_rng(seed); Y, X = np.mgrid[0:M_, 0:M_].astype(np.float32); per = lambda a, k: sum(a_ * np.cos(2 * PI * k_ * (Y if k else X) / M_ + f) for a_, k_, f in zip(r.normal(0, a, 5), (1, 2, 3, 5, 7), r.uniform(0, 6.3, 5)))
    Xp, Yp = X / p + per(.10, 1), Y / p + per(.10, 0); ix, iy = np.floor(Xp).astype(int) % n, np.floor(Yp).astype(int) % n; ov = (ix + iy) % 2; fx, fy = np.abs(Xp % 1 - .5) * 2, np.abs(Yp % 1 - .5) * 2; h = np.where(ov > 0, (1 - fx ** 2.2) * (.72 + .28 * (1 - fy ** 2)), (1 - fy ** 2.2) * (.72 + .28 * (1 - fx ** 2))); a, b = r.normal(0, 1, n), r.normal(0, 1, n)
    t = (h - .58) * amp + np.where(ov > 0, a[ix], b[iy]) * amp * .10; img = (rgb(base) * (1 + t[..., None])).astype(np.float32)
    s = Sheet(600, 600, px=2, seed=3, cloth=base, light=SUN); s.img = img; k = 420; x, y = r.uniform(0, 600, k), r.uniform(0, 600, k); l = r.uniform(5, 15, k); g = np.radians(8 + 10 * np.sin(2 * PI * x / 600) + r.normal(0, 4, k)); c = mix(np.broadcast_to(rgb(base), (k, 3)), np.broadcast_to(rgb(thread), (k, 3)), r.uniform(.2, .75, k))
    for dx in (-600, 0, 600):
        for dy in (-600, 0, 600): s.r = np.random.default_rng(1); s.many(x + dx - np.cos(g) * l, y + dy - np.sin(g) * l, x + dx, y + dy + .4, x + dx + np.cos(g) * l, y + dy + np.sin(g) * l, 1., c, sheen=.12, arch=.2, shadow=.10, alpha=.55)
    im = s.picture(); Image.fromarray(im).save(out, optimize=True); L_ = lambda c: (lambda v: v @ np.float32([.2126, .7152, .0722]))(np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)); v = L_(im.reshape(-1, 3) / 255.); return im, np.percentile(v, [2, 50, 98]), L_
O = '/tmp/nora/towns/out/'
for base, th, f, ni, amp, inks in (('#dbe1c6', '#eef0dc', 'cloth.png', 0, .055, ('#2b2333', '#174180')), ('#1d2f4c', '#35507a', 'cloth-night.png', 1, .11, ('#f3ead6', '#ffc970'))):
    im, v, L_ = linen(base, th, O + f, ni, amp)
    for i in inks: w = float(L_(rgb(i)[None])[0]); print(f, i, 'contrast worst/median', [round(float((max(w, b) + .05) / (min(w, b) + .05)), 1) for b in (v[0] if not ni else v[2], v[1])])
    print('seam', np.abs(im[:, 0].astype(int) - im[:, -1]).mean().round(2), np.abs(im[:, 600].astype(int) - im[:, 599]).mean().round(2))
