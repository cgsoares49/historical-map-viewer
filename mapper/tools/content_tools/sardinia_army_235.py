r"""-235 Sardinia army (T. Manlius Torquatus): Caralis -> native interior (PAR 125/005 #72), one tile. Ring -> pkl + preview."""
import sys, os, math, pickle
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper")
import export_polity_polygons as X
X.DATA_DIR = r"C:\My stuff\mapper"
from iwa_lib import parse_iwa
from shapely.geometry import Polygon, LineString, Point
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
CAR, END = (9.11, 39.22), (9.22, 39.78)
VIA = [(9.135, 39.247), (9.075, 39.36), (9.10, 39.52), (9.17, 39.64), END]     # north up the Campidano edge into the Trexenta / Sarcidano (guess)
KX, KY = 111.32 * math.cos(math.radians(39.5)), 110.57
fw = lambda p: ((p[0] - 9) * KX, (p[1] - 39) * KY); bw = lambda p: (p[0] / KX + 9, p[1] / KY + 39)
T = X.load_tile("125", "005")
def poly(idx):
    e = next(e for e in T["par_entries"] if e["entryIndex"] == idx)
    ring, _ = X.build_combined_ring(e["polyRefs"], T["cst_by_index"], T["pol_by_index"])
    P = X.ring_to_polygon(ring, [0]).buffer(0)
    return unary_union([Polygon([fw(q) for q in g.exterior.coords]) for g in getattr(P, "geoms", [P])])
LAND, NATIVE = poly(3), poly(72)
lakes = []
for rings in parse_iwa(r"C:\My stuff\mapper\inwaters\125\IWA005.PRN"):
    if len(rings[0]["pts"]) >= 3:
        p = Polygon([fw(q) for q in rings[0]["pts"]]).buffer(0)
        if p.intersects(LAND): lakes.append(p)
BIG = unary_union([p for p in lakes if p.area >= 3.0])
line = [fw(p) for p in VIA]
def dens(w, step=0.5):
    o = [w[0]]
    for a, b in zip(w, w[1:]):
        n_ = max(1, int(math.dist(a, b) / step))
        o += [(a[0] + (b[0] - a[0]) * k / n_, a[1] + (b[1] - a[1]) * k / n_) for k in range(1, n_ + 1)]
    return o
pts = dens(line); n = len(pts)
def smooth(p, k):
    for _ in range(k): p = [p[0]] + [((p[i-1][0] + 2*p[i][0] + p[i+1][0]) / 4, (p[i-1][1] + 2*p[i][1] + p[i+1][1]) / 4) for i in range(1, len(p)-1)] + [p[-1]]
    return p
pts = smooth(pts, 40); cum = [0]
for a, b in zip(pts, pts[1:]): cum.append(cum[-1] + math.dist(a, b))
L = cum[-1]; out = []
for i, p in enumerate(pts):
    a, b = pts[max(i-1, 0)], pts[min(i+1, n-1)]; dx, dy = b[0]-a[0], b[1]-a[1]; d = math.hypot(dx, dy) or 1
    off = 1.6 * math.sin(math.pi * cum[i] / L) ** 0.5 * math.sin(2 * math.pi * cum[i] / 34 + 0.6)
    out.append((p[0] - dy/d*off, p[1] + dx/d*off))
r = [5.0 + 0.3 * math.sin(2 * math.pi * 5 * cum[i] / L + 1.1) for i in range(n)]
r[0], r[-1] = 4.7, 5.1
G = unary_union([Point(q).buffer(rr, resolution=10) for q, rr in zip(out, r)]); assert G.geom_type == "Polygon"
S = orient(Polygon(G.exterior).simplify(0.45), -1.0)
c = list(S.exterior.coords)[:-1]; k = min(range(len(c)), key=lambda i: math.dist(c[i], (fw(VIA[0])[0] + 1, fw(VIA[0])[1] - 4.7))); c = c[k:] + c[:k]
ring = [(round(bw(q)[0], 4), round(bw(q)[1], 4)) for q in c]; P = Polygon([fw(q) for q in ring]); assert P.is_valid
print("centreline %.0f km (%.1f days at 16.09), %d pts, area %.0f km2, mean width %.1f km" % (L, L / 16.09, len(ring), P.area, 2 * P.area / P.length))
print("sea %.2f km2 | waters>=3 km2 %.2f | small waters %.2f | head in native area %s, %.0f km from its edge | lat max %.3f" % (
    P.difference(LAND).area, P.intersection(BIG).area, sum(P.intersection(p).area for p in lakes if p.area < 3), NATIVE.contains(Point(fw(END))), Point(fw(END)).distance(NATIVE.boundary), max(q[1] for q in ring)))
pickle.dump({"ring": ring}, open(os.path.join(HERE, "sardinia_army_235_ring.pkl"), "wb"))
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
fig, ax = plt.subplots(figsize=(8, 8))
def draw(g, **kw):
    for q in getattr(g, "geoms", [g]):
        if not q.is_empty: xs, ys = zip(*[bw(v) for v in q.exterior.coords]); ax.fill(xs, ys, **kw)
draw(LAND, color="#e8c8c8"); draw(NATIVE, color="#eeeecc")
for p in lakes: draw(p, color="#6baed6")
xs, ys = zip(*(ring + ring[:1])); ax.fill(xs, ys, color="tab:red", alpha=.7)
for nm, p in (("Caralis", CAR), ("head", END)): ax.plot(*p, "ko", ms=3); ax.annotate(nm, p, xytext=(4, 3), textcoords="offset points")
ax.set_xlim(8.3, 9.9); ax.set_ylim(38.85, 40.15); ax.set_aspect(1 / math.cos(math.radians(39.5))); ax.grid(alpha=.3)
ax.set_title("pink = Roman, cream = Sardinians, red = new army")
plt.tight_layout(); plt.savefig(r"C:\My stuff\ClaudeTest\mapper\exports\sardinia235_army_preview.png", dpi=95)
