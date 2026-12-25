"""kinds.py <folder> …: what kinds of files fill it, in MB, and the largest"""
import os, sys, collections
for d in sys.argv[1:]:
    c = collections.Counter(); n = collections.Counter(); big = []
    for r, ds, fs in os.walk(d):
        for f in fs:
            p = os.path.join(r, f)
            try: s = os.lstat(p).st_size
            except OSError: continue
            e = os.path.splitext(f)[1] or '-'; c[e] += s; n[e] += 1; big.append((s, p[len(d):]))
    print('==', d); print('  ', ' '.join(f'{e}:{v/1e6:.0f}({n[e]})' for e, v in c.most_common(9))); print('  ', ' | '.join(f'{s/1e6:.0f} {p}' for s, p in sorted(big, reverse=True)[:7]))
