"""plan.py: flat look at the true plans, with the names of what stands there (to find places, not a picture)"""
import sys, json, cv2, numpy as np; sys.path.insert(0, '/tmp/nora/towns/make'); from places import AT
D = '/tmp/nora/towns/data/'
def flat(id, S=620, names=True):
    w = AT[id][2]; k = S / w; H = int(S * 1.184); im = np.full((H, S, 3), (205, 225, 232), np.uint8); q = lambda g: np.round((np.float32(g) * k + [S / 2, H / 2]) * 16).astype(np.int32); T = json.load(open(D + id + '.json')); tx = []
    for n, c in (('landcover', None), ('landuse', None), ('water', (190, 130, 60)), ('building', (70, 80, 170)), ('transportation', None)):
        for t in T:
            m = np.zeros((H, S), np.uint8); x0, y0, x1, y1 = [int(v) for v in np.round(np.float32(t['box']) * k + [S / 2, H / 2, S / 2, H / 2])]
            for f in t['l'][n]:
                if f['k'] == 3:
                    col = c or {'wood': (110, 160, 110), 'forest': (110, 160, 110), 'grass': (150, 205, 170), 'park': (150, 205, 170), 'wetland': (170, 200, 140), 'sand': (150, 230, 250), 'farmland': (170, 215, 210), 'pitch': (130, 200, 200), 'cemetery': (150, 190, 160)}.get(f['t'].get('class'))
                    if col is None: continue
                    a = im.copy() if n != 'building' else im; cv2.fillPoly(a, [q(g) for g in f['g']], col, 0, 4)
                    if a is not im: X0, Y0, X1, Y1 = max(x0, 0), max(y0, 0), max(x1, 0), max(y1, 0); im[Y0:Y1, X0:X1] = a[Y0:Y1, X0:X1]
                elif f['k'] == 2:
                    cl = f['t'].get('class', ''); col = (20, 20, 20) if cl in ('rail', 'transit') else (40, 40, 220) if cl == 'pier' else (255, 255, 255)
                    if f['t'].get('brunnel') == 'tunnel' or cl in ('ferry',): continue
                    cv2.polylines(im, [q(g) for g in f['g']], False, col, 2 if cl in ('primary', 'secondary', 'trunk', 'rail', 'pier') else 1, 8, 4)
    if names:
        for t in T:
            for f in t['l']['poi']:
                if f['t'].get('rank', 99) <= (12 if names is True else names) or f['t'].get('class') in ('attraction', 'castle', 'museum', 'swimming', 'playground', 'harbor'):
                    x, y = np.float32(f['g'][0][0]) * k + [S / 2, H / 2]
                    if 0 < x < S and 0 < y < H and not any(abs(x - a) < 90 and abs(y - b) < 11 for a, b in tx): tx.append((x, y)); cv2.putText(im, (f['t'].get('name') or f['t'].get('class', ''))[:18].encode('ascii', 'replace').decode(), (int(x), int(y)), 0, .33, (0, 0, 0), 1, cv2.LINE_AA)
    for i in range(0, S, S // 6): cv2.line(im, (i, 0), (i, 6), (0, 0, 255), 1)
    cv2.rectangle(im, (0, int(H * .88)), (S, H), (0, 0, 0), 1); cv2.putText(im, id, (6, H - 8), 0, .6, (0, 0, 160), 2); return im
if __name__ == '__main__':
    ids = sys.argv[2].split(',') if len(sys.argv) > 2 else list(AT); n = int(sys.argv[3]) if len(sys.argv) > 3 else 6; S = int(sys.argv[4]) if len(sys.argv) > 4 else 620; A = [flat(i, S) for i in ids]; A += [np.zeros_like(A[0])] * (-len(A) % n); cv2.imwrite(sys.argv[1], np.vstack([np.hstack(A[i:i + n]) for i in range(0, len(A), n)]))
