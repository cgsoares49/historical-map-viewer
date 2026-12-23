r"""-230.4/-230.3 Rhizon -> Issa fleet (illyria0230_3a&b, split at lon 18.0: 130/018 | 130/012) and Issa siege crescent (illyria0230_4). DRAFT PNG only; reads canonical."""
import sys, os, math, pickle
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from agron232_layers import *
from shapely.geometry.polygon import orient
LAND = land_at(-230.3)
LAT0 = 42.9; KX = 111.32 * math.cos(math.radians(LAT0)); KY = 110.57
fw = lambda p: ((p[0] - 17.0) * KX, (p[1] - LAT0) * KY); bw = lambda p: (p[0] / KX + 17.0, p[1] / KY + LAT0); km = math.dist
ISSA = (16.1833, 43.0614); RHIZON = (18.693, 42.517)
CTRL = [RHIZON, (18.62, 42.44), (18.45, 42.40), (18.10, 42.42), (17.50, 42.50), (16.95, 42.60), (16.55, 42.78), (16.38, 42.95), (16.30, 43.08), (16.21, 43.10)]
def dens(w, step=1.0):
    o = [w[0]]
    for a, b in zip(w, w[1:]):
        n = max(1, int(km(a, b) / step)); o += [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(1, n + 1)]
    return o
def smooth(p, k):
    for _ in range(k): p = [p[0]] + [((p[i-1][0] + 2*p[i][0] + p[i+1][0]) / 4, (p[i-1][1] + 2*p[i][1] + p[i+1][1]) / 4) for i in range(1, len(p)-1)] + [p[-1]]
    return p
pts = smooth(dens([fw(p) for p in CTRL], 1.0), 25); n = len(pts); cum = [0]
for a, b in zip(pts, pts[1:]): cum.append(cum[-1] + km(a, b))
L = cum[-1]; out = []
for i, p in enumerate(pts):
    a, b = pts[max(i-1, 0)], pts[min(i+1, n-1)]; dx, dy = b[0]-a[0], b[1]-a[1]; d = math.hypot(dx, dy) or 1
    env = min(1, cum[i] / 20) * min(1, (L - cum[i]) / 20); off = 0.8 * env * (math.sin(2 * math.pi * cum[i] / 55 + 0.7) + 0.5 * math.sin(2 * math.pi * cum[i] / 21 + 1.9)) / 1.5
    out.append((p[0] - dy/d*off, p[1] + dx/d*off))
r = []
for i in range(n):
    rr = 3.5 + 0.1 * math.sin(2 * math.pi * 6 * cum[i] / L)
    if cum[i] < 6: f = 1 - cum[i] / 6; rr = rr * (1 - f) + 2.2 * f
    if L - cum[i] < 6: f = 1 - (L - cum[i]) / 6; rr = rr * (1 - f) + 3.8 * f
    r.append(rr)
G = unary_union([Point(q).buffer(rr, resolution=10) for q, rr in zip(out, r)]); assert G.geom_type == "Polygon"
FL = orient(Polygon([(round(x, 4), round(y, 4)) for x, y in [bw(q) for q in LineString(list(G.exterior.coords)).simplify(0.3).coords][:-1]]), -1.0)
def piece(poly, bx):
    g = poly.intersection(bx); assert g.geom_type == "Polygon", g.geom_type
    return orient(Polygon([(round(x, 4), round(y, 4)) for x, y in g.exterior.coords]), -1.0)
fa = piece(FL, box(18.0, 40, 30, 50)); fb = piece(FL, box(10, 40, 18.0, 50))
ch = lambda g: sorted({q for q in g.exterior.coords if abs(q[0] - 18.0) < 1e-9}); assert ch(fa) == ch(fb) and len(ch(fa)) == 2, (ch(fa), ch(fb))
Q = lambda g: Polygon([fw(q) for q in g.exterior.coords])
print("fleet: centreline %.0f km (%.1f d at 40 km/d) pieces a(130/018) %.0f km2, b(130/012) %.0f km2, width %.1f km, ring pts %d/%d" % (L, L/40, Q(fa).area, Q(fb).area, 2*Q(FL).area/Q(FL).length, len(fa.exterior.coords)-1, len(fb.exterior.coords)-1))
# ---- siege crescent: land side of Issa, annulus 1.8-3.6 km ----
c = Point(fw(ISSA)); LK = Polygon([fw(q) for q in LAND.intersection(box(15.9, 42.9, 16.5, 43.25)).exterior.coords]) if LAND.intersection(box(15.9, 42.9, 16.5, 43.25)).geom_type == "Polygon" else unary_union([Polygon([fw(q) for q in g.exterior.coords]) for g in LAND.intersection(box(15.9, 42.9, 16.5, 43.25)).geoms])
near = LK.intersection(c.buffer(5.0)); cen = near.centroid; ang = math.atan2(cen.y - c.y, cen.x - c.x)
sect = Polygon([(c.x, c.y)] + [(c.x + 6 * math.cos(ang + t), c.y + 6 * math.sin(ang + t)) for t in [math.radians(k) for k in range(-100, 101, 5)]])
S = c.buffer(3.6).difference(c.buffer(1.8)).intersection(sect).intersection(LK).buffer(0.2).buffer(-0.2)
if S.geom_type != "Polygon": S = max(S.geoms, key=lambda g: g.area)
SG = orient(Polygon([(round(x, 4), round(y, 4)) for x, y in [bw(q) for q in S.simplify(0.15).exterior.coords][:-1]]), -1.0)
print("siege crescent: %.1f km2, %d pts, centre-of-land bearing %.0f deg, valid %s" % (Q(SG).area, len(SG.exterior.coords)-1, math.degrees(ang), SG.is_valid))
pickle.dump({"fa": list(fa.exterior.coords)[:-1], "fb": list(fb.exterior.coords)[:-1], "siege": list(SG.exterior.coords)[:-1], "ctrl": CTRL}, open(HERE + r"\issa230_rings.pkl", "wb"))
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
fig, axs = plt.subplots(1, 2, figsize=(15, 6.5), gridspec_kw={"width_ratios": [1.5, 1]})
for ax, bx in zip(axs, [(15.7, 18.9, 42.2, 43.4), (16.0, 16.45, 42.95, 43.2)]):
    for g in getattr(LAND, "geoms", [LAND]):
        xs, ys = zip(*g.exterior.coords); ax.fill(xs, ys, color="#e8e4c8"); ax.plot(xs, ys, color="#888866", lw=.5)
    for g, col in ((fa, "tab:blue"), (fb, "tab:cyan")):
        xs, ys = zip(*(list(g.exterior.coords))); ax.fill(xs, ys, color=col, alpha=.55); ax.plot(xs, ys, color="navy", lw=.7)
    xs, ys = zip(*list(SG.exterior.coords)); ax.fill(xs, ys, color="tab:red", alpha=.7)
    for nm, p in (("Rhizon", RHIZON), ("Issa (Vis)", ISSA), ("Lastovo", (16.88, 42.76)), ("Mljet", (17.5, 42.75)), ("Korcula", (17.0, 42.95)), ("Pharos (Hvar)", (16.65, 43.17)), ("Dubrovnik", (18.09, 42.64))):
        ax.plot(*p, "ko", ms=3); ax.annotate(nm, p, fontsize=8)
    ax.axvline(18.0, color="k", lw=.5, ls="--"); xs, ys = zip(*CTRL); ax.plot(xs, ys, "k.", ms=2)
    ax.set_xlim(bx[0], bx[1]); ax.set_ylim(bx[2], bx[3]); ax.set_aspect(1 / math.cos(math.radians((bx[2] + bx[3]) / 2))); ax.grid(alpha=.3)
fig.suptitle("DRAFT v1: Teuta's fleet Rhizon -> Issa (blue 130/018 | cyan 130/012 at lon 18.0) and siege crescent (red) on Issa's landward side; guess route", fontsize=9)
plt.tight_layout(); plt.savefig(EXP + r"\teuta230_issa_draft.png", dpi=75)
