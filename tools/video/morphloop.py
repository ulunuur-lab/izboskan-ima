"""Seamless loop: frames [s+X, e-X) as they are, then X frames that morph frame e-X+k into s+k (optical flow)."""
import cv2, numpy as np, sys, subprocess
IN, OUT, S0, E, X = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
cap = cv2.VideoCapture(IN); fr = []
while True:
    ok, f = cap.read()
    if not ok: break
    fr.append(f)
H, W = fr[0].shape[:2]
gx, gy = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
def flow(a, b):
    sa = cv2.cvtColor(cv2.resize(a, (W//2, H//2)), cv2.COLOR_BGR2GRAY)
    sb = cv2.cvtColor(cv2.resize(b, (W//2, H//2)), cv2.COLOR_BGR2GRAY)
    f = cv2.calcOpticalFlowFarneback(sa, sb, None, 0.5, 4, 25, 4, 7, 1.5, 0)
    f = cv2.resize(f, (W, H)) * 2
    return cv2.GaussianBlur(f, (0, 0), 3)
enc = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "30", "-i", "-",
                        "-c:v", "libx264", "-preset", "slow", "-crf", "12", "-pix_fmt", "yuv420p", OUT], stdin=subprocess.PIPE)
for i in range(S0 + X, E - X):
    enc.stdin.write(fr[i].tobytes())
for k in range(X):
    a = fr[E - X + k]; b = fr[S0 + k]
    t = (k + 1) / X; t = t * t * (3 - 2 * t)  # smooth step, ends exactly on frame s+X-1
    fl = flow(a, b)
    aw = cv2.remap(a, gx - t * fl[..., 0], gy - t * fl[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    bw = cv2.remap(b, gx + (1 - t) * fl[..., 0], gy + (1 - t) * fl[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    m = cv2.addWeighted(aw, 1 - t, bw, t, 0)
    enc.stdin.write(m.tobytes())
enc.stdin.close(); enc.wait()
print("frames", (E - X) - (S0 + X) + X, "=", ((E - X) - (S0 + X) + X) / 30, "s")
