"""Lock every frame to the reference frame (tripod look), level the horizon, crop the edges."""
import cv2, numpy as np, json, sys, subprocess, math
V, MOTION, OUT, LEVEL, LAST = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4]), int(sys.argv[5])
OW = int(sys.argv[6]) if len(sys.argv) > 6 else 1280  # output width
mo = json.load(open(MOTION))
W, H = 1920, 1072
cx, cy = W / 2, H / 2
def full(M):  # half-res transform -> full-res
    M = np.array(M, float); M[:, 2] *= 2; return np.vstack([M, [0, 0, 1]])
mats = [full(r["M"]) for r in mo["res"][:LAST]]
def lvl(z):
    R = cv2.getRotationMatrix2D((cx, cy), LEVEL, z); return np.vstack([R, [0, 0, 1]])
def ok(z):
    corners = np.array([[0, 0, 1], [W, 0, 1], [0, H, 1], [W, H, 1], [cx, 0, 1], [cx, H, 1], [0, cy, 1], [W, cy, 1]], float).T
    for M in mats:
        A = lvl(z) @ M
        src = np.linalg.inv(A) @ corners
        if (src[0] < 1).any() or (src[0] > W - 2).any() or (src[1] < 1).any() or (src[1] > H - 2).any():
            return False
    return True
z = 1.0
while not ok(z): z += 0.002
print("zoom needed", round(z, 3))
ow = OW; oh = int(round(OW * H / W / 2)) * 2
enc = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{ow}x{oh}", "-r", "30", "-i", "-",
                        "-c:v", "libx264", "-preset", "slow", "-crf", "8", "-pix_fmt", "yuv420p", OUT], stdin=subprocess.PIPE)
cap = cv2.VideoCapture(V)
for i in range(LAST):
    ok_, f = cap.read()
    if not ok_: break
    A = (lvl(z) @ mats[i])[:2]
    g = cv2.warpAffine(f, A, (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT)
    if ow != W: g = cv2.resize(g, (ow, oh), interpolation=cv2.INTER_AREA)
    enc.stdin.write(g.tobytes())
enc.stdin.close(); enc.wait()
print("written", OUT)
