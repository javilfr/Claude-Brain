#!/usr/bin/env python3
"""points.py: map/point.json, where every town lies, and where its bird can sit so that no two cover one another"""
import json, numpy as np
V = '/tmp/nora/views'; out = {'how': 'points of the picture, x from the left, y from the top. at: the true place of the town, for a dot. pin: the middle of a bird 34 points large, moved aside where towns lie close; draw a thin line from pin to at when they are more than 6 apart. point: Lambert projection as in LOOK/map.py, in points: point(m, lat, lon) gives any other place. km_by_rail: along the railway lines of Natural Earth, shortest way from Bremen, for sorting only.'}
rail = json.load(open(V + '/data/rail.json'))['km']; W = json.load(open('TRIALS/looks/exam-31-jobs-studio-1-1798133544/user/jobs/data/words.json'))
for name, (w, h, top, low, size) in {'phone': (390, 844, 126, 688, 31), 'desk': (1440, 900, 128, 818, 38)}.items():
    J = json.load(open(f'{V}/data/{name}.json')); K = list(J['at']); A = np.array([J['at'][k] for k in K], float); home = np.array(J['at']['blau-gruen-partner'], float); B = A.copy() + np.random.default_rng(2).normal(0, .6, A.shape) - [0, 6]
    for it in range(6000):
        d = B[:, None] - B[None]; r = np.hypot(*d.transpose(2, 0, 1)) + np.eye(len(K)) * 1e3 + 1e-6; push = np.clip(size - r, 0, None)[..., None] * d / r[..., None]; B += push.sum(1) * .25 + (A - [0, 6] - B) * .012 * (1 - it / 6000)
        v = B - home; q = np.hypot(*v.T); B += (np.clip(size + 1 - q, 0, None) / (q + 1e-6))[:, None] * v * .5; B[:, 0] = np.clip(B[:, 0], 19, w - 19); B[:, 1] = np.clip(B[:, 1], top, low - 17)
    d = np.hypot(*(B[:, None] - B[None]).transpose(2, 0, 1)) + np.eye(len(K)) * 1e3; print(name, 'nearest pins', round(d.min(), 1), 'farthest moved', round(np.hypot(*(B - A).T).max(), 1), 'at x', A[:, 0].min(), A[:, 0].max(), 'y', A[:, 1].min(), A[:, 1].max())
    out[name] = {'size': [w, h], 'home': home.tolist(), 'point': J['point'], 'at': {k: J['at'][k] for k in K}, 'pin': {k: [round(float(x), 1) for x in B[i]] for i, k in enumerate(K)}}
out['km_by_rail'] = {k: v[0] for k, v in rail.items()}; json.dump(out, open(V + '/map/point.json', 'w'), indent=1)
