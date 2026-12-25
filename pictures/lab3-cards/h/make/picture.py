"""phone.png out of the passes: python3 picture.py <passes folder> <out.png> [look]"""
import json, sys, os, time, numpy as np, skia, cv2; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import brush; from scene_view import SEAT; from faces import fnt
from PIL import Image
LINE = ('Sixteen against a king.', 'What does the book say?')
def words(out, hgt, px, lines, x, y, size, lead, col, seed=11):
    """the one line, lettered with a flat brush: cream over the dark, a little thicker at one end of each stroke"""
    H, W = out.shape[:2]; s = skia.Surface(W, H); c = s.getCanvas(); c.scale(px, px); f = fnt(size, 'Besley', 600)
    for i, t in enumerate(lines): c.drawString(t, x, y + i * lead, f, skia.Paint(Color=0xFFFFFFFF, AntiAlias=True))
    a = s.toarray()[..., 3].astype(np.float32) / 255; w = np.dstack([brush.noise(H, W, 7 * px, seed), brush.noise(H, W, 7 * px, seed + 1)]) * .16 * px; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); a = cv2.remap(a, xx + w[..., 0], yy + w[..., 1], cv2.INTER_LINEAR)
    st = cv2.GaussianBlur(np.random.default_rng(seed).normal(size=(H, W)).astype(np.float32), (0, 0), sigmaX=7 * px, sigmaY=.45 * px); st /= st.std(); c_ = np.array([int(col[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32) * (1 + .028 * st)[..., None]; g = np.linspace(.03, -.05, H)[:, None, None]
    print('words', [round(f.measureText(t)) for t in lines]); sh = np.roll(brush.blur(a, .9 * px), (round(.7 * px), round(.6 * px)), (0, 1))[..., None] * .5; out = out * (1 - sh); return out * (1 - a[..., None]) + np.clip(c_, 0, 1) * a[..., None], hgt * (1 - a) + a * (.6 + .35 * st)
if __name__ == '__main__':
    t = time.time(); e = brush.Eye(sys.argv[1]).pool(); px = e.W / 390; out, h = brush.paint(e, SEAT, expo=float(os.environ.get('EXPO', 1))); out = brush.hands(out, e, SEAT, json.load(open(sys.argv[1] + '/lines.json'))); out, h = words(out, h, px, LINE, 24, 65, 25.2, 28.5, '#f7e6c2'); out = brush.finish(out, h, px); out[:, :3] = out[:, 3:4]; out[:, -4:] = out[:, -5:-4]; out[:3] = out[3:4]; out[-4:] = out[-5:-4]; im = Image.fromarray((np.clip(out, 0, 1) * 255 + .5).astype(np.uint8)); im.save(sys.argv[2], optimize=False, compress_level=4); print(im.size, round(time.time() - t), 's')
