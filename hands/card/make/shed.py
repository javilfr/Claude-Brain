"""Single stones out of a photograph of shingle, by their dark gaps (watershed): python3 shed.py photo.jpg out.pkl -> list of outlines (n,2)"""
import sys, cv2, numpy as np, pickle
def stones(path, least=150):
    a = cv2.imread(path); b = cv2.bilateralFilter(a, 9, 40, 9); L = cv2.cvtColor(b, cv2.COLOR_BGR2GRAY)
    gap = (cv2.adaptiveThreshold(L, 255, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY, 81, 26) == 0) | (L < 62); solid = (~gap).astype(np.uint8); solid = cv2.morphologyEx(solid, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)); solid = cv2.morphologyEx(solid, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    D = cv2.GaussianBlur(cv2.distanceTransform(solid, cv2.DIST_L2, 5), (0, 0), 2.2); pk = (D == cv2.dilate(D, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (21, 21)))) & (D > 4); n, M = cv2.connectedComponents(cv2.dilate(pk.astype(np.uint8), np.ones((5, 5))))
    W = M.astype(np.int32) + 1; W[(solid > 0) & (M == 0)] = 0; W = cv2.watershed(b, W); out = []
    for i in range(2, n + 1):
        m = cv2.GaussianBlur((W == i).astype(np.float32), (0, 0), 2) > .5
        if m.sum() < least: continue
        c = max(cv2.findContours(m.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=cv2.contourArea)
        x, y, w, hh = cv2.boundingRect(c)
        if x < 4 or y < 4 or x + w > a.shape[1] - 4 or y + hh > a.shape[0] - 4: continue
        h = cv2.convexHull(c); sol = cv2.contourArea(c) / max(1, cv2.contourArea(h))
        if sol > .84: out.append(h[:, 0].astype(np.float32))
    return out
if __name__ == '__main__':
    r = stones(sys.argv[1]); pickle.dump(r, open(sys.argv[2], 'wb')); a = cv2.imread(sys.argv[1]); o = a // 4
    for c in r: cv2.fillPoly(o, [c.astype(np.int32)], tuple(int(v) for v in a[tuple(np.clip(c.mean(0), 0, 1023).astype(int)[::-1])]))
    cv2.imwrite(sys.argv[2] + '.jpg', o); print(len(r))
