    # ----- after a photograph
    def after(s, photo, x, y, w, flip=False, tones=26, calm=1., pop=1.12, along=None, fine=(), thread=1.1, pad=1.4, whole=False, foot=False, warm=0., lift=0.):
        """sews a cut-out photograph. See the head of the file. Gives its Shape."""
        a = cutout(photo) if isinstance(photo, str) and not whole else (cv2.imread(photo)[..., ::-1] / 255. if isinstance(photo, str) else np.asarray(photo)); a = a[:, ::-1] if flip else a; a = np.asarray(a, np.float32); a = np.dstack([a, np.ones(a.shape[:2], np.float32)]) if a.shape[2] == 3 else a
        h = w * a.shape[0] / a.shape[1]; y = y - h if foot else y; k = min(4.5, 1500 / max(w, h)); W, H = max(8, int(w * k)), max(8, int(h * k)); a = cv2.resize(a, (W, H), interpolation=cv2.INTER_AREA if W < a.shape[1] else cv2.INTER_CUBIC); im, al = np.clip(a[..., :3], 0, 1), np.clip(a[..., 3], 0, 1); g_ = im @ np.float32([.3, .6, .1]); im = im + (np.clip(g_[..., None] * np.float32([1.16, 1., .80]), 0, 1) - im) * warm if warm else im; im = np.clip(im + lift * (1 - im) ** 2, 0, 1).astype(np.float32); A = Shape(((al > .5).astype(np.uint8) * 255, x, y, w)); hard = al > .5
        hole = cv2.erode(hard.astype(np.uint8), np.ones((3, 3))); near = cv2.GaussianBlur(im * hole[..., None], (0, 0), 2.5 * k) / (cv2.GaussianBlur(hole.astype(np.float32), (0, 0), 2.5 * k)[..., None] + 1e-4); im = np.where(hole[..., None] > 0, im, np.clip(near, 0, 1)).astype(np.float32)
        # the way of hair and feather: along the finest edges; where there are none, along the form
        def flow(src, sg):
            g = cv2.GaussianBlur(src, (0, 0), max(.8, .3 * k)); J = np.zeros((3, H, W), np.float32)
            for c in range(3): gx, gy = cv2.Scharr(g[..., c], -1, 1, 0), cv2.Scharr(g[..., c], -1, 0, 1); J += np.stack([gx * gx, gy * gy, gx * gy])
            J *= cv2.erode(hard.astype(np.uint8), np.ones((5, 5))); p, q, c = [cv2.GaussianBlur(j, (0, 0), sg * k) for j in J]; X, Y = q - p, -2 * c; m = np.sqrt(X * X + Y * Y); return X, Y, m
        X, Y, m = flow(im, 2.4); X2, Y2, m2 = flow(im, 7.); f = A.field(None); m0 = np.percentile(m[hard], 75) + 1e-9; u = np.clip(m / m0, 0, 1); X = X / (m + 1e-9) * u + X2 / (m2 + 1e-9) * .5 + np.cos(2 * f) * .22; Y = Y / (m + 1e-9) * u + Y2 / (m2 + 1e-9) * .5 + np.sin(2 * f) * .22
        if along is not None:                      # what you know: a direction, a function, or [(x, y, degrees, how far), ...] in points
            if isinstance(along, list):
                yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); xx, yy = xx / k + x, yy / k + y
                for px, py, d, r in along: g = 2.2 * np.exp(-((xx - px) ** 2 + (yy - py) ** 2) / (r * r)); X += g * math.cos(2 * math.radians(d)); Y += g * math.sin(2 * math.radians(d))
            else: g = A.field(along); X, Y = X * .35 + np.cos(2 * g), Y * .35 + np.sin(2 * g)
        ang = (.5 * np.arctan2(Y, X)).astype(np.float32)
        # few large tones: smooth inside forms, edges kept, then a box of threads
        q = max(1, max(W, H) / 620); t = cv2.resize(im, (int(W / q), int(H / q)), interpolation=cv2.INTER_AREA)
        for _ in range(int(3 * calm)): t = cv2.bilateralFilter(t, 9, .13 * calm, 3.2)
        t = cv2.resize(t, (W, H), interpolation=cv2.INTER_LINEAR); lab = cv2.cvtColor(t, cv2.COLOR_RGB2LAB); mid = np.median(lab[hard][:, 0]); lab[..., 0] = np.clip(mid + (lab[..., 0] - mid) * pop, 3, 98); lab[..., 1:] *= pop; t = np.clip(cv2.cvtColor(lab, cv2.COLOR_LAB2RGB), 0, 1); px = lab[hard]; ch = np.hypot(px[:, 1], px[:, 2]) + 7; cv2.setRNGSeed(3); rr = np.random.default_rng(3); px = px[rr.choice(len(px), 9000, p=ch / ch.sum())]
        _, _, C = cv2.kmeans(px.astype(np.float32), tones, None, (3, 40, .3), 2, cv2.KMEANS_PP_CENTERS); T = np.clip(cv2.cvtColor(C.reshape(-1, 1, 3), cv2.COLOR_LAB2RGB).reshape(-1, 3), 0, 1)
        def pick(c, loose=2.): L = cv2.cvtColor(np.clip(c, 0, 1).reshape(-1, 1, 3).astype(np.float32), cv2.COLOR_RGB2LAB).reshape(-1, 3) + s.r.normal(0, loose, (len(c), 3)); return T[np.concatenate([((L[i:i + 8000, None] - C[None]) ** 2).sum(2).argmin(1) for i in range(0, len(L), 8000)])]
        if pad: s.shadow(A, pad, pad, .45)
        s._under(A, lambda px_, py_: A.at(t, px_, py_), .8); detail = cv2.GaussianBlur(np.abs(im - cv2.GaussianBlur(im, (0, 0), 2.2 * k)).sum(2), (0, 0), 1.1 * k); detail = np.clip(detail / (np.percentile(detail[hard], 92) + 1e-6), 0, 1); yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); eye = np.zeros((H, W), np.float32)
        for u_, v_, r_ in fine: u_ = 1 - u_ if flip else u_; eye = np.maximum(eye, np.clip(1.6 - np.hypot(xx - u_ * W, yy - v_ * H) / (r_ * W), 0, 1))
        crisp = cv2.cvtColor(im, cv2.COLOR_RGB2LAB); crisp[..., 0] = np.clip(mid + (crisp[..., 0] - mid) * pop, 2, 99); crisp[..., 1:] *= pop; crisp = np.clip(cv2.cvtColor(crisp, cv2.COLOR_LAB2RGB), 0, 1)
        for ww, L, cover, src, need, thr in ((thread * 1.25, 10., 2., t, None, .42), (thread * .9, 7., 2.2, t, None, .3), (thread * .62, 4.4, 2.6, cv2.addWeighted(t, .45, crisp, .55, 0), detail, .22), (thread * .42, 2.4, 5., crisp, eye, .2)):
            if need is not None and need.max() < .05: continue
            n = int(A.size * cover / (ww * L * .8)); P = s.r.random((n, 2)) * [W - 1, H - 1]; n = int(n * W * H / k / k / max(A.size, 1)); P = s.r.random((n, 2)) * [W - 1, H - 1]; i = P.astype(int); ok = hard[i[:, 1], i[:, 0]]
            if need is not None: ok &= s.r.random(n) < need[i[:, 1], i[:, 0]]
            P, i = P[ok], i[ok]; c = pick(src[i[:, 1], i[:, 0]]) if ww > thread * .5 else src[i[:, 1], i[:, 0]]; s._sew(A, ang, P[:, 0] / k + x, P[:, 1] / k + y, ww, L, c * (1 + s.r.normal(0, .03, len(P)))[:, None], .05, None, pic=src, thr=thr, sheen=.38, shadow=.34)
        return A
    # ----- letters
    def words(s, text, path, size, x, y, colour=None, align='left', w=None, track=0, lead=1.12, pad=None, under=None, **k):
        """letters. See the head of the file. Gives (x, y, w, h) of what it wrote."""
        from PIL import Image, ImageDraw, ImageFont
        colour = colour if colour is not None else ('#fbeed2' if s.night else '#1d3348'); z = float(np.clip(1500 / size / 6, 4, 14)); f = ImageFont.truetype(path, int(size * z)); left, right, bot = 1e9, -1e9, y
        for ln, row in enumerate(text.split('\n')):
            by = y + ln * size * lead; at = [f.getlength(row[:i + 1]) - f.getlength(c) + track * z * i for i, c in enumerate(row)]; wide = (f.getlength(row) + track * z * max(0, len(row) - 1)) / z; x0 = x - wide * {'left': 0, 'middle': .5, 'right': 1}[align]; left, right, bot = min(left, x0), max(right, x0 + wide), by; G = []
            for c, u in zip(row, at):
                if c.isspace(): continue
                e = size * z * .3; im = Image.new('L', (int(f.getlength(c) + 2 * e), int(size * z * 1.9))); ImageDraw.Draw(im).text((e, size * z * 1.3), c, font=f, fill=255, anchor='ls'); m = np.array(im); G.append(Shape((m, x0 + (u - e) / z, by - size * 1.3, m.shape[1] / z)))
            if not G: continue
            stem = 2 * float(np.median([np.median(A.dist[(A.dist > .15) & (A.dist >= cv2.dilate(A.dist, np.ones((5, 5))) - .01 / A.k)]) for A in G[:12] if A.dist.max() > .15] or [1])); small = stem < 3.6; ww = w or (max(.42, stem * .24) if small else float(np.clip(stem * .11, .62, 1.35))); far = (0 if small else min(1.8, stem * .16)) if pad is None else pad
            tone = colour if callable(colour) else (lambda px, py: ramp(colour, np.clip((py - by + size * .74) / (size * .76), 0, 1))) if isinstance(colour, list) else (lambda px, py: np.broadcast_to(rgb(colour), (np.size(px), 3)))
            if far:
                for A in G: s.shadow(A, far, far, .5)
            for A in G:
                g = s._cover(A, 1)
                if g is None: continue
                (a0, b0, a1, b1), m = g; was = s.img[b0:b1, a0:a1].copy(); s._under(Shape((cv2.dilate(A.m, np.ones((5, 5))), A.x, A.y, A.w)), tone, .97 if small else .86, True)
                for p, r0, r1, d in _strokes(A):
                    n = max(2, int(length(p) / (ww * .78))); q = spread(p, n); t = np.linspace(0, 1, n); T = np.linspace(0, 1, len(p)); a, b = np.interp(t, T, r0)[:, None], np.interp(t, T, r1)[:, None]; dx, dy = np.interp(t, T, d[:, 0]), np.interp(t, T, d[:, 1]); nrm = np.stack([dx, dy], 1); e0, e1 = q - nrm * a, q + nrm * b; c = tone((e0[:, 0] + e1[:, 0]) / 2, (e0[:, 1] + e1[:, 1]) / 2) * (1 + s.r.normal(0, .018 if small else .032, n))[:, None]; s.many(*e0.T, *((e0 + e1) / 2).T, *e1.T, ww, c, raw=True, **({'sheen': .16, 'arch': .1, 'twist': -.72, 'shadow': .14, **k} if small else {'sheen': .62, 'arch': .75, 'shadow': .36, **k}))
                s.flush(); m = np.clip(m * (1.15 if small else 1.5), 0, 1)[..., None]; s.img[b0:b1, a0:a1] = was * (1 - m) + s.img[b0:b1, a0:a1] * m
        return left, y - size * .75, right - left, bot - y + size
    # ----- people, and what moves by itself
    def person(s, parts, w=None):
        """a figure from people.py, sewn part by part from back to front"""
        hgt = np.ptp(np.vstack([np.asarray(p['outline']) for p in parts])[:, 1]); w = w or float(np.clip(hgt / 230, .5, 1.05)); SKIN = ('face', 'hand', 'neck', 'ear', 'leg', 'foot', 'arm', 'cheek')
        for p in parts:
            o = np.asarray(p['outline'], np.float32); n = str(p.get('name', '')); c = rgb(p['colour']); A = Shape(o); skin = n in SKIN; mid = p.get('middle'); al = p.get('along') or 0.; big = min(A.w, A.h)
            if n == 'eye': s.knots([o[:, 0].mean()], [o[:, 1].mean()], max(.45, np.ptp(o[:, 1]) * .42), c, shadow=0, sheen=.1); continue
            if n in ('brow', 'mouth') or big < 1.2 * w: q = o[[o[:, 0].argmin(), o[:, 0].argmax()]] if A.w > A.h else o[[o[:, 1].argmin(), o[:, 1].argmax()]]; m = o.mean(0) * 2 - q.mean(0); s.many(q[:1, 0], q[:1, 1], [m[0]], [m[1]], q[1:, 0], q[1:, 1], float(np.clip(big * .4, .4, .8 * w)), c, shadow=0, sheen=.1); continue
            if n == 'cheek': s.area(A, c, 4, w=.42 * w + .1, length=big, under=.0, shadow=.02, sheen=.15, alpha=.45, flat=1, cover=2.2); continue
            sh = p.get('shade'); S = Shape(np.asarray(sh, np.float32)) if sh is not None and len(sh) > 2 else None; dark = c * .80 + rgb('#8a4a4a') * .06 if skin else mix(c * .56, '#2a3558', .16); soft = (2.6 if skin else 1.1) * w; m = A.light((s.lx, s.ly), .3)
            def tone(x, y, S=S, c=c, dark=dark, A=A, skin=skin, m=m, soft=soft):
                t = np.zeros(np.size(x), np.float32) if S is None else (np.clip(S.edge(x, y) / soft, 0, 1) * S.inside(x, y)).astype(np.float32); q = c * (1 - t[:, None]) + dark * t[:, None]; l = (A.at(m, x, y) - .5) * (1 - t) * (.12 if skin else .42); return q * (1 + l)[:, None]
            if skin: s.area(A, tone, 6 if n in ('face', 'neck', 'ear') else al, w=.44 * w + .1, length=4.6 * w, form=.04, cover=3.6, pad=.35 * w, flat=1., vary=.006, under=.97, shadow=.10, sheen=.16, wild=.02)
            else:
                f = al
                if mid is not None and len(mid) > 6: M = np.asarray(mid, np.float32); g = np.gradient(M, axis=0); g = np.degrees(np.arctan2(g[:, 1], g[:, 0])); f = lambda x, y, M=M, g=g: g[np.hypot(np.asarray(x)[:, None] - M[None, :, 0], np.asarray(y)[:, None] - M[None, :, 1]).argmin(1)]
                hair = n in ('hair', 'beard'); s.area(A, tone, f, w=(.62 if hair or n in ('shoe', 'sole') else .82) * w, length=w * (9 if hair else 7), form=.16, cover=2.8, pad=.6 * w, vary=.04 if hair else .018, under=.92, wild=.03, shadow=.26, sheen=.45 if hair or n == 'shoe' else .3)
            for l in p.get('lines') or []:
                if len(l) > 1: s.line(curve(l) if len(l) < 9 else l, w * (.42 if skin else .6), c * .62 if skin else mix(c * .60, '#2a3558', .15), shadow=.05, sheen=.15, alpha=.8)
    def piece(s, draw, w, h, seed=None):
        """what moves or is tapped: draw(t) sews on an empty sheet t; gives an RGBA picture (0..255) with clear ground and its own shadow"""
        R = []
        for g in (0., 1.):
            t = Sheet(w, h, s.px, s.seed if seed is None else seed, s.night, light=(s.lx, s.ly), fine=max(1, round(s.q / s.px))); t.img[:] = g; draw(t); t.flush(); R.append(cv2.resize(t.img, (int(w * s.px), int(h * s.px)), interpolation=cv2.INTER_AREA))
        a = np.clip(1 - (R[1] - R[0]).mean(2, keepdims=True), 0, 1); c = s._finish(R[0] / np.maximum(a, 1e-3)); return (np.dstack([c, a]) * 255 + .5).clip(0, 255).astype(np.uint8)
    def mirror(s, draw, y, h, part=.8, own='#6f8f99', k=.86):
        """what stands on the water at y given back below it, h points of it: draw(t) sews it again as it stands"""
        t = Sheet(s.w, s.h, 1, s.seed, s.night, light=(s.lx, s.ly)); R = []
        for g in (0., 1.): t.img[:] = g; t.r = np.random.default_rng(s.seed); draw(t); t.flush(); R.append(t.img.copy())
        a = 1 - (R[1] - R[0]).mean(2); im = cv2.blur(R[0] / np.maximum(a, .02)[..., None], (3, 5)); q = t.q; w = 1.25
        for yv in np.arange(y + .6, y + h * part, w * .95):
            d = (yv - y) / part; r = int(np.clip((y - d) * q, 0, im.shape[0] - 1)); on = np.abs(a[r]) > .6; off = 2.2 * math.sin(yv / 3) * d / h + .7 * math.sin(yv / 1.25); e = np.flatnonzero(np.diff(np.r_[0, on.astype(int), 0]))
            for u, v in zip(e[::2], e[1::2]):
                while u < v:
                    m = min(v, u + s.r.integers(int(6 * q), int(19 * q)))
                    if m - u > 1.5 * q and s.r.random() > d / h * .4: s.one(u / q + off, yv, m / q + off, yv, w, np.clip(im[r, u:m].mean(0) * 1.05, 0, 1.1) * k + s.hour(own) * (1 - k), sheen=.2, arch=.1, shadow=.14, twist=-.3, alpha=.88 - .4 * d / h, raw=True)
                    u = m
    def _finish(s, a):
        a = a * (1.12 if s.night else 1.13); g = a.mean(-1, keepdims=True); a = np.maximum(0, g + (a - g) * 1.06); return np.where(a > .86, .86 + .14 * np.tanh((a - .86) / .14), a)
    def picture(s): s.flush(); return (s._finish(cv2.resize(s.img, (int(s.w * s.px), int(s.h * s.px)), interpolation=cv2.INTER_AREA)) * 255 + .5).clip(0, 255).astype(np.uint8)
    def save(s, path):
        """writes the picture; says its size, stitches and seconds"""
        from PIL import Image
        a = Image.fromarray(s.picture()); a.save(path, **({'quality': 90} if path.endswith(('jpg', 'webp')) else {})); print(f'{path} {a.width} x {a.height}, {s.count} stitches, {time.time() - s.t0:.1f} s', flush=True)
