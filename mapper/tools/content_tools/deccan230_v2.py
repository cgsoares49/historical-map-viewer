r"""Deccan -230.5: Linn Atlas outlines over MAPPER (needs deccan230.pkl). PNG only."""
import pickle, math, sys
sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper")
sys.stdout.reconfigure(encoding="utf-8")
import numpy as np, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, contourpy
from PIL import Image
from scipy import ndimage
from shapely.geometry import Polygon
from shapely.ops import unary_union
E = r"C:\My stuff\ClaudeTest\mapper\exports"
ents = pickle.load(open(E + r"\deccan230.pkl", "rb"))
im = Image.open(r"C:\My stuff\HISTORY\downloaded maps\03C BC\India\Linn Atlas 230 BC.png").convert("RGB"); k = im.width / 2576
d = lambda x, y: (750 + x / 1.5, 750 + y / 1.5)     # crop pixel -> displayed pixel
CP = {"Sopara": (d(148, 249), (72.80, 19.41)), "Amaravati": (d(662, 427), (80.36, 16.58)), "Kaveripattinam": (d(646, 822), (79.85, 11.14)),
      "Muziris": (d(382, 892), (76.20, 10.20)), "Bharuch": ((872, 507), (72.99, 21.70)), "Ujjain": ((1278, 335), (75.78, 23.18))}
a = np.array(im).astype(int); r, g, b = a[..., 0], a[..., 1], a[..., 2]
def near(c, t=14): return (abs(r - c[0]) <= t) & (abs(g - c[1]) <= t) & (abs(b - c[2]) <= t)
# ---- georeference: match the Atlas coastline to the CST coastline (quadratic fit, iterative closest point)
import export_polity_polygons as X
from scipy.spatial import cKDTree
X.DATA_DIR = r"C:\My stuff\mapper"
C = []
for la in ("110", "105", "100", "095"):
    for lo in ("070", "075", "080"):
        for v in X.load_tile(la, lo)["cst_by_index"].values():
            q = np.array(v["points"], float)
            for p0, p1 in zip(q[:-1], q[1:]):
                n_ = int(np.hypot(*(p1 - p0)) / 0.03) + 1
                C += [p0 + (p1 - p0) * t for t in np.linspace(0, 1, n_, endpoint=False)]
C = np.array(C); C = C[(C[:, 0] > 71) & (C[:, 0] < 87) & (C[:, 1] > 8) & (C[:, 1] < 23)]
C = C[~((C[:, 0] > 79.3) & (C[:, 1] < 10.2))]                     # leave Sri Lanka out
sea = near((157, 195, 251), 28) | near((150, 185, 245), 28)
sea = ndimage.binary_opening(sea, iterations=2)
edge = sea ^ ndimage.binary_erosion(sea)
ys, xs = np.nonzero(edge); keep = (xs > 800 * k) & (xs < 1800 * k) & (ys > 560 * k) & (ys < 1300 * k) & ~((xs > 1140 * k) & (ys > 1230 * k))
P = np.c_[xs[keep], ys[keep]].astype(float)[::3]
feat = lambda p, q: np.c_[np.ones(len(p)), p / 1000, (p / 1000) ** 2, p[:, :1] * p[:, 1:] / 1e6][:, :q]
# start: simple scale fit from the two ends of the peninsula
x0, y0 = d(148, 249); P0 = np.array([[d(120, 190), (72.75, 20.0)], [d(780, 440), (81.3, 16.3)], [d(500, 1010), (77.55, 8.1)], [d(1040, 200), (85.0, 19.6)]], dtype=object)
src = np.array([[u * k, v * k] for (u, v) in P0[:, 0]]); dst = np.array([list(g_) for g_ in P0[:, 1]])
A = np.linalg.lstsq(feat(src, 3), dst, rcond=None)[0]; T = cKDTree(C)
for it, (q, lim) in enumerate([(3, 1.5)] * 15 + [(3, .8)] * 15 + [(6, .5)] * 25 + [(6, .25)] * 25):
    A = np.vstack([A, np.zeros((q - len(A), 2))]) if len(A) < q else A; G_ = feat(P, q) @ A; dist, j = T.query(G_); m_ = dist < lim
    A = np.linalg.lstsq(feat(P[m_], q), C[j[m_]], rcond=None)[0]
dist, j = T.query(feat(P, 6) @ A)
print("coast fit: median %.0f km, 75%% within %.0f km, points used %d of %d" % (np.median(dist) * 108, np.percentile(dist, 75) * 108, (dist < .25).sum(), len(P)))
to_geo = lambda x, y: tuple((feat(np.array([[x, y]], float), 6) @ A)[0])
def pick(x, y): p = a[int((750 + y / 1.5) * k), int((750 + x / 1.5) * k)]; return tuple(int(v) for v in p)
def region(seed, box, t=14, close=8, col=None):
    col = col or pick(*seed)
    m = near(col, t); bx = np.zeros_like(m); x0, y0, x1, y1 = box
    bx[int((750 + y0 / 1.5) * k):int((750 + y1 / 1.5) * k), int((750 + x0 / 1.5) * k):int((750 + x1 / 1.5) * k)] = True
    m = ndimage.binary_fill_holes(ndimage.binary_closing(m & bx, iterations=close))
    lab, n = ndimage.label(m); m = lab == 1 + np.argmax(ndimage.sum(m, lab, range(1, n + 1)))
    c = max(contourpy.contour_generator(z=np.pad(m, 1).astype(float)).lines(0.5), key=len)
    return Polygon([to_geo(x - 1, y - 1) for x, y in c]).buffer(0).simplify(0.03)
atlas = {"Satavahanas": region((520, 300), (460, 240, 800, 490)), "Rathikas": region((235, 260), (190, 180, 285, 310), 6, 6),
         "Sala": region((668, 484), (645, 418, 755, 492), 12, 14, col=(214, 196, 205)), "Maurya": region((900, 150), (100, 0, 1500, 470), 30, 12)}
km = lambda s: s.area * 111.32 * 110.57 * math.cos(math.radians(17))
for n, s in atlas.items(): print(n, round(km(s)), [round(v, 1) for v in s.bounds])
pickle.dump(atlas, open(E + r"\deccan230_atlas.pkl", "wb"))
def polys(s): return [p for p in getattr(s, "geoms", [s]) if p.geom_type == "Polygon"]
pal = {"Maurya Empire": "#f4a460", "UNKNOWN": "#eeeeee", "Saurashtra": "#d8b878", "Kalinga": "#c890c0", "Chola": "#b0a090", "Chera": "#b060a0", "Pandya": "#e8d070", "Sattyaputas": "#60b0b0", "Anuradhapura": "#c07040"}
fig, ax = plt.subplots(figsize=(14, 10), dpi=110)
for t, i, n, s, at in ents:
    for p in polys(s): ax.fill(*p.exterior.xy, fc=pal.get(n.split(" - ")[0], "#cccccc"), ec="#777777", lw=0.6)
    if km(s) > 9000 and n != "UNKNOWN":
        q = s.representative_point()
        if 72 < q.x < 83.6 and 13.2 < q.y < 20.8: ax.text(q.x, q.y, "%s #%d\n%s" % (t, i, n[:18]), fontsize=7, ha="center", bbox=dict(fc="white", ec="none", alpha=.6))
for n, c in (("Maurya", "#c00000"), ("Satavahanas", "#0030d0"), ("Rathikas", "#000000"), ("Sala", "#a00080")):
    for p in polys(atlas[n]):
        xy = np.array(p.exterior.coords)
        if n == "Maurya": xy = np.where(((xy[:, 1] < 19.6) & (xy[:, 0] > 72.9) & ~((xy[:, 0] > 81.3)))[:, None], xy, np.nan)
        ax.plot(*xy.T, c=c, lw=2, label="Atlas Maurya (south edge)" if n == "Maurya" else "Atlas " + n)
ax.set_xlim(72, 84); ax.set_ylim(13, 21); ax.set_aspect(1.04); ax.legend(loc="lower right")
ax.set_title("MAPPER at -230 (fill) with Linn Atlas 230 BC outlines")
fig.tight_layout(); fig.savefig(E + r"\deccan230_v2.png")
