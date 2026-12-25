"""Reads Blender's multilayer EXR (one part or many, scanlines, ZIP or none) into numpy: {channel name: array}."""
import struct, zlib, numpy as np
def read(path):
    b = open(path, 'rb').read(); many = bool(struct.unpack_from('<I', b, 4)[0] & 0x1000); p = 8; heads = []; out = {}
    def cstr(p):
        e = b.index(0, p); return b[p:e].decode(), e + 1
    while b[p]:
        A = {}
        while b[p]:
            n, p = cstr(p); t, p = cstr(p); s = struct.unpack_from('<i', b, p)[0]; p += 4; A[n] = b[p:p + s]; p += s
        p += 1; heads.append(A)
        if not many: break
    if many: p += 1
    dt = {0: '<u4', 1: '<f2', 2: '<f4'}; H = []
    for A in heads:
        x0, y0, x1, y1 = struct.unpack('<4i', A['dataWindow']); w, h = x1 - x0 + 1, y1 - y0 + 1; ch = []; q = 0; c = A['channels']
        while c[q]: e = c.index(0, q); ch.append((c[q:e].decode(), struct.unpack_from('<i', c, e + 1)[0])); q = e + 17
        comp = A['compression'][0]; per = {0: 1, 2: 1, 3: 16}[comp]; n = (h + per - 1) // per; off = struct.unpack_from(f'<{n}Q', b, p); p += 8 * n; H.append((A, w, h, y0, ch, comp, per, off))
    for A, w, h, y0, ch, comp, per, off in H:
        pre = A['name'].decode().rstrip('\0') + '.' if many and 'name' in A else ''
        for k, t in ch: out[pre + k] = np.empty((h, w), dt[t])
        row = sum(np.dtype(dt[t]).itemsize for _, t in ch) * w
        for o in off:
            if many: o += 4
            y, s = struct.unpack_from('<2i', b, o); y -= y0; d = b[o + 8:o + 8 + s]; rows = min(per, h - y); full = rows * row
            if comp and s < full:
                r = np.frombuffer(zlib.decompress(d), np.uint8).astype(np.int64); r[1:] -= 128
                r = (np.cumsum(r) & 255).astype(np.uint8); m = (full + 1) // 2; z = np.empty(full, np.uint8); z[0::2] = r[:m]; z[1::2] = r[m:]; d = z.tobytes()
            q = 0
            for i in range(rows):
                for k, t in ch: n = np.dtype(dt[t]).itemsize * w; out[pre + k][y + i] = np.frombuffer(d, dt[t], w, q); q += n
    return out
