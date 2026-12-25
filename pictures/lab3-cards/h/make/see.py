"""the passes as a plain picture, to look at: see.py <folder> <out.png>"""
import sys, OpenEXR, numpy as np; from PIL import Image
def read(folder):
    with OpenEXR.File(folder + '/passes.exr', separate_channels=True) as f:
        P = {}
        for part in f.parts:
            for k, c in part.channels.items(): P[k] = np.asarray(c.pixels, np.float32)
    return P
EXP = 1.0
def tone(x): x = np.maximum(x, 0); x = x * EXP; x = np.where(x > .7, .7 + (1 - np.exp(-(x - .7) * 1.6)) * .3, x); y = np.where(x <= .0031308, x * 12.92, 1.055 * np.maximum(x, 1e-9) ** (1 / 2.4) - .055); return y
if __name__ == '__main__':
    P = read(sys.argv[1]); print([k for k in P][:40]); c = np.dstack([next(P[k] for k in P if k.endswith('Combined.' + a)) for a in 'RGB']); print(c.mean((0, 1)), np.percentile(c, 99)); Image.fromarray((np.clip(tone(c), 0, 1) * 255).astype(np.uint8)).save(sys.argv[2])
