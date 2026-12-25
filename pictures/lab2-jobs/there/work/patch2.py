p='make/scene.py';s=open(p).read()
s=s.replace("w = .068 * h_far(p)","w = .092 * h_far(p)")
s=s.replace("hh = {'new': .10, 'unsent': .03, 'missed': .05}.get(k, .24)","hh = {'new': .15, 'unsent': .05, 'missed': .06}.get(k, .32) * h_far(p)")
s=s.replace("head, hh = '#d8402a', .24","head, hh = '#e0402a', .32 * h_far(p)")
s=s.replace("'#e0b878', 'talk': '#e2bd80', 'sent': '#dcb478'","'#f0c886', 'talk': '#f0c886', 'sent': '#eec484'").replace("'missed': '#a2968a', 'unsent': '#cdb087', 'no': '#b99a72'","'missed': '#a39a92', 'unsent': '#dcbc8c', 'no': '#d8b482'")
s=s.replace("'new': '#f4efe4', 'sent': '#2f6fb0', 'talk': '#f0a81e'","'new': '#ffffff', 'sent': '#1f66b8', 'talk': '#f7ac14'")
s=s.replace("if k == 'unsent': h = .42","if k == 'unsent': h = .5")
s=s.replace("L = .5 * h_far(p)","L = .62 * h_far(p)").replace("zz - .075 * h_far","zz - .11 * h_far")
s=s.replace(".024, 12), '#d5321f'",".030, 12), '#e0301c'")
s=s.replace("B.add(tube([[x, y, z + .02 + i * .5], [x, y, z + .02 + (i + 1) * .5]]","B.add(tube([[x, y, z - .1 + i * .55], [x, y, z - .1 + (i + 1) * .55]]")
s=s.replace("'#0d1c26', rough=.03, spec=.9)","'#12303f', rough=.03, spec=1.)\n    m.node_tree.nodes['Principled BSDF'].inputs['IOR'].default_value = 2.1")
# a mug instead of the flask
a=s.index("    prof = [(.038, 0)");b=s.index("    # pencils")
s=s[:a]+"""    def lathe(prof, c, n=30):
        v = [[c[0] + r * math.cos(2 * math.pi * k / n), c[1] + r * math.sin(2 * math.pi * k / n), c[2] + z] for r, z in prof for k in range(n)]
        f = [[i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k] for i in range(len(prof) - 1) for k in range(n)]
        return v, f
    B.add(lathe([(.001, .001), (.038, .001), (.041, .005), (.041, .080)], c), '#f4f1e6'); B.add(lathe([(.041, .080), (.0425, .083), (.041, .086), (.038, .083)], c), '#24538a'); B.add(lathe([(.038, .083), (.037, .064)], c), '#dfe4e2'); B.add(lathe([(.037, .064), (.001, .064)], c), '#5a2f1a')
    B.add(tube([c + np.array([.040, .0, .070]), c + np.array([.060, -.004, .068]), c + np.array([.066, -.005, .046]), c + np.array([.058, -.004, .024]), c + np.array([.040, .0, .018])], .0045, 8), '#f4f1e6')
    B.done('mug', 'thermos', rough=.3)
"""+s[b:]
s=s.replace("card=((-.075, .60), .06), thermos=(-.135, .68)","card=((-.085, .60), .06), thermos=(-.015, .635)")
s=s.replace("(((.0, .0, -.12), (.012, -.030, .10), (-.008, -.062, -.03)))","(((-.012, .022, -.20), (.034, -.030, .14), (-.006, -.082, -.05)))")
s=s.replace("T(p[0] + .055, p[1] - .005, .032)","T(p[0] + .075, p[1] - .012, .032)")
open(p,'w').write(s)
p='make/nora.py';s=open(p).read()
s=s.replace("bxy = np.array([-.30, .42, 0])","bxy = np.array([1.20, -.56, 0])").replace("bxy + [.10, .16, .62 + gz]","bxy + [.02, -.12, .60 + gz]")
s=s.replace("(-1.02, 4.05), 'desk': (-1.02, 4.05)","(-.98, 4.0), 'desk': (-.98, 4.0)")
open(p,'w').write(s)
p='make/pegs.py';s=open(p).read()
s=s.replace("    jobs = sorted(jobs, key=lambda j: j['deadline'])\n    rng","    jobs = sorted(jobs, key=lambda j: j['deadline'])\n    past = [j for j in jobs if j['deadline'] < '2026-12-24']; jobs = [j for j in jobs if j['deadline'] >= '2026-12-24']\n    jobs = jobs[:4] + past + jobs[4:]            # what is over lies a little aside, behind the first four\n    rng")
open(p,'w').write(s)
p='make/paint.py';s=open(p).read()
s=s.replace("""    (2, 92, 236, 46, 6), (4, 47, 251, 42, 10), (1, 142, 219, 41, 3), (10, 182, 232, 32, 0), (3, 196, 209, 38, -2), (12, 236, 215, 30, 4), (9, 262, 198, 30, 0), (8, 286, 210, 27, 5), (14, 30, 278, 38, -6),
    (11, 312, 193, 29, -4), (13, 336, 203, 25, 0), (7, 352, 187, 25, 4), (17, 372, 197, 21, 0), (16, 118, 262, 25, 0), (15, 74, 281, 26, 12)]""","""    (2, 100, 230, 44, 5), (4, 58, 245, 40, 9), (1, 146, 214, 39, 3), (10, 172, 240, 30, 0), (3, 196, 206, 36, -2), (12, 232, 222, 29, 4), (9, 256, 200, 29, 0), (8, 284, 212, 26, 5), (14, 30, 318, 36, -4),
    (11, 308, 194, 27, -4), (13, 332, 205, 24, 0), (7, 348, 188, 24, 4), (17, 370, 199, 20, 0), (16, 122, 254, 24, 0), (15, 66, 326, 26, 14)]""")
open(p,'w').write(s)
