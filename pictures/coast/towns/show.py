"""show.py out ids... : tries side by side on the page's cloth; -w390 as on the phone"""
import cv2, numpy as np, sys
a = sys.argv[1:]; out = a[0]; w = int(a[1]); n = int(a[2]); d = a[3]; A = []
for i in a[4:]:
    p = cv2.imread(f'{d}/{i}.png', -1).astype(np.float32); m = p[..., 3:] / 255; c = (np.array([75, 52, 32]) if i.endswith('night') else np.array([191, 220, 214])); p = (p[..., :3] * m + c * (1 - m)); A.append(cv2.resize(p, (w, int(w * 1.184)), interpolation=cv2.INTER_AREA).astype(np.uint8))
A += [np.zeros_like(A[0])] * (-len(A) % n); cv2.imwrite(out, np.vstack([np.hstack(A[i:i + n]) for i in range(0, len(A), n)]), [1, 92])
