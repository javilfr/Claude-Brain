"""Third base is the last seat: nobody sits to the left. Takes the neighbour's ring off the left edge of the ground, with the cloth beside it."""
import sys; import numpy as np; from PIL import Image
one = sys.argv[1]
for form, k, (x0, y0, x1, y1), dx in (('desk', 2, (0, 378, 100, 524), 101),):
    p = f'{one}/ground/{form}.png'; im = np.asarray(Image.open(f'{one}/ground-{form}-ring.png').convert('RGB')).astype(np.float32).copy()
    x0, y0, x1, y1, dx = [v * k for v in (x0, y0, x1, y1, dx)]
    src = im[y0:y1, x0 + dx:x1 + dx][:, ::-1].copy(); old = im[y0:y1, x0:x1]
    f = 12 * k; h, w = src.shape[:2]; m = np.ones((h, w), np.float32)
    m[:f] *= np.linspace(0, 1, f)[:, None]; m[-f:] *= np.linspace(1, 0, f)[:, None]; m[:, -f // 3:] *= np.linspace(1, 0, len(range(w - f // 3, w)) or 1)[None]
    # the light of the edge: from the rows above and below, where there is only cloth
    edge = np.stack([im[y0 - 6 * k:y0, x0:x1].mean(0), im[y1:y1 + 6 * k, x0:x1].mean(0)]); mine = np.stack([src[:6 * k].mean(0), src[-6 * k:].mean(0)]); ker = np.ones(9 * k) / (9 * k)
    sm = lambda a: np.stack([np.convolve(np.pad(a[:, c], (len(ker) // 2, len(ker) - 1 - len(ker) // 2), 'edge'), ker, 'valid') for c in range(3)], 1)
    g0, g1 = sm(edge[0]) - sm(mine[0]), sm(edge[1]) - sm(mine[1]); t = np.linspace(0, 1, h)[:, None, None]; src += g0[None] * (1 - t) + g1[None] * t
    im[y0:y1, x0:x1] = old * (1 - m[..., None]) + src * m[..., None]
    Image.fromarray(np.clip(im + .5, 0, 255).astype(np.uint8)).save(p, compress_level=2)
