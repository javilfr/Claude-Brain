"""The hand of crayon.py on a finer stone: the same six inks and marks, printed with a smaller tooth, and nearly closed where cards, signs and faces ask for a steady line (calm)."""
import crayon
from crayon import *
class Sheet(crayon.Sheet):
    film, tooth, tight = .60, .225, .88
    def pull(s):
        px, h, w, sd = s.px, s.H, s.W, s.seed * 100 + 7; Y, X = np.mgrid[0:h, 0:w].astype(np.float32); wa = .15 * px
        dx, dy = ((noise(h, w, 3 * px, sd + i) + noise(h, w, 13 * px, sd + i + 1)) * wa for i in (1, 3)); free = np.ones((h, w), np.float32); g = int(px)
        for a, b, c, d in s.still: free[max(0, b - g):d + g, max(0, a - g):c + g] = 0
        free = cv2.GaussianBlur(free, (0, 0), 1.5 * px); r = np.random.default_rng(sd); out = np.ones((h, w, 3), np.float32) * rgb(s.paper) * (1 + .010 * noise(h, w, max(1, px), sd + 5)[..., None]); out = np.minimum(out, 1)
        C = np.clip(s.C, 0, 1); busy = np.clip((4 * C * (1 - C)).sum(-1) - 1.0, 0, 2); film = np.clip(s.film + .16 * busy, 0, .92); film = film * free + np.maximum(film, s.tight) * (1 - free); soft, size, n = .36, max(.55, s.tooth * px), 1024
        for i, k in enumerate(s.inks):
            ox, oy = (0, 0) if i == 5 else r.uniform(-.28 * px, .28 * px, 2); m = .12 + .88 * free; c = cv2.remap(s.C[..., i], (X + (dx + ox) * m).astype(np.float32), (Y + (dy + oy) * m).astype(np.float32), 1, borderMode=cv2.BORDER_REPLICATE)
            if c.max() < .01: continue
            c = c * (1 + .05 * noise(h, w, 9 * px, sd + 20 + i, 3)); N = n - 37 * i; q = r.normal(size=(N, N)).astype(np.float32); q = np.tile(q, (3, 3))[N - 32:2 * N + 32, N - 32:2 * N + 32]
            q = cv2.GaussianBlur(q, (0, 0), size) - cv2.GaussianBlur(q, (0, 0), size * 2.1); q = q[32:-32, 32:-32]; t = .05 + .88 * even(q / q.std()); t = np.tile(t, (h // N + 1, w // N + 1))[:h, :w]
            a = np.clip((c - t) / soft + .5, 0, 1) * np.clip(c * 30, 0, 1); a = a * a * (3 - 2 * a); a = film * np.clip(c, 0, 1) + (1 - film) * a; out *= 1 - a[..., None] * (1 - rgb(k))
        return np.clip(out, 0, 1)
