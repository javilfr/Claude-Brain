"""flat.py: how much of an opening is worked on. Cells of 8 pt: share without any mark, largest quiet area of one colour, share with fine detail, tones."""
import sys, json, glob, os
import numpy as np
from PIL import Image
from concurrent.futures import ProcessPoolExecutor
S = 'WORK/looks/shots2/'
def one(f):
    im = Image.open(f).convert('RGB'); w, h = im.size
    k = 390 * 2 / w if w < h else 1440 / w
    im = im.resize((round(w * k), round(h * k)), Image.LANCZOS); a = np.asarray(im).astype(np.float32)
    L = a @ np.array([.299, .587, .114], np.float32); c = 16; H, W = (L.shape[0] // c) * c, (L.shape[1] // c) * c; L = L[:H, :W]; A = a[:H, :W]
    # local contrast after taking away a plane: mean absolute difference to a small blur
    p = np.pad(L, 2, mode='edge'); b = sum(p[i:i + H, j:j + W] for i in range(5) for j in range(5)) / 25; hp = np.abs(L - b)
    cell = hp.reshape(H // c, c, W // c, c).mean((1, 3)); quiet = cell < .35; fine = cell > 4
    col = A.reshape(H // c, c, W // c, c, 3).mean((1, 3)); q = (col // 10).astype(int)
    # largest quiet region of nearly one colour (4-neighbour flood, neighbours within 8 levels)
    seen = np.zeros(quiet.shape, bool); best = 0
    for y in range(quiet.shape[0]):
        for x in range(quiet.shape[1]):
            if quiet[y, x] and not seen[y, x]:
                st = [(y, x)]; seen[y, x] = True; n = 0
                while st:
                    i, j = st.pop(); n += 1
                    for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        u, v = i + di, j + dj
                        if 0 <= u < quiet.shape[0] and 0 <= v < quiet.shape[1] and quiet[u, v] and not seen[u, v] and np.abs(col[i, j] - col[u, v]).max() < 8: seen[u, v] = True; st.append((u, v))
                best = max(best, n)
    tones = np.unique((A[::2, ::2] // 16).astype(int).reshape(-1, 3), axis=0, return_counts=True); many = int((tones[1] > tones[1].sum() * .0004).sum())
    return os.path.relpath(f, S), dict(quiet=round(float(quiet.mean()), 3), biggest=round(best / quiet.size, 3), fine=round(float(fine.mean()), 3), mean=round(float(cell.mean()), 2), tones=many)
if __name__ == '__main__':
    fs = [S + x for x in sys.argv[1:]] or sorted(glob.glob(S + '*/phone-1.png'))
    with ProcessPoolExecutor(3) as ex: out = dict(ex.map(one, fs))
    json.dump(out, open('WORK/foren/flat.json', 'w'))
    for n, d in out.items(): print(f"{n:42}", d)
