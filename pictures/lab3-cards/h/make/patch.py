"""One place rendered again, laid into the whole: patch.py <whole folder> <crop folder> x0,y0,x1,y1 (points) <new folder>"""
import sys, os, shutil, OpenEXR, numpy as np
a, b, box, out = sys.argv[1:5]; os.makedirs(out, exist_ok=True); x0, y0, x1, y1 = map(float, box.split(','))
with OpenEXR.File(a + '/passes.exr', separate_channels=True) as A, OpenEXR.File(b + '/passes.exr', separate_channels=True) as B:
    ch = {}
    for p, q in zip(A.parts, B.parts):
        for k, c in p.channels.items():
            m = np.array(c.pixels, np.float32); n = np.asarray(q.channels[k].pixels, np.float32); s = m.shape[1] / 390; i, j, u, v = int(y0 * s) + 3, int(y1 * s) - 3, int(x0 * s) + 3, min(m.shape[1], int(x1 * s) - (3 if x1 < 390 else 0)); m[i:j, u:v] = n[i:j, u:v]; ch[k if '.' in k else p.name() + '.' + k] = m
    OpenEXR.File({'compression': OpenEXR.ZIP_COMPRESSION, 'type': OpenEXR.scanlineimage}, ch).write(out + '/passes.exr')
for f in ('ids.json', 'lines.json'): shutil.copy(f'{a}/{f}', out)
