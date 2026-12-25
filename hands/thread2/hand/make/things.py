    # ================================================================ sky, land, water
    def sky(s, colours=None, y0=0, y1=None, sewn=True, bend=8, stars=70, w=1.45, quiet=None):
        """from the top down to the horizon y1. sewn: laid silk in long quiet rows; False: dyed linen, the calmest ground for words. At night with stars; quiet = (x0, y0, x1, y1), a place for words without them"""
        y1 = s.h if y1 is None else y1; cs = colours or (['#0f1d3c', '#1b3158', '#38507a'] if s.night else ['#7faac4', '#a9c5cb', '#d3d8cb', '#f2dcb4']); r = np.random.default_rng(s.seed + 7)
        if not sewn: s.cloth(cs, y0, y1)
        else: s.area(box(-20, y0 - 2, s.w + 40, y1 - y0 + 2), lambda x, y: ramp(cs, np.clip((y - y0) / (y1 - y0) + (drift(x / 100, y / 11, 2) - .5) * .11, 0, 1)), 0, 'laid', w, 40, vary=.02, under=.95, warp=lambda u, v: (drift(u / 140 + 9, v / 86) - .5) * bend * 2, sheen=.16, arch=.12, shadow=.15, twist=-.42, raw=True)
        if s.night and stars:
            for x, y, q in zip(r.uniform(6, s.w - 6, stars), y0 + (y1 - y0) * r.random(stars) ** 1.5 * .8, r.random(stars) ** 5):
                if quiet and quiet[0] < x < quiet[2] and quiet[1] < y < quiet[3]: continue
                l = 1. + 2.6 * q
                for a in ((0, PI / 2) if q < .3 else (0, PI / 4, PI / 2, 3 * PI / 4)): s.one(x - math.cos(a) * l, y - math.sin(a) * l, x + math.cos(a) * l, y + math.sin(a) * l, .7, mix('#8fa3cc', '#fff3d0', .3 + .7 * q), raw=True, shadow=0, alpha=.55 + .45 * q)
    def moon(s, x, y, r, full=1., colour='#f6ecca'):
        """full = 1, half = .5, a sickle down to .1"""
        t = np.linspace(-PI / 2, PI / 2, 30); o = ellipse(x, y, r) if full >= 1 else np.vstack([np.stack([x + r * np.cos(t), y + r * np.sin(t)], 1), np.stack([x + r * (1 - 2 * full) * np.cos(t[::-1]), y + r * np.sin(t[::-1])], 1)])
        s.area(o, lambda a, b: mix(colour, '#cfc6b0', ease(.55, .75, drift(a / r * 2.2, b / r * 2.2, 2))), 'rim' if full >= 1 else lambda a, b: np.degrees(np.arctan2(b - y, a - x)) + 90, w=.95, raw=True, sheen=.5, shadow=.2)
    def cloud(s, x, y, w, h, kind='heap', seed=1, colours=None, w_=1.):
        """x, y = left end and level base. kind 'heap': a cumulus built of domes; 'veil': long high streaks with cloth between; 'bank': a thin level bar"""
        r = np.random.default_rng(seed); cs = colours or (['#2b3c62', '#44577f', '#6d80a6', '#97a5c2'] if s.night else ['#a3b0c6', '#d3d6dd', '#f7eddf', '#fffaf0'])
        if kind == 'bank':
            for i in range(int(h / (w_ * 1.1))):
                v = (i + .5) / (h / (w_ * 1.1)) * 2 - 1; l = w / 2 * math.sqrt(max(0, 1 - v * v * .9)) * r.uniform(.7, 1.05); q = x + w / 2 - l + r.normal(0, w * .05) + v * w * .06; e = q + 2 * l
                while q < e: m = min(e, q + r.uniform(16, 40)); s.one(q, y + v * h / 2, m + 1.4, y + v * h / 2 + r.normal(0, .2), 1.25 * w_, cs[-2], sheen=.2, arch=.1, shadow=.12, alpha=.9, twist=-.4, raw=True); q = m
            return
        k = float(np.clip(900 / w, 1.5, 4)); W, H = int(w * 1.16 * k), int(h * 1.25 * k); yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); X, Y = xx / k - w * .08, yy / k - h * .16; ox, oy = x - w * .08, y - h * 1.16; at = lambda G, a, b: G[np.clip(((b - oy) * k).astype(int), 0, H - 1), np.clip(((a - ox) * k).astype(int), 0, W - 1)]
        if kind == 'veil':
            f = drift(X / w * 2.6 + seed * 3.1, (Y + X * .10) / h * 5 + drift(X / w * 4, Y / h * 3 + seed) * 1.6, 4); e = np.clip(np.minimum(np.minimum(X, w - X) / w * 4, np.minimum(Y, h - Y) / h * 4), 0, 1); m = (f * (.55 + .45 * e) + .12 * e > .47); m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 5), np.uint8)); hs = cv2.GaussianBlur(f, (0, 0), 1.5 * k); gy, gx = np.gradient(hs, 1 / k); t = np.clip(.62 + gy * h * .16 + (f - .6) * 1.1, 0, 1); wv = lambda a, b: np.degrees((drift(a / 55, b / 14 + seed) - .5) * .9 - .10)
            s.area((m * 255, ox, oy, w * 1.16), lambda a, b: ramp(cs, at(t, a, b)), wv, w=1.2 * w_, length=11, cover=2., under=.0, vary=.02, raw=True, sheen=.3, shadow=.3, order=lambda a, b: at(t, a, b) * 40); return
        # domes: a few large ones under an uneven roof line, smaller ones budding from their shoulders toward the light
        D = []; tops = sorted(((r.uniform(.24, .76), r.uniform(.6, 1.)) for _ in range(2 + (w > 1.8 * h))), key=lambda q: -q[1]); tops[0] = (tops[0][0], 1.); roof = lambda u: max(max(t * math.exp(-(abs(u - q) / .20) ** 1.8) for q, t in tops), .30 * math.sin(PI * min(1, max(0, u))) ** .6)
        for u in np.linspace(.07, .93, int(7 + w / h * 1.6)): u += r.normal(0, .015); e = roof(u) * h; R = min(e * .56, h * .30) * r.uniform(.85, 1.1) + h * .03; D.append((u * w, h - e + R, R)); e > .55 * h and D.append((u * w + r.normal(0, R * .3), h - e * .42, R * 1.05))
        for cx, cy, R in list(D):
            for a in r.uniform(-2.7, -.45, 5): D.append((cx + math.cos(a) * R * .72, cy + math.sin(a) * R * .72, R * r.uniform(.34, .58)))
        n1, n2 = drift(X / (h * .2) + seed, Y / (h * .2), 3) - .5, drift(X / (h * .2) + 40, Y / (h * .2) + seed, 3) - .5; X2, Y2 = X + n1 * h * .11, Y + n2 * h * .11; hgt, who = np.full(X.shape, -9., np.float32), np.zeros(X.shape, np.int32)
        for i, (cx, cy, R) in enumerate(D): q = 1 - ((X2 - cx) ** 2 + (Y2 - cy) ** 2) / R ** 2; z = np.where(q > 0, np.sqrt(np.maximum(q, 0)) * R + cy * .55, -9); b = z > hgt; hgt[b] = z[b]; who[b] = i
        base = h * (.97 + .05 * (drift(X / 16, X * 0 + seed) - .5)); m = cv2.morphologyEx(((hgt > -9) & (Y < base)).astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)); z = np.where(m > 0, hgt, hgt[m > 0].min() if m.any() else 0); hs = cv2.GaussianBlur(z, (0, 0), 1.1 * k); gy, gx = np.gradient(hs, 1 / k); nn = np.sqrt(gx ** 2 + gy ** 2 + .8); lum = .5 - (gx * s.lx + gy * s.ly) / nn * .42; big = np.clip(1.0 - Y / h, 0, 1); lum = np.clip(lum * .78 + .30 * big + .02 + (n1 * .10), 0, 1); lum *= 1 - .45 * ease(.62, 1., Y / h); C = np.array(D)[who]; ang = np.arctan2(Y2 - C[..., 1] - C[..., 2] * .45, X2 - C[..., 0]) + PI / 2; low = ease(.45, .95, Y / h) * .85; c2, s2 = np.cos(2 * ang) * (1 - low) + low, np.sin(2 * ang) * (1 - low); c2, s2 = [cv2.GaussianBlur(v, (0, 0), 1.6 * k) for v in (c2, s2)]; ang = np.degrees(.5 * np.arctan2(s2, c2)).astype(np.float32)
        s.area((m * 255, ox, oy, w * 1.16), lambda a, b: ramp([(.12, cs[0]), (.42, cs[1]), (.62, cs[2]), (.86, cs[3])], at(lum, a, b)), lambda a, b: at(ang, a, b), w=.86 * w_, length=8.5, cover=2.8, under=.95, vary=.014, raw=True, wild=.05, sheen=.2, shadow=.15, twist=-.35, order=lambda a, b: at(lum, a, b) * h * .6)
    def hills(s, y, h=None, place=None, ridges=None, colours=None, haze=None, far=9000, when=(235, 24), lift=1.5, seed=1, x0=0, x1=None):
        """y = foot of the hills. place = (lat, lon, first, last compass direction): the true hills from there; else ridges = [(line, metres away), ...]; else hills are made up, h points high. colours = low, middle, high, rock. haze = colour of the distance, far = metres until things are mostly haze"""
        x1 = s.w if x1 is None else x1; cs = colours or ['#7d8c4a', '#b98a48', '#8a5a40', '#8d8a90']; hz = haze or ('#53688f' if s.night else '#bcc0cc'); k = 1.5; W = int((x1 - x0) * k) + 2; r = np.random.default_rng(seed)
        if place:
            p = panorama(*place, step=max(.02, (place[3] - place[2]) / W)); q = (x1 - x0) / (p.az[-1] - p.az[0]) * lift; top = p.el[0] * q; H = int(top * k) + 2; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); c = xx / W * (len(p.az) - 1); ro = (p.el[0] - (top - yy / k) / q) / p.step; M = np.isfinite(p.dist).astype(np.float32); g = lambda a, i=cv2.INTER_LINEAR: cv2.remap(np.nan_to_num(a).astype(np.float32), c.astype(np.float32), ro.astype(np.float32), i, borderMode=cv2.BORDER_REPLICATE)
            m = g(M) > .5; d = np.where(m, g(p.dist, cv2.INTER_NEAREST), 1e9); z = g(p.height) - p.ground; a = np.radians(np.interp(xx[0], [0, W], [p.az[0], p.az[-1]]))[None]; E, S = g(p.gx), g(p.gy); sx, sf = E * np.cos(a) + S * np.sin(a), E * np.sin(a) - S * np.cos(a); lum = np.clip(g(p.light(*when)) * 1.15 - .05, 0, 1); zz = np.clip(z / max(120, np.percentile(z[m], 97)), 0, 1)
        else:
            h = h or 90; H = int(h * k) + 4; top = h; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); d, z = np.full((H, W), 1e9, np.float32), np.zeros((H, W), np.float32); sx, sf = np.zeros((H, W), np.float32), np.full((H, W), .45, np.float32); X = xx / k + x0
            if ridges is None:
                u = np.linspace(x0, x1, 90); ridges = [(np.stack([u, y - h * (1 - .26 * i) * (.35 + .62 * drift(u / (75 + 25 * i) + seed * 7.3 + i * 11, u * 0 + i, 3) ** 1.3)], 1), 9000 / (1 + 1.6 * i)) for i in range(3)]
            for i, (ln, dd) in enumerate(ridges): t = np.interp(X[0], ln[:, 0], ln[:, 1]) - (y - h); dy = yy / k - t; on = dy >= 0; gl = drift((X + (drift(X / 30, yy / 40) - .5) * 26 + dy * .35 * math.copysign(1, r.normal())) / 26 + i * 9 + seed, dy / 70, 2); d[on] = dd; z[on] = (np.clip(1 - dy / (h * .8), 0, 1))[on]; sx[on] = (np.gradient(gl, axis=1) * k * 8 - np.gradient(t) * k * .5)[on]
            m = d < 1e8; zz = z; lum = np.clip(.58 + sx * s.lx * .8 * -1 * -1, .05, 1)
        at = lambda G, a, b: G[np.clip(((b - y + top) * k).astype(int), 0, H - 1), np.clip(((a - x0) * k).astype(int), 0, W - 1)]
        def tone(a, b): n = drift(a / 9, b / 4.4, 2); zq = at(zz, a, b); q = ramp([(0, cs[0]), (.4, cs[1]), (.85, cs[2])], np.clip(zq + (drift(a / 30 + 7, b / 13, 2) - .5) * .8, 0, 1)); q = mix(q, cs[-1] if len(cs) < 4 else cs[3], ease(.60, .74, n) * ease(.45, .8, zq)); l = at(lum, a, b) + (n - .5) * .25; q = q * (.50 + .72 * l)[:, None]; q = mix(q, '#45547e', .45 * np.clip(.62 - l, 0, 1)); f = 1 - np.exp(-np.maximum(0, at(d, a, b) - 900) / far); q = s.hour(q, a, b) if s.night else q; return mix(q, hz, f * .92)
        turn = lambda a, b: np.degrees(np.arctan2(np.abs(at(sfb, a, b)) + .14, np.clip(-at(sxb, a, b) * 1.5, -1, 1) + (drift(a / 13, b / 10) - .5) * .25)); sxb, sfb = cv2.GaussianBlur(sx, (0, 0), 1.6), cv2.GaussianBlur(sf, (0, 0), 1.6); ds = d[m]; cut = np.unique(np.quantile(ds, [0, .25, .5, .75, 1])) if place else np.array(sorted({float(q[1]) for q in ridges}) + [1e8]) - 1
        for i in range(len(cut) - 2, -1, -1):
            mm = (d >= cut[i]) & (d <= cut[i + 1] if i == len(cut) - 2 else d < cut[i + 1]) & m; near = 1 - i / max(1, len(cut) - 1)
            if mm.sum() < 30: continue
            s.area((mm.astype(np.uint8) * 255, x0, y - top, W / k), tone, turn, w=.78 + .42 * near, length=5.5 + 5 * near, cover=2.3, wild=.13, sheen=.3, raw=True); tp = np.argmax(mm, 0) / k; has = np.flatnonzero(mm.any(0))[::3]
            if len(has) > 6:
                q = np.stack([has / k + x0, tp[has] + y - top + .3], 1)
                for seg in np.split(q, np.nonzero(np.hypot(*np.diff(q, axis=0).T) > 9)[0] + 1):
                    if len(seg) > 5: c = tone(*seg[len(seg) // 2][:, None])[0]; s.line(seg, .7 + .4 * near, mix(c, '#ffe9c0' if not s.night else '#8094bd', .22), raw=True, shadow=.25)
    def ground(s, shape, colours=('#8c8a3e', '#5b6a36'), size=9, **k):
        """grass land, earth, sand, snow, a floor: short level stitches, paler and yellower far away, mown and lying in soft patches. shape or (y0, y1)"""
        shape = box(-8, shape[0], s.w + 16, shape[1] - shape[0]) if len(shape) == 2 and np.ndim(shape[0]) == 0 else shape; A = Shape(shape); y0, hh = A.box[1], A.box[3]; cs = list(colours); patch = lambda x, y: drift(x / 62, (y - y0) / (5 + hh * .10), 3); return s.area(A, lambda x, y: mix(ramp(cs, np.clip(drift(x / (4 + size), y / 3.2, 2) * .7 - .1 + 1.5 * (patch(x, y) - .36), 0, 1)), '#e4dca8', .34 * np.exp(-(y - y0) / (hh * .22)) + .16 * ease(.52, .75, 1 - patch(x, y))), lambda x, y: (drift(x / 30, y / 8) - .5) * 22, length=size, cover=2.5, **k)
    def grass(s, x0, x1, y, h, colours=('#4c5f2e', '#7f8f3e', '#bdb45c'), thick=1., seed=1, w=1.):
        """standing blades from x0 to x1, foot at y (number or f(x)), h high"""
        r = np.random.default_rng(seed); n = int((x1 - x0) * 1.3 * thick); x = r.uniform(x0, x1, n); f = np.array([y(q) for q in x]) if callable(y) else np.full(n, float(y)); f = f + r.uniform(-.08, .12, n) * h; i = np.argsort(f); x, f = x[i], f[i]; l = h * r.uniform(.45, 1.1, n); a = r.normal(0, .28, n) + .25 * np.sin(x / 13); s.many(x, f, x + a * l * .25, f - l * .6, x + a * l, f - l, w * r.uniform(.7, 1.1, n), ramp(list(colours), np.clip(r.normal(.5, .27, n), 0, 1)))
    def water(s, shape, hor, colours=('#7f9aa3', '#4d7480', '#36707f', '#548c8c'), own=(.10, .72), clear=None, ripple=1., w=1.42, glints=0, sun_x=None):
        """long flat stitches that ask what stands above them: call it when all above the line hor (number or f(x)) is sewn. own = share of the water's own colour, far and near. clear(x, y) = how thick the thread lies, under 1 one sees the bottom sewn before. glints = how many lights of the sun, under sun_x"""
        s.flush(); A = Shape(shape); H = lambda x: hor(x) if callable(hor) else hor; ym = float(np.max(H(np.linspace(0, s.w, 40)))) ; up = cv2.GaussianBlur(cv2.resize(s.img[:int((ym + 2) * s.q)], (int(s.w * 2), int((ym + 2) * 2)), interpolation=cv2.INTER_AREA), (0, 0), 1.5); y0, hh = A.box[1], A.box[3]; clear = clear or (lambda x, y: 1.); nt = s.hour
        def col(x, y): h = H(x); d = np.maximum(0, y - h); wob = (drift(x / 50 + 3, y / 2.3 + 2) - .5) * (1.4 + d * .075) * ripple * 1. + (drift(x / 13, y) - .5) * (.4 + d * .03) * ripple; dy = (drift(x / 57 + 70, y / 3) - .5) * (1.4 + d * .2) * ripple; sy = np.clip((h - 1.3 - d - dy) * 2, 0, up.shape[0] - 1).astype(int); q = up[sy, np.clip((x + wob * 1.4) * 2, 0, up.shape[1] - 1).astype(int)]; t = (y - y0) / hh; f = own[0] + (own[1] - own[0]) * ease(.12, .86, t + (drift(x / 70, y / 5.3) - .5) * .16); return q * (1 - f)[:, None] + nt(ramp(list(colours), np.clip(t, 0, 1)), x, y) * f[:, None]
        s.area(A, col, 0, 'laid', w, 40, vary=.02, under=0, raw=True, warp=lambda u, v: (drift(u / 63 + 5, v / 20) - .5) * 2.4, sheen=.22, arch=.1, twist=-.3, shadow=lambda x, y: .22 * np.asarray(clear(x, y)), alpha=lambda x, y: np.asarray(clear(x, y)))
        for _ in range(glints): t = s.r.random() ** 1.2; yy = y0 + 8 + hh * .5 * t; x = s.r.normal(s.w * .7 if sun_x is None else sun_x, 12 + 38 * t); l = s.r.uniform(2.2, 7) * (.7 + t); s.one(x - l, yy, x + l, yy, 1.2, '#dfe6f4' if s.night else '#ffe9bd', sheen=.7, arch=.1, shadow=.1, alpha=.9, raw=True)
    def bar(s, x0, y0, x1, y1, w, colour, t=1., **k):
        """a straight beam, frame or edge from point to point, w wide, in short stitches across"""
        s.shadow(band([(x0, y0), (x1, y1)], [w] * 2), 1.6, 1.4, .4); return s.satin(*sides(spread([(x0, y0), (x1, y1)], 24), [w] * 24), t, colour, **k)
    def ring(s, x, y, r, colour='#f3efe2', w=1.1, flat=.24, seed=0):
        """a ring on the water where something fell or a fish rose"""
        q_ = np.random.default_rng(seed)
        for q, dy, dark in ((1., -w * .9, 1), (1., 0, 0), (.6, -w * .8, 1), (.6, 0, 0), (.24, 0, 0)):
            a = q_.uniform(0, 6); e = a + 6.2
            while a < e:
                l = q_.uniform(.35, 1.); near = .5 + .5 * math.sin(a + l / 2); t = np.linspace(a, min(a + l, e), 7)
                if q_.random() < .55 + .5 * near: s.line(np.stack([x + np.cos(t) * r * q, y + dy + np.sin(t) * r * flat * q], 1), w * (.65 + .5 * near) * (.85 if q < 1 else 1), '#2c4f5c' if dark else mix('#a9c6ca', colour, near), shadow=.12, alpha=.6 if dark else .92)
                a += l + q_.uniform(.03, .2)
    # ================================================================ trees and plants
    def limb(s, p, w0, w1, colours=('#2f2622', '#5a463a', '#92745a'), w=1.):
        """a trunk, a bough, a rope: rows of stem stitch side by side, light on one side"""
        p = np.asarray(p, np.float32); p = curve(p, 6) if len(p) < 9 else p; n = max(1, int(round(w0 / (w * .8)))); d = np.gradient(p, axis=0); d /= np.hypot(*d.T)[:, None] + 1e-6; o = np.stack([-d[:, 1], d[:, 0]], 1); o = o * (1 if (o @ [s.lx, s.ly]).mean() > 0 else -1); ww = np.linspace(w0, w1, len(p))[:, None]
        for i in range(n): f = (i + .5) / n - .5 if n > 1 else 0; s.line(p + o * ww * f, [w, max(.55, w * (.8 if n > 1 else w1 / max(w0, .1)))] if n > 1 else [max(.6, w0), max(.5, w1)], ramp(list(colours), (i + .5) / n), 'stem', sheen=.25)
    def tuft(s, x, y, r_, colours, n=None, L=3., w=1., flat=.8, seed=1, turn=None, spread_=1.4):
        """a bunch of leaves or needles: small stitches falling outward, dark ones first, lit ones last on the side of the light"""
        r = np.random.default_rng(seed); n = n or int(max(24, r_ * r_ / (w * w) * 1.4)); a = r.uniform(0, 2 * PI, n); q = np.sqrt(r.random(n)) * r_; dx, dy = np.cos(a) * q, np.sin(a) * q * flat; t = np.clip(.46 + (dx * s.lx * .5 + dy / flat * s.ly * .7) / r_ * .72 + r.normal(0, .14, n), 0, 1); i = np.argsort(t + r.normal(0, .1, n)); dx, dy, t = dx[i], dy[i], t[i]; g = (np.arctan2(dy + r_ * .22, dx) if turn is None else turn(dx, dy)) + r.normal(0, .42 * spread_, n); l = L * r.uniform(.6, 1.25, n) / 2; X, Y = x + dx, y + dy; s.many(X - np.cos(g) * l, Y - np.sin(g) * l, X + np.sin(g) * l * .12, Y - np.cos(g) * l * .12, X + np.cos(g) * l, Y + np.sin(g) * l, w * r.uniform(.8, 1.15, n), ramp(list(colours), t) * (1 + r.normal(0, .06, n))[:, None], shadow=.5)
    TREES = {'oak': ['#4a2f22', '#7d4a24', '#b06f2c', '#d9a044', '#f0c468'], 'summer': ['#22382a', '#3a5a34', '#628042', '#98a855', '#c9cf80'], 'birch': ['#8a6420', '#c08c2a', '#e6b83c', '#f7dc7a'], 'poplar': ['#2f4a2c', '#577a38', '#8fa648', '#cfd078'], 'blossom': ['#a8647a', '#d493a4', '#f2c6ca', '#fff0ea'], 'spruce': ['#12282a', '#1f3f38', '#3c6048', '#7c8e58'], 'larch': ['#7a4c1c', '#b5792a', '#e0ab42', '#f8d880'], 'pine': ['#16302c', '#28483a', '#4a6a44', '#8a9a58'], 'cypress': ['#14261f', '#24402f', '#40603c', '#6f8450']}
    def tree(s, kind, x, y, h, colours=None, seed=1, wide=1.):
        """x, y = foot of the trunk. kinds: oak and summer and blossom (round heads on boughs), birch, poplar, cypress, spruce, larch, pine. colours = leaves from shade to light"""
        r = np.random.default_rng(seed * 77 + 5); cs = [rgb(c) for c in (colours or s.TREES[kind])]; w = float(np.clip(h / 85, .62, 1.35))
        if kind in ('spruce', 'larch'):
            sp = kind == 'spruce'; wd, drop, gap = .40 * wide, .35 if sp else .12, 0 if sp else .2; lean = r.normal(0, .012) * h; s.limb([(x, y), (x + lean / 2, y - h / 2), (x + lean, y - h)], max(w * 1.2, h * .03), w * .7, ('#33261f', '#5d4433', '#8d6a4c'), w * .8); v, S = .03, []
            while v < .93:
                S += [(v + r.normal(0, .008), q, h * wd * v ** .85 * r.uniform(.72, 1.18) * .62 + w) for q in (-1, 1) if r.random() >= gap] + ([(v, r.choice([-1, 1]) * .35, h * wd * v ** .85 * .5)] if v > .1 else []); v += (.021 + .02 * r.random()) * (1 + gap)
            for v, q, l in S:
                px, py = x + lean * (1 - v), y - h * (1 - v); b = curve([(px, py), (px + q * l * .5, py + l * drop * .35), (px + q * l, py + l * drop * (1. if sp else .4) - l * .06)], 5); p = spread(b, max(3, int(l / w))); n = len(p); t = np.linspace(0, 1, n)
                for o in range(2): L = w * r.uniform(1.6, 3.2, n) * (1.15 - .5 * t); a = PI / 2 - np.sign(q) * r.uniform(.25, .95, n); X, Y = p[:, 0] + r.normal(0, w * .3, n), p[:, 1] - o * w * .8; s.many(X, Y, X + np.cos(a) * L * .5, Y + np.sin(a) * L * .55, X + np.cos(a) * L, Y + np.sin(a) * L, w, ramp(cs, np.clip(.18 + .32 * t + .16 * (q * s.lx > 0) + .2 * o + r.normal(0, .11, n), 0, 1)), sheen=.35, shadow=.5)
        elif kind == 'birch':
            lean = r.normal(0, .05) * h; T = curve([(x, y), (x + lean * .3, y - h * .35), (x + lean * .7, y - h * .7), (x + lean, y - h * .97)], 12); B = []
            for i in range(20): t = r.uniform(.28, .97); q = T[int(t * (len(T) - 1))]; g = 1 if i % 2 else -1; l = h * .3 * wide * (1.08 - t) ** .6 * r.uniform(.6, 1.15); B.append(curve([q, (q[0] + g * l * .5, q[1] - l * .55), (q[0] + g * l * .95, q[1] - l * .25), (q[0] + g * l * 1.12, q[1] + l * r.uniform(.3, .75))]))
            for i in r.permutation(20):
                b = B[i]; s.line(b, w * .55, '#5c4238', shadow=.2); p = spread(b, max(6, int(length(b) / (w * 1.5)))); n = len(p) * 4; j = r.integers(len(p) // 5, len(p), n); X, Y = p[j, 0] + r.normal(0, w * 2.6, n), p[j, 1] + np.abs(r.normal(0, w * 4.2, n)) - w * 2; t = np.clip(.42 + (X - x) * s.lx / h * .9 + (y - h * .55 - Y) / h * .6 + r.normal(0, .22, n), 0, 1); a = PI / 2 + r.normal(0, .5, n); l = w * r.uniform(.8, 1.5, n); k = np.argsort(t); s.many((X - np.cos(a) * l)[k], (Y - np.sin(a) * l)[k], X[k], Y[k], (X + np.cos(a) * l)[k], (Y + np.sin(a) * l)[k], w * 1.05, ramp(cs, t[k]), shadow=.45)
                if i == 6:
                    q = max(1.2, min(h * .034, 1.6 + h * .014)); a, d = sides(T, [q, q * .8, q * .3]); s.satin(a, d, w * .9, '#efe8dc', sheen=.35)
                    for t in r.uniform(.02, .75, int(h / 5)): c = T[int(t * (len(T) - 1))]; e = q * (.5 - t * .3); f = r.choice([-1, 1]); s.one(c[0] - e * f, c[1], c[0] + e * f * r.uniform(-.2, .7), c[1] + w * .3, w * .8, '#3a302c', shadow=.1)
        elif kind in ('poplar', 'cypress'):
            s.limb([(x, y), (x, y - h * .5)], h * .03, h * .015, w=w); n = int(26 * wide + h / 8)
            for t in np.sort(r.uniform(0, 1, n)): q = math.sin(PI * min(1, .12 + t * .86)) ** .7; R = h * (.055 if kind == 'cypress' else .07) * (.5 + .6 * q) * wide; s.tuft(x + r.normal(0, .4) * h * .07 * q * wide, y - h * (.09 + .86 * t), R, cs, L=w * 2.8, w=w * .95, flat=1.5, seed=int(r.integers(1e6)), turn=lambda dx, dy: -PI / 2 + dx / R * .5)
        elif kind == 'pine':
            T = curve([(x, y), (x + r.normal(0, .02) * h, y - h * .3), (x + r.normal(.02, .03) * h, y - h * .62), (x + r.normal(0, .04) * h, y - h * .9)], 12); n = len(T); fox = ('#7a3f26', '#b9683a', '#eaa066'); s.limb(T[:n // 2 + 1], h * .045, h * .036, ('#3a2a26', '#6e4e40', '#a07658'), w); s.limb(T[n // 2:], h * .036, h * .014, fox, w); P = [(T[-1][0], T[-1][1] - h * .02, h * .15)]
            for i, t in enumerate((.52, .62, .7, .78, .86, .93)): q = T[int(t * (n - 1))]; g = 1 if (i + seed) % 2 else -1; l = h * wide * r.uniform(.14, .27) * (1.35 - t * .5); e = (q[0] + g * l, q[1] - l * r.uniform(.15, .5)); s.limb([q, (q[0] + g * l * .5, q[1] - l * .02), e], h * .015, h * .008, fox, w * .8); P += [(e[0], e[1] - h * .012, h * r.uniform(.09, .14)), (q[0] + g * l * .5, q[1] - l * .22, h * r.uniform(.07, .1))]
            for px, py, R in sorted(P, key=lambda p: -p[1]): s.tuft(px, py, R, cs, int(R * R / (w * w) * 1.1), w * 3.6, w * .9, .42, int(r.integers(1e6)), lambda dx, dy: np.arctan2(-R * .5 - np.abs(dy), dx * 1.3), 1.)
        else:
            E, bark = [], ('#2f2622', '#5a463a', '#92745a')
            def grow(px, py, a, l, wd, lev):
                aa = a + np.r_[0, np.cumsum(r.normal(0, .1, 6))]; p = np.cumsum(np.vstack([[px, py], np.stack([np.cos(aa), np.sin(aa)], 1) * l / 7]), 0); s.limb(p, wd, wd * .66, bark, w * .9); q = p[-1]
                if lev == 0 or wd < .7: E.append(q); return
                m = 3 if lev > 1 else 2
                for j in range(m): grow(*q, a * .82 - PI / 2 * .18 + (j - (m - 1) / 2) * r.uniform(.55, .85) + r.normal(0, .1), l * r.uniform(.6, .82), wd * .62, lev - 1)
                if lev > 1: grow(*p[4], a + r.choice([-1, 1]) * r.uniform(.8, 1.1), l * .6, wd * .4, lev - 2)
            grow(x, y, -PI / 2 + r.normal(0, .05), h * .27, h * .075, 3); cx, cy = x, y - h * .62; B = [(*e, h * r.uniform(.085, .125)) for e in E]
            for _ in range(int(26 * wide)): a, q = r.uniform(0, 2 * PI), r.random() ** .5; B.append((cx + math.cos(a) * q * h * .43 * wide, cy + math.sin(a) * q * h * (.33 if math.sin(a) < 0 else .25), h * r.uniform(.08, .125)))
            for bx, by, R in sorted(B, key=lambda b: -b[1] * .5 + r.normal(0, h * .08)): g = np.clip(.5 + (bx - cx) / (h * .45 * wide) * s.lx * .24 + (by - cy) / (h * .33) * s.ly * .3, 0, 1); s.tuft(bx, by, R, [mix(q, cs[0], .55 * (1 - g)) for q in cs], int(max(30, R * R / (w * w) * 1.5)), w * 2.5, w * .92, .74, int(r.integers(1e6)), None, 1.5)
    def woods(s, x0, x1, y, h, kinds=('oak', 'birch', 'summer', 'spruce', 'larch', 'oak'), haze=None, k=.3, thick=1., seed=1, w=.8):
        """a wood in the distance: small trees crowded behind one another, the further rows paler. y, h numbers or f(x)"""
        r = np.random.default_rng(seed); Y, Hh = (y if callable(y) else lambda x: y), (h if callable(h) else lambda x: h * (.8 + .4 * float(drift(x / 30, seed)))); hz = haze or '#8f93a4'
        for row in range(3):
            x = x0
            while x < x1:
                n = kinds[r.integers(len(kinds))]; H = Hh(x) * (1.15 - .28 * row) * r.uniform(.6, 1.12); by = Y(x) - (2 - row) * Hh(x) * .16; cs = [mix(q, hz, k * (1 - row * .3)) for q in s.TREES[n]]; cs = [mix(q, '#8f4a34', .5) for q in cs] if n == 'oak' and r.random() < .35 else cs
                if n not in ('spruce', 'larch', 'cypress', 'poplar'):
                    for j in range(5): s.tuft(x + r.normal(0, H * .18), by - H * .22 - r.random() * H * .5, H * .36 * r.uniform(.5, .75), cs, L=w * 2.3, w=w, flat=.85, seed=int(r.integers(1e6)), spread_=1.6, n=int(max(16, (H * .23 / w) ** 2 * .9)))
                else:
                    m = int(H / (w * 1.25)); t = np.linspace(.02, 1, m) ** .9
                    for g in (-1, 1): l = (H * .16 * t + w) * r.uniform(.55, 1.6, m); X = np.full(m, x, np.float32); V = by - H * (1 - t); s.many(X, V, X + g * l * .5, V + l * .4, X + g * l, V + l * r.uniform(.5, .95, m), w * 1.15, ramp(cs, np.clip(.3 + .25 * (g * s.lx > 0) + r.normal(0, .16, m), 0, 1)), sheen=.3)
                x += Hh(x) * r.uniform(.22, .5) / thick
    def leaf(s, x, y, a, L, B, colour, w=.9, gap=.86, vein=None, **k):
        """a leaf or a feather in fishbone stitch: foot at x, y, pointing to a (degrees), L long, B broad; the half towards the light is lighter"""
        t0 = math.radians(a); ca, sa = math.cos(t0), math.sin(t0); n = max(3, int(L / (w * gap))); t = np.linspace(.04, .98, n); h = B * np.sin(PI * t ** .8) ** .8 / 2; sp = .22 * L; cs = colour if isinstance(colour, list) else [lit(colour, .78), mix(colour, '#fff0c4', .22)]
        for g in (-1, 1):
            c = cs[-1] if (-sa * s.lx + ca * s.ly) * g > 0 else cs[0]; u0, u1, v0, v1 = t * L - sp * .4, t * L + sp * .35 * np.sin(PI * t), np.full(n, -.25 * w * g), g * h; um = u0 * .45 + u1 * .55; s.many(x + u0 * ca - v0 * sa, y + u0 * sa + v0 * ca, x + um * ca - v1 * .6 * sa, y + um * sa + v1 * .6 * ca, x + u1 * ca - v1 * sa, y + u1 * sa + v1 * ca, w, rgb(c) * (1 + s.r.normal(0, .045, n))[:, None], **{'sheen': .5, 'shadow': .36, **k})
        if vein is not None: s.line([(x, y), (x + ca * L * .92, y + sa * L * .92)], w * .6, vein, shadow=.1)
    def flower(s, x, y, r_, petals=5, colour='#fbf3ea', heart='#d9a92e', side=0., stamens=14, seed=1, tip=None, w=.8, turn=None):
        """an open flower: petals in long stitch from the rim inwards, stamens with a knot on each. side 0 seen from the front .. .8 from the side"""
        r = np.random.default_rng(seed); a0 = r.uniform(0, 360) if turn is None else turn; q = math.radians(r.uniform(0, 360)); sq = 1 - side; tilt = lambda p: (np.asarray(p, np.float32) - [x, y]) @ np.float32([[1, 0], [0, 1]]) * [1, sq] + [x, y]; col = [rgb(c) for c in (colour if isinstance(colour, list) else [mix(lit(colour, .66), '#8fa07a', .35), lit(colour, .93), mix(colour, '#ffffff', .6)])]
        for i in r.permutation(petals):
            a = math.radians(a0 + i * 360 / petals + r.normal(0, 4)); R = r_ * r.uniform(.9, 1.06); B = R * min(1.05, 5.2 / petals) * .43; u = np.float32([(0, .05), (.35, .42), (.72, .98), (.93, .62), (1., .10), (.95, -.55), (.70, -1.), (.35, -.44)]) * [R, B]; s.shadow(tilt(curve(np.stack([x + u[:, 0] * math.cos(a) - u[:, 1] * math.sin(a), y + u[:, 0] * math.sin(a) + u[:, 1] * math.cos(a)], 1), 6, True)), r_ * .05, r_ * .05, .38); p = np.stack([x + u[:, 0] * math.cos(a) - u[:, 1] * math.sin(a), y + u[:, 0] * math.sin(a) + u[:, 1] * math.cos(a)], 1); P = Shape(tilt(curve(p, 6, True)))
            s.area(P, lambda X, Y: ramp(col if tip is None else [*col, tip], np.clip(.02 + np.hypot(X - x, (Y - y) / sq) / R * .95 - .5 * np.exp(-P.edge(X, Y) / (R * .045)) + (drift(X / 3, Y / 3) - .5) * .3 + (math.cos(a) * s.lx + math.sin(a) * s.ly) * .14, 0, 1)), lambda X, Y: np.degrees(np.arctan2((Y - y), X - x)), w=w, length=r_ * .5, cover=2.8, pad=.7, vary=.02, shadow=.24, sheen=.4)
        if stamens:
            a = r.uniform(0, 2 * PI, stamens); l = r_ * r.uniform(.28, .62, stamens); ex, ey = x + np.cos(a) * l, y + np.sin(a) * l * sq - r_ * .1 * side; s.many(np.full(stamens, x), np.full(stamens, y), (x + ex) / 2, (y + ey) / 2 - .4, ex, ey, .38, mix(heart, '#fff6d8', .5), shadow=.3); s.knots(ex, ey, r_ * .055 + .25, mix(heart, '#a85a1c', .35))
        s.knots(x + r.normal(0, r_ * .05, 5), y + r.normal(0, r_ * .05 * sq, 5), r_ * .07 + .3, mix(heart, '#8a9a3c', .5))
    def bud(s, x, y, r_, a=-90, colours=('#a9b48c', '#f3ecdc', '#fffdf6'), cup='#6f8248'):
        """a closed flower on its little stalk; a = where it points"""
        q = math.radians(a); d = np.float32([math.cos(q), math.sin(q)]); e = np.float32([x, y]); f = e - d * r_ * 2.6; s.line([f, e], .9, cup); s.area(ellipse(*(e + d * r_ * .5), r_ * 1.1, r_ * .9, a), list(colours), a, w=min(.8, r_ * .25), pad=.6); [s.leaf(*(e - d * r_ * .55), a + g, r_ * 1.2, r_ * .6, cup, w=.6) for g in (-32, 0, 32)]
    def branch(s, points, w0, w1, colours=('#2e2523', '#5d4a40', '#9a8068'), twigs=5, leaves=0, leafs=('#4f6a32', '#a3b356'), size=12, seed=1):
        """a bough through points, thick to thin, knotted, with twigs and leaves; gives [(x, y, degrees), ...], the places where flowers, buds or fruit may sit"""
        r = np.random.default_rng(seed); p = curve(points, 10) if len(points) < 12 else np.asarray(points, np.float32); d = np.gradient(p, axis=0); a = np.degrees(np.arctan2(d[:, 1], d[:, 0])); at = lambda t: int(t * (len(p) - 1)); out, T = [], []
        for i in range(twigs):
            j = at((i + r.uniform(.3, .9)) / max(1, twigs)); g = 1 if (i + seed) % 2 else -1; q, b = p[j], math.radians(a[j] + g * r.uniform(28, 62)); l = size * r.uniform(1.3, 2.6); e = q + l * np.float32([math.cos(b), math.sin(b)]); m = (q + e) / 2 + r.normal(0, l * .08, 2); s.limb([q, m, e], max(.9, w1 * .8), .7, colours, .8); T += [(*e, math.degrees(b)), (*m, math.degrees(b) + 40 * g)]
        s.limb(p, w0, w1, colours, 1.1)
        for j in r.integers(0, len(p), int(length(p) / 26)): s.knots([p[j, 0]], [p[j, 1]], w0 * .16 + .5, colours[1])
        out = [(*p[at(t)], a[at(t)] + r.choice([-70, 70])) for t in np.linspace(.06, .98, max(3, int(length(p) / (size * 1.5))))] + T
        for i in range(leaves): q = out[r.integers(len(out))]; s.leaf(q[0], q[1], q[2] + r.normal(0, 25), size * r.uniform(.8, 1.4), size * .5, [rgb(leafs[0]), rgb(leafs[1])], vein='#d6d59a')
        return out
    def plant(s, kind, x, y, h, colours=None, seed=1):
        """herbs and house plants, foot at x, y: basil, rosemary, chives, thyme, mint, fern, geranium, lavender"""
        r = np.random.default_rng(seed); g = colours or {'basil': ['#2f5a2c', '#79a544'], 'rosemary': ['#38564a', '#93a98a'], 'chives': ['#3a6a38', '#8fb75a'], 'thyme': ['#46603c', '#a3b06c'], 'mint': ['#2c6145', '#86b780'], 'fern': ['#2f5c34', '#8db350'], 'geranium': ['#3c6436', '#94ad58'], 'lavender': ['#5c7460', '#a3b29a']}[kind]; g = [rgb(c) for c in g]; stem = mix(g[0], '#6b5a34', .35); n = {'chives': 34, 'rosemary': 13, 'thyme': 20, 'lavender': 16}.get(kind, 9); S = []
        for i in range(n): f = (i + .5) / n * 2 - 1; l = h * r.uniform(.62, 1.) * (1 - .22 * abs(f)); o = f * h * {'chives': .34, 'rosemary': .34, 'lavender': .4}.get(kind, .42) + r.normal(0, h * .03); S.append(curve([(x + f * h * .13, y), (x + f * h * .15 + o * .22, y - l * .5), (x + f * h * .1 + o, y - l * (1 - .1 * abs(f)))], 9))
        for i in r.permutation(n):
            p = S[i]; t0 = r.uniform(.75, 1.15); c = [lit(q, t0) for q in g]
            if kind == 'chives':
                s.line(p, [1.5, 1.4, .6], mix(c[0], c[1], r.random()), 'split', sheen=.5)
                if r.random() < .16: s.tuft(*p[-1], h * .055, ['#6d4a86', '#a77bb8', '#e0bfe0'], L=2.4, w=.7, flat=.9, seed=int(r.integers(1e6)))
                continue
            s.line(p, [1.3, .7], stem, 'stem'); L = length(p); step = {'rosemary': 1.7, 'thyme': 3.2, 'fern': 2.6, 'lavender': 3.4}.get(kind, h * .115); m = max(3, int(L * (.86 if kind != 'geranium' else .5) / step)); q = spread(p, m * 6); d = np.degrees(np.arctan2(*np.gradient(q, axis=0).T[::-1]))
            for j in range(m):
                u = 1 - j / m * .86; k = int(u * (len(q) - 1)); b, a = q[k], d[k]
                if kind in ('basil', 'mint'):
                    z = h * (.13 + .13 * (1 - u) ** .5) * r.uniform(.8, 1.15)
                    for e in (-1, 1): s.leaf(*b, a + e * r.uniform(38, 78) * (.35 + (1 - u) * 1.6 if j == 0 else 1), z, z * (.62 if kind == 'basil' else .5), c, vein=mix(c[1], '#e9efb0', .4))
                elif kind in ('rosemary', 'lavender'):
                    z = (h * .10 if kind == 'rosemary' else h * .13) * r.uniform(.7, 1.1); e = np.array([-1, 1, -.5, .5]); v = np.radians(a + e * r.uniform(30, 58, 4)); s.many(np.full(4, b[0]), np.full(4, b[1]), b[0] + np.cos(v) * z * .5, b[1] + np.sin(v) * z * .5 - .3, b[0] + np.cos(v) * z, b[1] + np.sin(v) * z, .85, np.array([mix(c[0], c[1], w) for w in r.random(4)]))
                    if kind == 'lavender' and u > .72: s.knots(b[0] + r.normal(0, .8, 3), b[1] + r.normal(0, .8, 3), 1.2, mix('#5c4a94', '#b79ad8', r.random()))
                elif kind == 'thyme':
                    for e in (-1, 1): s.leaf(*b, a + e * 58, h * .055, h * .035, c, w=.7)
                elif kind == 'fern':
                    for e in (-1, 1): s.leaf(*b, a + e * (62 - 18 * (1 - u)), h * .26 * math.sin(PI * min(1, (1 - u) * .9 + .1)) + 1.2, h * .045 + .8, c, w=.75)
                else:
                    z = h * .16 * r.uniform(.8, 1.2); cx, cy = b[0] + r.normal(0, h * .1), b[1] + r.normal(0, h * .05); t = np.linspace(0, 2 * PI, 40, endpoint=False); s.area(np.stack([cx + np.cos(t) * z * (1 + .1 * np.sin(6 * t)), cy + np.sin(t) * z * .8 * (1 + .1 * np.sin(6 * t))], 1), lambda X, Y: ramp([c[0], c[1]], np.clip(np.hypot(X - cx, Y - cy) / z, 0, 1)), 'out', w=.85, pad=.6)
            if kind == 'geranium' and i % 3 == 0:
                for _ in range(9): o = r.normal(0, h * .06, 2); s.flower(p[-1][0] + o[0], p[-1][1] + o[1] * .8, h * .05, 5, '#d8432f', '#ffe0b0', stamens=0, seed=int(r.integers(1e6)))
    def reeds(s, x0, x1, y, h, n=15, colours=('#8a8a44', '#a88a3e', '#6f7a40', '#b99a52'), plumes=.7, side=1, seed=3):
        """reeds: stems, long leaves that bend and break, plumes hanging to one side. y number or f(x)"""
        r = np.random.default_rng(seed); xs = r.permutation(np.sort(r.uniform(0, 1, n))); Y = y if callable(y) else lambda x: y
        for i, f in enumerate(xs):
            bx, H, t = x0 + (x1 - x0) * f, h * r.uniform(.62, 1) * (.72 + .28 * (f if side > 0 else 1 - f)), i / n; by = Y(bx) + r.normal(0, 2.6); lean = -side * H * r.uniform(.02, .16); st = curve([(bx, by), (bx + lean * .2, by - H * .4), (bx + lean * .55, by - H * .75), (bx + lean, by - H)], 12); gr = mix(colours[r.integers(len(colours))], '#4c5a3c', .25 * (1 - t)) * (.62 + .42 * t); s.line(st, 1.1 + .45 * t, gr, 'stem')
            for j in range(r.integers(2, 5)):
                q = st[int(len(st) * r.uniform(.12, .78))]; g = r.choice([-1, 1]); l = H * r.uniform(.2, .42); a = r.uniform(.25, .75); b = curve([q, (q[0] + g * l * .45 * a, q[1] - l * .62), (q[0] + g * l * (.9 * a + .15), q[1] - l * r.uniform(.25, .85))], 12); wd = r.uniform(3, 5) * (.8 + .3 * t); cc = mix(gr, '#e6cf84' if r.random() < .4 else '#8f9a4e', r.uniform(.1, .6)); s.area(band(b, [wd * .4, wd, wd * .75, .3]), cc, w=1.1, length=14, sheen=.6, wild=.03); s.line(b[2:-3], .65, cc * .7, shadow=.1)
            if r.random() < plumes:
                tip = st[-1]; L = H * r.uniform(.14, .2); P = spread(curve([(tip[0], tip[1] + L * .1), (tip[0] + lean * .05 - side * L * .05, tip[1] - L * .45), (tip[0] - side * L * .24, tip[1] - L * .85)]), 15)
                for m in range(15):
                    l = L * (.34 * math.sin(PI * min(1, m / 14 * .8 + .16)) + .05)
                    for o in range(3): g = -side if o else side; z = l * r.uniform(.65, 1.1) * (1 if o else .55); e = (P[m, 0] + g * z * r.uniform(.42, .8), P[m, 1] - z * r.uniform(-.25, .5)); tw = curve([P[m], ((P[m, 0] + e[0]) / 2, (P[m, 1] + e[1]) / 2 - z * .16), e], 5); cc = mix(['#7a5348', '#a87a5c', '#d0a474', '#ecd09c'][r.integers(4)], '#f4dcaa', .2 * t) * (.88 + .22 * t); s.line(tw, .5, cc * .8, shadow=.2); X, V = spread(tw, 6)[1:].T; a = r.normal(.9, .4, 5); s.many(X, V, X + g * np.cos(a), V + 1.3 * np.sin(a), X + g * 2.7 * np.cos(a), V + 2.7 * np.sin(a), .9, cc)
    # ================================================================ stones, walls, houses, vessels
    ROCK = ['#6f7d88', '#82909a', '#5d6b76', '#77857f', '#98a09c', '#8c8076', '#a3937f', '#6e6a6c', '#927468', '#b3aa9c', '#56636b']
    def pebble(s, x, y, R, colour, r=None, flat=None, turn=None, w=None, vein=0.):
        """one small stone in satin of its own direction"""
        r = r or s.r; f = flat or r.uniform(.42, .7); a = r.normal(0, .3) if turn is None else math.radians(turn); w = w or float(np.clip(R * .28, .6, 1.02)); t = np.linspace(0, 2 * PI, 16, endpoint=False); q = R * (1 + .1 * np.cos(2 * t + r.uniform(0, 6)) + .09 * np.cos(r.integers(3, 6) * t + r.uniform(0, 6))) * (np.abs(np.cos(t)) ** 2.6 + np.abs(np.sin(t)) ** 2.6) ** (-1 / 2.6) * .93; p = np.stack([np.cos(t) * q, np.sin(t) * q * f], 1) @ np.float32([[math.cos(a), math.sin(a)], [-math.sin(a), math.cos(a)]]) + [x, y]; p = curve(p, 4, True); m = len(p); p = np.roll(p, int(r.integers(0, m)) if r.random() < .4 else int(r.normal(0, m * .06)), 0); A, B = p[:m // 2 + 1], np.vstack([p[m // 2:], p[:1]])[::-1]
        s.many([x - R * .5 - s.lx * R * .12], [y + R * f * .3], [x - s.lx * R * .12], [y + R * f * .34], [x + R * .5 - s.lx * R * .12], [y + R * f * .3], R * f * 2.1, '#20262e', sheen=0, shadow=0, alpha=.5, arch=0); n = max(3, int(max(length(A), length(B)) / (w * .78))); A, B = spread(A, n), spread(B, n); mid = (A + B) / 2; j = np.clip(r.normal(.5, .12, n), .25, .75)[:, None]; hue = rgb(colour) * (1 + r.normal(0, .05, n))[:, None]
        if vein: hue = np.where((np.abs((mid[:, 0] - x) * math.cos(vein) + (mid[:, 1] - y) * math.sin(vein)) / R < .16)[:, None], rgb('#e9e2d2'), hue)
        cut = [0 * j, j, 0 * j + 1] if R < 8 else [0 * j, j * .5, j * .5 + .34, 0 * j + 1]
        for q0, q1 in zip(cut[:-1], cut[1:]): a0, b0 = A + (B - A) * np.maximum(0, q0 - .04), A + (B - A) * q1; m0 = (a0 + b0) / 2; l = np.clip(.98 + ((m0[:, 0] - x) * s.lx * .42 + (m0[:, 1] - y) / f * s.ly * .58) / R, .5, 1.5)[:, None]; s.many(*a0.T, *m0.T, *b0.T, w, hue * l, sheen=.35, shadow=.4, arch=.25)
    def stones(s, y0, y1, size=(4, 14), x0=0, x1=None, colours=None, light=None, skip=None, seed=1, grit=True):
        """a shore, a path, gravel: every stone its own, far ones small. y0 number or f(x); light(x, y) = 1 dry, less wet or shaded; skip(x, y) leaves places free"""
        x1 = s.w if x1 is None else x1; cs = [rgb(c) for c in (colours or s.ROCK)]; r = np.random.default_rng(seed); Y = y0 if callable(y0) else lambda x: y0; top = min(Y(x) for x in np.linspace(x0, x1, 30)); lg = light or (lambda x, y: 1.); ok = lambda x, y: y > Y(x) and not (skip and skip(x, y)); z = lambda y: size[0] + (size[1] - size[0]) * max(0, (y - top) / max(1, y1 - top))
        if grit:
            for _ in range(int((x1 - x0) * (y1 - top) / 45)):
                x, y = r.uniform(x0 - 3, x1 + 3), r.uniform(top, y1 + 3)
                if ok(x, y - 1.5): s.pebble(x, y, z(y) * r.uniform(.3, .55), cs[r.integers(len(cs))] * r.uniform(.45, .7) * lg(x, y), r)
        y = top
        while y < y1 + size[1]:
            R0 = z(y); x = x0 - R0 * r.random()
            while x < x1 + R0:
                R = R0 * (.5 + r.random() ** 2.2 * 1.05); py = y + r.normal(0, R0 * .22)
                if ok(x, py - R * .3): s.pebble(x, py, R, mix(cs[r.integers(len(cs))], '#efe7d8', .85 if r.random() < .05 else .05) * r.uniform(.84, 1.06) * lg(x, py), r, vein=r.uniform(.1, 3) if r.random() < .1 else 0)
                x += R * r.uniform(1.3, 1.75)
            y += R0 * .7
    def stone(s, kind, x, y, R, seed=1, turn=None, colours=None):
        """one large stone lying flat, R = half its width: 'slate' banded, 'quartz' with white veins, 'granite' with crystals, 'plain'. Broken into planes, each sewn its own way"""
        r = np.random.default_rng(seed * 31 + 7); tn = math.radians(r.normal(0, 6) if turn is None else turn); t = np.linspace(0, 2 * PI, 9, endpoint=False) + r.normal(0, .1, 9); q = 1 + r.normal(0, .06, 9); rot = lambda q: np.asarray(q, np.float32) @ np.float32([[math.cos(tn), math.sin(tn)], [-math.sin(tn), math.cos(tn)]]); p = curve(rot(np.stack([np.cos(t) * q, np.sin(t) * q * r.uniform(.5, .64)], 1) * R), 8, True) + [x, y]; low = p + [0, R * .15]; a, b = p[:, 0].argmin(), p[:, 0].argmax(); S = Shape(np.vstack([p])); hull = cv2.convexHull(np.vstack([p, low]).astype(np.float32))[:, 0]; s.shadow(hull, R * .11, R * .09, .72, (.1, .15, .25)); s.shadow(hull, R * .03, R * .03, .5, (.1, .12, .2))
        C = [rgb(c) for c in (colours or {'slate': ('#2f443d', '#56756a', '#86a392', '#c9d8bd'), 'quartz': ('#26323f', '#48596b', '#7689a0', '#b9c8d4'), 'granite': ('#6f4038', '#b07465', '#d9a48f', '#f6d6bd'), 'plain': ('#4a4640', '#857c70', '#b8ac98', '#e6dcc6')}[kind])]; m = 5; pc = rot(np.stack([r.uniform(-.7, .7, m), r.uniform(-.42, .42, m)], 1) * R) + [x, y]; pl = np.stack([(pc[:, 0] - x) / R * s.lx * .22 + (pc[:, 1] - y) / R * s.ly * .34 + r.normal(0, .07, m), r.normal(0, .28, m)], 1)
        def which(X, Y): u, v = X + (drift(X / R * 4, Y / R * 4 + seed) - .5) * R * .22, Y + (drift(X / R * 4 + 9, Y / R * 4) - .5) * R * .18; d = np.hypot(u[:, None] - pc[None, :, 0], (v[:, None] - pc[None, :, 1]) * 1.3); e = np.sort(d, 1); return d.argmin(1), (e[:, 1] - e[:, 0]) / R
        s.area(hull, lambda X, Y: mix(C[0], C[1], .2 + .5 * drift(X / 9, Y / 3)) * .8, 2, w=1.07, length=R * .2, sheen=.25)
        def face(X, Y): e = S.edge(X, Y) / R; i, gap = which(X, Y); up = ((X - x) * s.lx * .5 + (Y - y) * s.ly * .85) / R; return ramp(C, np.clip(.44 + pl[i, 0] + up * .16 + (drift(X / R * 6 + seed, Y / R * 6, 2) - .5) * .34 + .2 * (gap < .05) * (pl[i, 0] > 0) + .24 * np.exp(-((e - .03) / .035) ** 2) * (up > .15), 0, 1))
        s.area(S, face, lambda X, Y: np.degrees(pl[which(X, Y)[0], 1] + tn + (drift(X / R * 3, Y / R * 3) - .5) * .3), w=1.07, length=R * .2, cover=3., wild=.05, shadow=.32)
        def seam(line, widths, col):
            q = rot(curve(np.array(line, np.float32) * R, 10)) + [x, y]; q = q[S.inside(q[:, 0], q[:, 1])]
            if len(q) > 5: q = q + np.stack([drift(q[:, 0] / 6, q[:, 1] / 6) - .5, drift(q[:, 0] / 5 + 5, q[:, 1] / 5) - .5], 1) * R * .05; s.area(band(q, [v * R for v in widths]), lambda X, Y: lit(col, .92 + pl[which(X, Y)[0], 0] * 1.1), w=1., length=R * .16, cover=2.8, under=0, sheen=.45, shadow=.3)
        if kind == 'slate':
            o = -.48
            while o < .5: wd = r.uniform(.035, .13); g = r.uniform(-.05, .05); seam([(-1.1, o + .22 + g), (-.5, o + .1), (.1, o + .02 + g), (.6, o - .1), (1.1, o - .2)], [wd * .5, wd, wd * .8, wd * 1.2, wd * .5], [mix(C[2], C[3], .5), C[0] * 1.1, C[3], C[1] * .85][r.integers(4)]); o += wd + r.uniform(.05, .13)
        if kind == 'quartz': g = r.uniform(-.3, .3); seam([(g + .52, -.9), (g + .3, -.42), (g + .12, -.12), (g - .16, .16), (g - .26, .42), (g - .52, .8)], [.05, .1, .15, .08, .13, .05], '#f6f0e2'); seam([(g + .02, .02), (g + .3, .02), (g + .57, .16), (1.05, .12)], [.06, .04, .03, .012], '#e9e4d8')
        if kind == 'granite':
            X, Y = x + r.uniform(-R, R, 170), y + r.uniform(-R, R, 170); o = S.inside(X, Y) & (S.edge(X, Y) > R * .06)
            for X_, Y_ in zip(X[o], Y[o]): m = r.integers(2, 5); a = r.uniform(0, PI); l = R * r.uniform(.018, .045); c = ['#2e262a', '#fdeedd', '#f3cdb8', '#4a3438', '#ffe6d2', '#c9b9b4'][r.integers(6)]; v = (np.arange(m) - (m - 1) / 2) * .9; q = l * r.uniform(.6, 1.1, m); s.many(X_ - np.cos(a) * q - np.sin(a) * v, Y_ - (np.sin(a) * q - np.cos(a) * v) * .75, X_ - np.sin(a) * v, Y_ + np.cos(a) * v * .75, X_ + np.cos(a) * q - np.sin(a) * v, Y_ + (np.sin(a) * q + np.cos(a) * v) * .75, 1., c, shadow=.28)
    def wall(s, shape, kind='stone', colour=None, size=4., seed=1, w=.95):
        """a flat surface: 'stone' laid courses, 'brick', 'board' upright planks, 'clap' level boards, 'plaster', 'tile' tiles or slates (a slope), 'thatch'. size = height of a course"""
        A = Shape(shape); r = np.random.default_rng(seed); c0 = rgb(colour if colour is not None else {'stone': '#97897a', 'brick': '#a8573f', 'board': '#8a3b2c', 'clap': '#c9b38a', 'plaster': '#e6d8bd', 'tile': '#5c6a80', 'thatch': '#b08d52'}[kind]); bx, by, bw, bh = A.box
        if kind in ('plaster', 'thatch'): return s.area(A, lambda x, y: lit(c0, .92 + .16 * drift(x / 7, y / 3)), 0 if kind == 'plaster' else 90, w=w, length=9, cover=2.4, flat=.6 if kind == 'plaster' else 0, vary=.02)
        if kind == 'board': return s.area(A, lambda x, y: lit(c0, .84 + .28 * _tab[3, (np.floor((x - bx) / size)).astype(int) & 255] - .3 * (((x - bx) % size) < .5)), 90, w=w, length=16, cover=2.5, wild=.02)
        s._under(A, lambda x, y: np.broadcast_to(c0, (np.size(x), 3)), .55); v, row = by + bh, 0
        while v > by:
            hh = size * r.uniform(.85, 1.25) if kind == 'stone' else size; u = bx - (r.uniform(0, size * 1.6) if kind == 'stone' else size * (row % 2) * (1.1 if kind == 'brick' else .55)); row += 1
            while u < bx + bw:
                l = size * (r.uniform(1., 2.6) if kind == 'stone' else 2.2 if kind == 'brick' else 1.1 if kind == 'tile' else 99); c = (mix(c0, ['#8c8f94', '#b7a58a', '#6f7a80', '#c9b698', '#9a8472'][r.integers(5)], r.uniform(.2, .6)) if kind == 'stone' else mix(c0, ['#d9c9a8', '#3a3a44', '#b98a70'][r.integers(3)], r.uniform(0, .28))) * r.uniform(.86, 1.12); g = .4 if kind != 'clap' else 0
                for q in np.arange(v - hh + w * .5 + g * .4, v - w * .3, w * .8):
                    X = np.linspace(u + g, u + l - g, 14 if l < 60 else 120); o = A.inside(X, np.full(len(X), q)); e = np.flatnonzero(np.diff(np.r_[0, o.astype(int), 0]))
                    for a, b in zip(e[::2], e[1::2]):
                        if b - a > 1: s.one(X[a], q, X[b - 1], q + r.normal(0, .12), w, c * (.8 if kind in ('tile', 'clap') and q > v - w else 1), sheen=.5 if kind == 'tile' else .2)
                u += l
            v -= hh
        return A
    def window(s, x, y, w, h, frame='#efe6d2', glass='#33404a', panes=(2, 2), glow='#ffc766', t=.9, lit_=None):
        """a window; at night there is light in it unless lit_=False"""
        on = s.night if lit_ is None else lit_
        if on: s.area(box(x, y, w, h), lambda a, b: mix(glow, '#fff0bf', np.clip(1 - np.hypot(a - x - w / 2, b - y - h * .4) / max(w, h), 0, 1)), 90, w=t, length=h, raw=True, sheen=.7)
        else: s.area(box(x, y, w, h), lambda a, b: mix(glass, '#9fb6c0', .45 * ease(.62, .9, (a - x) / w * .5 + 1 - (b - y) / h * .8)), 90, 'satin', w=t)
        for i in range(1, panes[0]): s.line([(x + w * i / panes[0], y), (x + w * i / panes[0], y + h)], t * .8, frame)
        for i in range(1, panes[1]): s.line([(x, y + h * i / panes[1]), (x + w, y + h * i / panes[1])], t * .8, frame)
        for a, b in (((x, y), (x + w, y)), ((x + w, y), (x + w, y + h)), ((x + w, y + h), (x, y + h)), ((x, y + h), (x, y))): s.line([a, b], t, frame)
    def house(s, x, y, w, wall='stone', colour=None, roof='#5c6a80', door='#3f6f5e', long=.8, floors=1, seed=1, arch=False, chimney=True, trim='#efe6d2', side=1):
        """a house seen from a corner: gable w wide with its foot at x, y (left), its long wall to the right (side=-1: to the left), long = length of that wall in w. stone, brick, board, clap or plaster"""
        k = w / 100; H, G = 52 * k * (.55 + .75 * floors), 52 * k; D = long * w * .8; P = (lambda u, v: (x + u, y - v)) if side > 0 else (lambda u, v: (x + w - u, y - v)); sz = 5.2 * k + 1.2; c = colour; sm = min(1., .7 + k * .3)
        s.wall([P(w, 0), P(w + D, 1 * k), P(w + D, H - 3 * k), P(w, H)], wall, None if c is None else lit(c, .78 if side * s.lx < 0 else 1.08), sz, seed, sm); s.wall([P(0, 0), P(w, 0), P(w, H), P(w / 2, H + G), P(0, H)], wall, None if c is None else lit(c, 1.05 if side * s.lx < 0 else .84), sz, seed + 1, sm); a0, a1, b0, b1 = np.array(P(w / 2, H + G + 5 * k)), np.array(P(w / 2 + D, H + G + 3 * k)), np.array(P(w + 7 * k, H - 8 * k)), np.array(P(w + 7 * k + D, H - 11 * k)); R = np.array([a0, a1, b1, b0]); s.shadow(R, 2.2 * k, 1.8 * k, .45); s._under(Shape(R), lambda X, Y: np.broadcast_to(rgb(roof), (np.size(X), 3)), .7); n = max(5, int(np.hypot(*(b0 - a0)) / (5.5 * k + 1))); r = np.random.default_rng(seed)
        for i in range(n - 1, -1, -1):
            f0, f1 = i / n, min(1.03, (i + 1.5) / n); m = max(4, int(D / (8 * k + 1.4)))
            for j in range(m + 1):
                g0, g1 = np.clip((j - .5 * (i % 2)) / m, 0, 1), np.clip((j + 1 - .5 * (i % 2)) / m, 0, 1)
                if g1 - g0 > .02: e = lambda f, g: (a0 + (b0 - a0) * f) * (1 - g) + (a1 + (b1 - a1) * f) * g; s.satin([e(f0, g0), e(f0, g1)], [e(f1, g0), e(f1, g1)], sm, mix(roof, ['#8a97a6', '#3f4650', '#a39a90', '#6f7d6c'][r.integers(4)], r.uniform(.0, .4)) * (1.1 + .05 * r.normal()), arch=.3)
            f = min(1.02, (i + 1) / n); s.line([a0 + (b0 - a0) * f, a1 + (b1 - a1) * f], .55, lit(roof, .5), shadow=.3, alpha=.85)
        s.line([a0, a1], 1.7 * sm, lit(roof, .8), 'cord')
        if chimney: u = w / 2 + D * .72; s.wall([P(u, H + G - 8 * k), P(u + 11 * k, H + G - 12 * k), P(u + 11 * k, H + G + 17 * k), P(u, H + G + 17 * k)], 'brick', None, 3 * k + 1, seed, sm); s.line([P(u - 1, H + G + 17 * k), P(u + 12 * k, H + G + 17 * k)], 1.3 * sm, '#4a4038')
        for q in (P(-6 * k, H - 8 * k), P(w + 7 * k, H - 8.5 * k)): s.satin(*sides(spread([P(w / 2, H + G + 5 * k), q], 12), [4 * k + .8] * 2), sm, trim, shadow=.6)
        dw, dh = 17 * k, 36 * k
        if arch: t = np.linspace(0, PI, 15); m = lambda q, h: np.vstack([[P(w / 2 - q, -.5)], [P(w / 2 - q * math.cos(v), h - q + q * math.sin(v)) for v in t], [P(w / 2 + q, -.5)]]); s.satin(m(31 * k, 62 * k), m(25 * k, 56 * k), sm, lambda v: lit('#c2ae90', .85 + .2 * math.sin(v * 60))); s.area(m(25.5 * k, 56 * k), '#ffbe5c' if s.night else '#1f2629', 0, raw=s.night, w=sm); [s.satin([P(w / 2 + g * (25 * k), 0.5), P(w / 2 + g * 10 * k, .5)], [P(w / 2 + g * 25 * k, 33 * k), P(w / 2 + g * 10 * k, 50 * k)], sm, door) for g in (-1, 1)]
        else: s.area([P(w * .5 - dw / 2, 0), P(w * .5 + dw / 2, 0), P(w * .5 + dw / 2, dh), P(w * .5 - dw / 2, dh)], door, 90, 'satin', w=sm); s.line([P(w * .5 - dw / 2, 0), P(w * .5 - dw / 2, dh), P(w * .5 + dw / 2, dh), P(w * .5 + dw / 2, 0)], sm, trim); s.knots([P(w * .5 + dw * .28, 0)[0]], [y - dh * .45], .5 + k * .6, '#e8c469')
        ww, wh = 13 * k, 19 * k; put = lambda u, v, f=1: s.window(min(P(u, 0)[0], P(u + ww * f, 0)[0]), P(0, v + wh)[1], ww * f, wh, trim, t=sm)
        for fl in range(floors):
            v = 20 * k + fl * 40 * k; [put(w * u - ww / 2, v) for u in ((.18, .82) if fl == 0 and not arch else () if arch and fl == 0 else (.24, .76))]
            for u in np.linspace(.2, .8, max(1, int(D / (30 * k)))): put(w + D * u - ww * .4, v, .8)
        put(w / 2 - ww * .4, H + G * .28, .8)
    def vessel(s, x, y, profile, colour, handle=None, spout=False, glaze=.5, band_=None, rim=None, inside_='#2f2622', w=1., pad=1.8):
        """a turned thing standing at x, y (middle of its foot): pot, cup, jug, bowl, vase, bottle, lamp. profile = [(half width, height), ...] from foot to rim; rows of thread run round it. band_ = [(from, to, colour), ...] in parts of its height; handle = (from, to) in parts of the height; glaze = how much it gleams"""
        p = np.float32(profile); q = curve(p, 8) if len(p) > 2 else spread(p, 16); H = q[-1, 1]; e = .15; hw = lambda h: np.interp(h, q[:, 1], q[:, 0]); body = np.vstack([np.stack([x - q[:, 0], y - q[:, 1]], 1), np.stack([x + q[::-1, 0], y - q[::-1, 1]], 1), np.stack([x + np.cos(t_ := np.linspace(0, PI, 14)) * p[0, 0], y + np.sin(t_) * p[0, 0] * e], 1)]); A = Shape(body); c0 = rgb(colour); s.area(ellipse(x - s.lx * p[0, 0] * .5, y + p[0, 0] * .06, p[0, 0] * 1.35, p[0, 0] * .24), '#2a2630', 0, alpha=.28, under=0, sheen=0, shadow=0) if pad else None
        if handle: a, b = handle; g = 1; h0, h1 = b * H, a * H; r = (h0 - h1) * .62; hp = curve([(x + g * hw(h0) * .92, y - h0), (x + g * (hw(h0) + r * .75), y - h0 + r * .1), (x + g * (hw(h0) * .5 + hw(h1) * .5 + r), y - (h0 + h1) / 2), (x + g * hw(h1) * .94, y - h1)], 10); s.shadow(band(hp, [H * .1] * 2), pad * .7, pad * .7, .4); s.limb(hp, H * .1 + 1, H * .08 + 1, [lit(c0, .6), c0, mix(c0, '#fff6e0', .5)], w)
        def tone(X, Y):
            h = y - Y; u = np.clip((X - x) / np.maximum(hw(np.clip(h, 0, H)), .5), -1, 1); c = np.broadcast_to(c0, (np.size(X), 3)).copy()
            for a, b, cc in band_ or []: m = (h / H >= a) & (h / H < b); c[m] = rgb(cc)
            l = 1.02 + u * s.lx * .34 - .34 * np.abs(u) ** 3; c = c * np.clip(l, .4, 1.3)[:, None]; g = glaze * np.exp(-((u * -np.sign(s.lx or 1) + .48) / .11) ** 2); return c + (np.float32([1, .98, .92]) - c) * g[:, None] * .55
        s.area(A, tone, lambda X, Y: np.degrees(np.arctan2(e * 2.2 * np.clip((x - X) / np.maximum(hw(np.clip(y - Y, 0, H)), .5), -1, 1) * -1 * -1, 1.)), w=w, length=max(5., p[:, 0].max() * .42), cover=2.6, pad=pad, wild=.03, vary=.022, flat=.35); R = q[-1, 0]
        s.area(ellipse(x, y - H, R, R * e + .3), inside_, 0, w=w * .9); s.line(ellipse(x, y - H, R, R * e + .3)[np.r_[0:48, 0]], w * 1.25, rim or mix(c0, '#fff4dc', .4), 'stem', twist=.2)
        return A
    # ================================================================ animals
    def bird(s, x, y, w, colours=None, pose='perch', flip=False, seed=1):
        """a small songbird, foot at x, y, w long: pose 'perch' or 'fly'. colours: back, wing, breast, cap, cheek, tail, bill. For a species one must know, use after() with a photograph"""
        c = {'back': '#7d6a4e', 'wing': '#4a4038', 'breast': '#d98a4a', 'cap': '#6b5a44', 'cheek': '#e8d8b8', 'tail': '#4a4038', 'bill': '#3a3430', **(colours or {})}; k = w / 100; g = -1 if flip else 1; P = lambda a: np.stack([x + g * np.asarray(a, np.float32)[..., 0] * k, y - np.asarray(a, np.float32)[..., 1] * k], -1); t = float(np.clip(w / 90, .55, 1.05)); d = lambda a: 180 - a if flip else a; F = lambda pts, col, al, **q: s.area(P(curve(pts, 8, True)), shades(col), None if al is None else d(al), w=t, **q)
        if pose == 'fly':
            F([(-52, 2), (-30, 8), (0, 12), (30, 10), (46, 4), (38, -6), (10, -10), (-24, -4)], c['breast'], 0, pad=.8)
            for q, sg in ((.8, 1), (1, -1)):
                for i in range(9): a = d(-(104 + i * 6) + (22 if sg > 0 else 0)); l = 64 - i * 3.6; b = P(np.float32([18 - i * 3.6 + (6 if sg > 0 else 0), 7])); s.leaf(b[0], b[1], a, l * k, 15 * k, lit(c['wing'], q + i * .02), w=t * .8)
            [s.leaf(*P(np.float32([-44, 3])), d(180 + a), 34 * k, 6 * k, c['tail'], w=t * .8) for a in (-8, 0, 8)]; F([(34, 12), (46, 15), (57, 9), (56, 2), (46, -4), (36, -2)], c['cap'], 0); F([(56, 8), (66, 5), (56, 3)], c['bill'], 0); q = P(np.float32([51, 8])); s.knots([q[0]], [q[1]], 1.5 * k + .3, '#14161a'); return
        for a in (-6, 0, 6): s.leaf(*P(np.float32([-30, 22])), d(152 + a), 40 * k, 8 * k, c['tail'], w=t * .85)
        for u in (-2, 8): s.line(P([(u, 14), (u + 2, 6), (u + 1, 0)]), 1.6 * k + .3, '#5a4a44'); [s.line(P([(u + 1, 0), (u + 1 + v, -1.5)]), 1.2 * k + .3, '#5a4a44') for v in (-5, 4, 8)]
        F([(-36, 24), (-22, 40), (0, 56), (22, 62), (32, 52), (32, 34), (20, 16), (0, 9), (-20, 13)], c['breast'], 118, pad=1.); F([(-38, 25), (-24, 44), (0, 62), (20, 66), (18, 54), (0, 42), (-16, 28)], c['back'], 145); [s.leaf(*P(np.float32([14 - i * 3, 50 - i * 3.6])), d(143 + i * 2.4), (52 - i * 2) * k, 11 * k, lit(c['wing'], .8 + i * .08), w=t * .85, vein=mix(c['wing'], '#e8dcc0', .4)) for i in range(6)]
        F([(8, 58), (10, 76), (24, 86), (40, 82), (47, 71), (42, 60), (28, 53)], c['cap'], 160, pad=.6); F([(22, 60), (24, 71), (36, 74), (44, 69), (40, 60), (30, 55)], c['cheek'], 170); F([(45, 74), (59, 69), (45, 66)], c['bill'], 10); q = P(np.float32([37, 74])); s.knots([q[0]], [q[1]], 2.1 * k + .3, '#14161a'); s.one(q[0] - .5 * k, q[1] - .7 * k, q[0] + .3 * k, q[1] - .8 * k, .55, '#ffffff', shadow=0)
