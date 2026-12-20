r"""-232 K13170: Illyrian lembi flotilla Rhizon -> Ionian coast -> Elis coast -> Messenia (Methone). One snake, split at lat 40.0 and lon 20.0.
Rings -> agron232_rings.pkl + preview PNG.  Never writes canonical.  (route/dates are guesses; naval snakes may overlap coasts.)"""
import sys, os, math, pickle
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from agron232_layers import *
from shapely.geometry.polygon import orient
LAND = land_at(-232.5)
LAT0 = 39.7; KX = 111.32 * math.cos(math.radians(LAT0)); KY = 110.57
fw = lambda p: ((p[0] - 19.5) * KX, (p[1] - LAT0) * KY); bw = lambda p: (p[0] / KX + 19.5, p[1] / KY + LAT0)
km = math.dist
CTRL = [(18.693, 42.517), (18.60, 42.45), (18.50, 42.37), (18.58, 42.20), (18.85, 41.98), (19.00, 41.78), (19.02, 41.55), (18.95, 41.22), (18.93, 40.85),
        (19.00, 40.50), (19.12, 40.22), (19.25, 39.98), (19.30, 39.84), (19.42, 39.55), (19.62, 39.25), (19.88, 38.95), (20.02, 38.62), (20.10, 38.30),
        (20.30, 37.95), (20.45, 37.65), (20.75, 37.45), (21.02, 37.47), (21.20, 37.54), (21.28, 37.60), (21.36, 37.66), (21.44, 37.69), (21.50, 37.64), (21.50, 37.55), (21.47, 37.47),
        (21.48, 37.38), (21.52, 37.28), (21.51, 37.17), (21.55, 37.06), (21.64, 37.00), (21.71, 36.95), (21.77, 36.89)]
def dens(w, step=1.0):
    o = [w[0]]
    for a, b in zip(w, w[1:]):
        n = max(1, int(km(a, b) / step)); o += [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(1, n + 1)]
    return o
def smooth(p, k):
    for _ in range(k): p = [p[0]] + [((p[i-1][0] + 2*p[i][0] + p[i+1][0]) / 4, (p[i-1][1] + 2*p[i][1] + p[i+1][1]) / 4) for i in range(1, len(p)-1)] + [p[-1]]
    return p
pts = smooth(dens([fw(p) for p in CTRL], 1.0), 30); n = len(pts); cum = [0]
for a, b in zip(pts, pts[1:]): cum.append(cum[-1] + km(a, b))
L = cum[-1]; out = []
for i, p in enumerate(pts):
    a, b = pts[max(i-1, 0)], pts[min(i+1, n-1)]; dx, dy = b[0]-a[0], b[1]-a[1]; d = math.hypot(dx, dy) or 1
    env = min(1, cum[i] / 25) * min(1, (L - cum[i]) / 25)
    off = 0.9 * env * (math.sin(2 * math.pi * cum[i] / 70 + 0.9) + 0.5 * math.sin(2 * math.pi * cum[i] / 26 + 2.0)) / 1.5
    out.append((p[0] - dy/d*off, p[1] + dx/d*off))
r = []
for i in range(n):
    rr = 2.9 + 0.12 * math.sin(2 * math.pi * 7 * cum[i] / L + 0.7)
    if cum[i] < 8: f = 1 - cum[i] / 8; rr = rr * (1 - f) + 2.0 * f           # tail: thinner
    if L - cum[i] < 6: f = 1 - (L - cum[i]) / 6; rr = rr * (1 - f) + 3.0 * f  # round head
    r.append(rr)
for _ in range(4): r = [r[0]] + [(r[i-1] + 2*r[i] + r[i+1]) / 4 for i in range(1, n-1)] + [r[-1]]
G = unary_union([Point(q).buffer(rr, resolution=10) for q, rr in zip(out, r)]); assert G.geom_type == "Polygon", G.geom_type
ring = [bw(q) for q in LineString(list(G.exterior.coords)).simplify(0.35).coords][:-1]
P = orient(Polygon([(round(x, 4), round(y, 4)) for x, y in ring]), -1.0); assert P.is_valid
print("centreline %.0f km (%.1f d at 16.09 km/d, %.1f d at 40 km/d)  ring %d pts  area %.0f km2" % (L, L/16.09, L/40, len(P.exterior.coords)-1, Polygon([fw(q) for q in P.exterior.coords]).area))
def piece(poly, bx): 
    g = poly.intersection(bx); assert g.geom_type == "Polygon", g.geom_type
    return Polygon([(round(x, 4), round(y, 4)) for x, y in g.exterior.coords])
BIG = 40
N  = piece(P, box(10, 40.0, 30, 50))
S1 = piece(P, box(10, 30, 20.0, 40.0))
S2 = piece(P, box(20.0, 30, 30, 40.0))
def online(g, axis, v): return sorted({q for q in g.exterior.coords if abs(q[axis] - v) < 1e-9})
cN = online(N, 1, 40.0); cS1 = online(S1, 1, 40.0); cS1b = online(S1, 0, 20.0); cS2 = online(S2, 0, 20.0)
print("chords: lat40 N", cN, "| lat40 S1", cS1, "| lon20 S1", cS1b, "| lon20 S2", cS2)
assert cN == cS1 and len(cN) == 2 and cS1b == cS2 and len(cS2) == 2, "chord mismatch"
rings = {"illyria0232_1a": ("130/018", [q for q in N.exterior.coords][:-1]), "illyria0232_1b": ("125/015", [q for q in S1.exterior.coords][:-1]), "illyria0232_1c": ("125/020", [q for q in S2.exterior.coords][:-1])}
for nm, (tl, rg) in rings.items():
    Q = Polygon([fw(q) for q in rg]); ov = Polygon(rg).intersection(LAND).area * KX * KY
    print("%-15s %-8s %3d pts  area %5.0f km2  width %.1f km  valid %s  land overlap %.0f km2" % (nm, tl, len(rg), Q.area, 2 * Q.area / Q.length, Q.is_valid, ov))
ELIS = box(21.0, 37.3, 21.8, 38.0); MESS = box(21.3, 36.6, 22.2, 37.3)
for nm, rg_ in (("Elis", ELIS), ("Messenia", MESS)):
    ov = P.intersection(LAND).intersection(rg_); print("land overlap in %-8s %.0f km2 (%s)" % (nm, ov.area * KX * KY, ", ".join("%.3f,%.3f" % (g.centroid.x, g.centroid.y) for g in getattr(ov, "geoms", [ov]) if g.area * KX * KY > 1)))
pickle.dump(rings, open(HERE + r"\agron232_rings.pkl", "wb"))
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
fig, axs = plt.subplots(1, 3, figsize=(20, 12), gridspec_kw={"width_ratios": [1, 1, 1]})
bxs = [(18.0, 20.2, 40.0, 42.8), (18.8, 20.9, 38.3, 40.3), (20.0, 22.1, 36.6, 38.2)]
for ax, bx in zip(axs, bxs):
    for g in getattr(LAND, "geoms", [LAND]):
        xs, ys = zip(*g.exterior.coords); ax.fill(xs, ys, color="#e8e4c8"); ax.plot(xs, ys, color="#888866", lw=.5)
    for (nm, (tl, rg)), c in zip(rings.items(), ("tab:red", "tab:green", "tab:blue")):
        xs, ys = zip(*(list(rg) + [rg[0]])); ax.fill(xs, ys, color=c, alpha=.6, label=nm + " " + tl)
    xs, ys = zip(*CTRL); ax.plot(xs, ys, "k.", ms=2)
    for nm, p in (("Rhizon", (18.693, 42.517)), ("Corcyra", (19.92, 39.62)), ("Leucas", (20.7, 38.83)), ("Zakynthos", (20.9, 37.78)), ("Cyllene", (21.15, 37.93)), ("Pylos", (21.7, 36.91)), ("Methone", (21.7, 36.82)), ("Cyparissia", (21.67, 37.25)), ("Katakolo", (21.32, 37.64))): ax.plot(*p, "ro", ms=3); ax.annotate(nm, p, fontsize=8)
    ax.axhline(40.0, color="k", lw=.5, ls="--"); ax.axvline(20.0, color="k", lw=.5, ls="--")
    ax.set_xlim(bx[0], bx[1]); ax.set_ylim(bx[2], bx[3]); ax.set_aspect(1 / math.cos(math.radians((bx[2] + bx[3]) / 2))); ax.grid(alpha=.3); ax.legend(fontsize=8, loc="lower left")
plt.tight_layout(); plt.savefig(EXP + r"\agron232_preview.png", dpi=60)
