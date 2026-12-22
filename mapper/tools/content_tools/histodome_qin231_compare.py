r"""-231 Qin cells (K13184 Zhao, K13185 Han): compare new-series Histodome frames 232 -> 231.  Read-only.
Registers the new frame to the old frame model (histodome_new_register), finds changed pixels, names the polity colours on both sides, and converts regions to lon/lat + km2."""
import sys, os, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.stdout.reconfigure(encoding="utf-8")
import histodome_new_register as R
from PIL import Image, ImageFilter
NEWD = "C:/My stuff/HISTORY/downloaded maps/new Histodome pre_Qin China/"; OLD233 = "C:/My stuff/HISTORY/downloaded maps/03C BC/China/histodome 233 BC.png"
m = np.load(os.path.join(HERE, 'histodome_model.npy')); n, l0 = m[0], m[1]; M = m[2:].reshape(3, 2)
def inv(P):
    Xy = (P - M[2]) @ np.linalg.inv(M[:2]); r = np.hypot(Xy[:, 0], Xy[:, 1]); th = np.arctan2(Xy[:, 0], -Xy[:, 1])
    return np.c_[l0 + np.degrees(th / n), np.degrees(np.pi / 2 - 2 * np.arctan((r * n) ** (1 / n)))]
def load(y): return np.array(Image.open(NEWD + "%d.png" % y).convert("RGB"), int)
A232, A231 = load(232), load(231)
H, W = A232.shape[:2]; print("frame", W, "x", H)
# sample the two colours not in R.PAL (Han, Wei) from the 232 frame (display coords x1.6 of the 1600-wide view)
def px(x, y): return tuple(int(v) for v in A232[int(y * 1.6), int(x * 1.6)])
SAMP = {"Qin": px(700, 600), "Chu": px(950, 700), "Qi": px(1060, 400), "Zhao": px(945, 340), "Yan": px(1100, 200), "Han": px(905, 525), "Wei": px(985, 440), "sea": px(1200, 800), "white": px(300, 800)}
print("palette samples:", SAMP)
names = list(SAMP); cols = np.array([SAMP[k] for k in names])
def name_of(a):   # nearest palette name per pixel (vectorised)
    d = np.abs(a[..., None, :] - cols).sum(-1); return np.array(names)[d.argmin(-1)], d.min(-1)
diff = np.abs(A232 - A231).sum(2); mask = diff > 60
mask[:, :780] = False; mask[:int(H * 0.05)] = False; mask[int(H * 0.93):] = False
mask = np.array(Image.fromarray((mask * 255).astype("uint8")).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.MinFilter(3))) > 0
print("changed px (map area):", int(mask.sum()))
# label (4-connected) on a 2x downsample
ds = mask[::2, ::2]; lab = np.zeros(ds.shape, int); cur = 0
for y0, x0 in zip(*np.where(ds)):
    if lab[y0, x0]: continue
    cur += 1; st = [(y0, x0)]; lab[y0, x0] = cur
    while st:
        y, x = st.pop()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)):
            yy, xx = y + dy, x + dx
            if 0 <= yy < ds.shape[0] and 0 <= xx < ds.shape[1] and ds[yy, xx] and not lab[yy, xx]: lab[yy, xx] = cur; st.append((yy, xx))
A, t = R.register(NEWD + "231.png", OLD233)
def km2_per_px(x, y):
    P = np.array([[x, y], [x + 1, y], [x, y + 1]], float) @ A.T + t; G = inv(P); k = np.cos(np.radians(G[0, 1]))
    return abs((G[1, 0] - G[0, 0]) * 111.32 * k * (G[2, 1] - G[0, 1]) * 110.57 - (G[2, 0] - G[0, 0]) * 111.32 * k * (G[1, 1] - G[0, 1]) * 110.57)
out = []
for c in range(1, cur + 1):
    ys, xs = np.where(lab == c); ys, xs = ys * 2, xs * 2
    if len(xs) < 40: continue
    n232, _ = name_of(A232[ys, xs]); n231, _ = name_of(A231[ys, xs])
    pair = {}
    for a, b in zip(n232, n231): pair[(a, b)] = pair.get((a, b), 0) + 1
    top = sorted(pair.items(), key=lambda kv: -kv[1])[:2]
    P = np.c_[xs, ys].astype(float) @ A.T + t; G = inv(P); area = len(xs) * 4 * km2_per_px(xs.mean(), ys.mean())
    out.append((area, c, len(xs) * 4, (xs.min(), ys.min(), xs.max(), ys.max()), (G[:, 0].min(), G[:, 1].min(), G[:, 0].max(), G[:, 1].max()), (G[:, 0].mean(), G[:, 1].mean()), top))
for area, c, npx, bb, gb, cen, top in sorted(out, reverse=True)[:14]:
    print("comp %2d  %6d px  ~%7.0f km2  px bbox %s  lon %.2f-%.2f lat %.2f-%.2f  centroid (%.2f, %.2f)  changes %s" % (c, npx, area, bb, gb[0], gb[2], gb[1], gb[3], cen[0], cen[1], top))
np.save(os.path.join(os.environ.get("CLAUDE_JOB_DIR", "."), "tmp", "q231_lab.npy"), lab); np.save(os.path.join(os.environ.get("CLAUDE_JOB_DIR", "."), "tmp", "q231_At.npy"), np.r_[A.ravel(), t])
