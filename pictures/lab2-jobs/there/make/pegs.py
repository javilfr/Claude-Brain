"""The 34 pegs: one for each job, in the order in which they close, set out along the creek from the dike towards Ribe."""
import json, os
import numpy as np
import land
HERE = os.path.dirname(os.path.abspath(__file__))
WORTH = {'Marsk', 'Blau Grün Partner', 'Kystnær'}


def pegs(which='phone'):
    """places are chosen on the picture: near the edge of the creek, never in water, never behind her or the things on the table"""
    from scene_view import VIEW
    v = VIEW[which]
    jobs = json.load(open(os.path.join(HERE, 'jobs.json')))['jobs']
    jobs = sorted(jobs, key=lambda j: j['deadline'])
    past = [j for j in jobs if j['deadline'] < '2026-12-24']; jobs = [j for j in jobs if j['deadline'] >= '2026-12-24']
    jobs = jobs[:5] + past + jobs[5:]
    rng = np.random.default_rng(12)
    f, hx, hy = v['f'], v['hx'], v['hy']
    u_ = VIEW['phone']; v0 = [(hx + (a - u_['hx']) * f / u_['f'], hy + (b - u_['hy']) * f / u_['f']) for a, b in FIRST['phone']]      # the same places in the world
    # all the ground one can see, on a grid of the picture
    sx, sy = np.meshgrid(np.arange(18, v['w'] - 20, 2.), np.concatenate([np.arange(hy + 17, hy + 60, .7), np.arange(hy + 60, hy + 330, 1.5)]))
    d = f * land.EYE / (sy - hy)
    for _ in range(3): X = (sx - hx) / f * d; Z = land.ground(X, d, False)[0]; d = f * (land.EYE - Z) / (sy - hy)
    X = (sx - hx) / f * d
    Z, w = land.ground(X, d, False)
    good = (w['bank'] < .03) & (w['side'] > .5) & (w['creek'] > 1.35) & (w['creek'] < np.interp(d, [10, 30, 100], [3.2, 4.5, 9])) & (w['dike'] < .1) & (d < 128)
    for (x0, x1, y0, y1) in HIDE[which]: good &= ~((sx > x0) & (sx < x1) & (sy > y0) & (sy < y1))
    px, py, X, Y, Z = [q[good] for q in (sx, sy, X, d, Z)]
    n = len(jobs); out = []; done = []
    ys = np.r_[np.zeros(10), NEAR[which] + (hy + 21 - NEAR[which]) * (np.arange(n - 10) / (n - 11)) ** .72]
    for i, j in enumerate(jobs):
        st = j['state']
        kind = {'rejected': 'no', 'missed': 'missed', 'applied': 'sent', 'interview': 'talk', 'new': 'new'}[st]
        if j['company'] == 'Kante Landskab': kind = 'unsent'
        cost = np.abs(py - ys[i]) * 1.1 + rng.uniform(0, 3, len(px))
        size = f * 1.05 / Y
        for (qx, qy, qs) in done:
            e = np.abs(px - qx); g = 7 + .55 * qs                                     # room for a thumb, and no peg before another
            cost = cost + np.maximum(0, g - e) * 5 * (np.abs(py - qy) < qs * 1.15 + 3) + np.maximum(0, SPREAD[which] - np.hypot(e, py - qy)) * .4
        if i < len(v0):        # the first ones, by hand: a row on the near bank with the water behind them; what is over lies aside in the grass
            q = np.array(v0[i], float); D = 12.
            for _ in range(30): D = .5 * D + .5 * f * (land.EYE - land.ground(np.array([(q[0] - hx) / f * D]), np.array([D]), False)[0][0]) / (q[1] - hy)
            kx, ky, kX, kY = q[0], q[1], (q[0] - hx) / f * D, D
            if i > 4: k = int(np.argmin(np.hypot(px - q[0], py - q[1]))); kx, ky, kX, kY = px[k], py[k], X[k], Y[k]
        else:
            k = int(np.argmin(cost)); kx, ky, kX, kY = px[k], py[k], X[k], Y[k]
        done.append((kx, ky, f * 1.05 / kY))
        out.append(dict(x=float(kX), y=float(kY), px=float(kx), py=float(ky), kind=kind, worth=j['company'] in WORTH, company=j['company'], city=j['city'],
                        turn=float(rng.uniform(0, 1.5)), lean=(float(rng.normal(0, .035)), float(rng.normal(0, .035))), h=float(rng.uniform(.98, 1.12) * (1 + min(1.1, max(0, kY - 18) / 75))), today=j['city'] == 'Lübeck'))
    return out


# where something stands before the marsh: x0 x1 y0 y1 in points
HIDE = {'phone': [(0, 206, 398, 620), (136, 212, 490, 620), (248, 390, 516, 620), (0, 26, 280, 620)], 'desk': [(215, 545, 480, 740), (0, 60, 300, 720), (520, 570, 500, 720), (905, 1110, 560, 720)]}
NEAR = {'phone': 404, 'desk': 505}
SPREAD = {'phone': 32, 'desk': 95}
FIRST = {'phone': [(228, 498), (256, 505), (290, 509), (325, 512), (361, 514), (312, 424), (346, 432), (372, 420), (286, 418), (330, 414)]}


if __name__ == '__main__':
    for p in pegs('phone'): print(round(p['px']), round(p['py']), round(p['y'], 1), p['kind'], p['worth'], p['company'])
