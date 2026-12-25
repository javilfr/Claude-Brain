"""heights.py: the hills of a real place as three small pictures (distance, height, normals) for a sewn landscape.
view(lat, lon, bearing, fov, up, W, H, hor) -> dict of H*W arrays: d (metres, inf = sky), z (metres), sx (slope across, east of bearing), sf (slope away)"""
import math, os, subprocess, numpy as np, cv2
Z = 12
def _tile(x, y):
    p = os.path.dirname(os.path.abspath(__file__)) + f'/../ref/t{Z}_{x}_{y}.png'
    if not os.path.exists(p): subprocess.run(['curl', '-sS', '-m', '20', '-o', p, f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{Z}/{x}/{y}.png'], check=True)
    a = cv2.imread(p)[:, :, ::-1].astype(np.float32); return a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768
def _xy(lat, lon):
    n = 256 * 2 ** Z; return (lon + 180) / 360 * n, (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n
def view(lat, lon, bearing, fov, up, W, H, hor, eye=12.0, far=22000):
    px, py = _xy(lat, lon); m = 156543.03 * math.cos(math.radians(lat)) / 2 ** Z
    r = int(far / m); tx0, tx1, ty0, ty1 = int((px - r) // 256), int((px + r) // 256), int((py - r) // 256), int((py + r) // 256)
    dem = np.vstack([np.hstack([_tile(x, y) for x in range(tx0, tx1 + 1)]) for y in range(ty0, ty1 + 1)])
    dem = cv2.GaussianBlur(dem, (0, 0), 0.8); ox, oy = px - tx0 * 256, py - ty0 * 256
    base = dem[int(oy) - 3:int(oy) + 4, int(ox) - 3:int(ox) + 4].min()
    gy, gx = np.gradient(dem, m); f = W / 2 / math.tan(math.radians(fov / 2))
    out = {k: np.full((H, W), np.inf if k == 'd' else 0, np.float32) for k in ('d', 'z', 'sx', 'sf')}
    top = np.full(W, float(hor)); cols = np.arange(W); a = math.radians(bearing) + np.arctan((cols - W / 2) / f)
    d = 250.0
    while d < far:
        x, y = ox + np.sin(a) * d / m, oy - np.cos(a) * d / m; xi, yi = np.clip(x.astype(int), 0, dem.shape[1] - 1), np.clip(y.astype(int), 0, dem.shape[0] - 1)
        q = lambda A: cv2.remap(A.astype(np.float32), x[None].astype(np.float32), y[None].astype(np.float32), cv2.INTER_LINEAR)[0]
        z = q(dem) - base; s = hor - (z - eye - d * d / 1.5e7) / d * f * up
        E, N = q(gx), -q(gy); sx, sf = E * np.cos(a) - N * np.sin(a), E * np.sin(a) + N * np.cos(a)
        for c in np.nonzero(s < top - 0.5)[0]:
            y0, y1 = max(0, int(s[c])), int(top[c]); out['d'][y0:y1, c] = d; out['z'][y0:y1, c] = z[c]; out['sx'][y0:y1, c] = sx[c]; out['sf'][y0:y1, c] = sf[c]; top[c] = s[c]
        d *= 1.006
    return out
if __name__ == '__main__':
    rows = []
    for b in (205, 225, 245):
        v = view(54.6075, -2.8290, b, 50, 1.5, 600, 260, 240); d = v['d']
        g = np.where(np.isinf(d), 255, np.clip(np.log(np.where(np.isinf(d), 1, d) / 200) * 45, 0, 220)) + np.clip(v['sx'] * 60, -30, 30); rows.append(g)
    cv2.imwrite('../ref/pano.png', np.vstack(rows))
