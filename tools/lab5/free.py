"""free.py [--go]: large pictures in the working folders of my own finished trial builds; programs, texts and the apps themselves stay."""
import os, sys
T = 'TRIALS/'
D = ['part/studio-part-1798152347-chat/tmproot/plants/out', 'looks/exam-32-closed-studio-1-1798143635/studio/closed/one', 'looks/exam-32-closed-studio-1-1798143635/studio/closed/two',
     'looks/exam-32-closed-studio-1-1798143635/studio/closed/three', 'looks/exam-33-photos-studio-1-1798145307/studio/ilse', 'looks/exam-8-closed-newest-1-1798003615/tmproot',
     'looks/exam-8-photos-newest-1-1798004297/tmproot', 'looks/exam-18-closed-maker-1-1798029433/tmproot', 'looks/exam-5-lights-newest-1-1797990429/tmproot', 'looks/exam-16-cards-maker-1-1798025356/tmproot', 'looks/exam-5-pens-newest-1-1797990429/tmproot']
go = '--go' in sys.argv; whole = 0
for d in D:
    n = s = 0; other = {}
    for r, ds, fs in os.walk(T + d):
        for f in fs:
            p = os.path.join(r, f); e = os.path.splitext(f)[1].lower(); z = os.lstat(p).st_size
            if os.path.islink(p): continue
            if e in ('.png', '.jpg', '.webp', '.npz', '.exr') and z > 60000:
                n += 1; s += z
                if go: os.remove(p)
            else: other[e or '-'] = other.get(e or '-', 0) + z
    whole += s; print(f'{s/1e6:6.0f} MB {n:5} files  {d[:70]}   stays: ' + ' '.join(f'{k}:{v/1e6:.1f}' for k, v in sorted(other.items(), key=lambda x: -x[1])[:5]))
print(round(whole / 1e6), 'MB', 'removed' if go else 'would go')
