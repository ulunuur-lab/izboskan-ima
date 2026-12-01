import cv2, numpy as np, json, sys, math
V = sys.argv[1]; OUT = sys.argv[2]
cap = cv2.VideoCapture(V)
frames = []
while True:
    ok, f = cap.read()
    if not ok: break
    g = cv2.cvtColor(cv2.resize(f, (960, 536), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)
    frames.append(g)
n = len(frames); print("frames", n)
REF = 60
ref = frames[REF]
sift = cv2.SIFT_create(3000)
# features only on the building and the path in front of it (far, static); trees sway and shift with parallax
mask = np.zeros_like(ref); h_, w_ = ref.shape
mask[int(h_*.44):int(h_*.86), int(w_*.22):int(w_*.80)] = 255
kr, dr = sift.detectAndCompute(ref, mask)
bf = cv2.BFMatcher()
res = []
for i, g in enumerate(frames):
    k, d = sift.detectAndCompute(g, mask)
    m = bf.knnMatch(d, dr, k=2)
    good = [a for a, b in m if a.distance < 0.7 * b.distance]
    src = np.float32([k[a.queryIdx].pt for a in good]); dst = np.float32([kr[a.trainIdx].pt for a in good])
    M, inl = cv2.estimateAffinePartial2D(src, dst, method=cv2.RANSAC, ransacReprojThreshold=1.0, maxIters=5000, confidence=0.999)
    s = math.hypot(M[0,0], M[1,0]); a = math.degrees(math.atan2(M[1,0], M[0,0]))
    res.append({"i": i, "M": M.tolist(), "tx": float(M[0,2]), "ty": float(M[1,2]), "scale": s, "rot": a, "inl": int(inl.sum())})
    if i % 30 == 0: print(f"{i/30:5.2f}s tx={M[0,2]:7.2f} ty={M[1,2]:7.2f} rot={a:6.3f} scale={s:.4f} inl={int(inl.sum())}")
# tilt: near-vertical lines in reference (full res for accuracy)
cap = cv2.VideoCapture(V); cap.set(cv2.CAP_PROP_POS_FRAMES, REF); ok, full = cap.read()
gray = cv2.cvtColor(full, cv2.COLOR_BGR2GRAY)
edges = cv2.Canny(gray, 60, 160)
lines = cv2.HoughLinesP(edges, 1, np.pi/1800, threshold=80, minLineLength=70, maxLineGap=4)
angs = []; hangs = []
H, W = gray.shape
for x1, y1, x2, y2 in lines.reshape(-1, 4):
    dx, dy = x2 - x1, y2 - y1
    ang = math.degrees(math.atan2(dx, dy))  # deviation from vertical
    if dy < 0: ang = math.degrees(math.atan2(-dx, -dy))
    if abs(ang) < 8 and 0.38*H < (y1+y2)/2 < 0.85*H and 0.25*W < (x1+x2)/2 < 0.75*W:
        angs.append((ang, math.hypot(dx, dy)))
    h = math.degrees(math.atan2(dy, dx))
    if h > 90: h -= 180
    if h < -90: h += 180
    if abs(h) < 6 and 0.4*H < (y1+y2)/2 < 0.85*H and 0.3*W < (x1+x2)/2 < 0.7*W:
        hangs.append((h, math.hypot(dx, dy)))
def wmed(v):
    v = sorted(v); tot = sum(w for _, w in v); c = 0
    for a, w in v:
        c += w
        if c >= tot/2: return a
print("vertical lines", len(angs), "weighted median tilt (deg from vertical, +=top leans right):", wmed(angs))
print("horizontal lines", len(hangs), "weighted median angle:", wmed(hangs))
json.dump({"ref": REF, "n": n, "res": res, "vtilt": wmed(angs), "htilt": wmed(hangs)}, open(OUT, "w"))
cv2.imwrite(OUT.replace(".json", "_edges.jpg"), cv2.resize(edges, (960, 536)))
