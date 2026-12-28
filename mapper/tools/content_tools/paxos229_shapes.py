r"""-229.6..-229.5 battle off Paxos: Achaean fleet, Acarnanian ships, Illyrian squadron.  DRAFT PNG only; reads canonical."""
import sys, os, math, pickle
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from agron232_layers import *
from shapely.geometry.polygon import orient
LAND = land_at(-229.6)
KX = 111.32 * math.cos(math.radians(39.0)); KY = 110.57
fw = lambda p: ((p[0] - 20.0) * KX, (p[1] - 39.0) * KY); bw = lambda p: (p[0] / KX + 20.0, p[1] / KY + 39.0); km = math.dist
BATTLE = (20.13, 39.30)
ROUTES = {
 "Achaean": [(21.73, 38.26), (21.55, 38.30), (21.25, 38.27), (21.00, 38.29), (20.75, 38.42), (20.52, 38.55), (20.42, 38.75), (20.40, 39.00), (20.30, 39.14), (20.14, 39.285)],
 "Acarnanian": [(20.71, 38.84), (20.66, 38.89), (20.56, 38.93), (20.50, 39.02), (20.47, 39.15), (20.37, 39.29), (20.27, 39.345), (20.175, 39.335)],
 "Illyrian": [(19.97, 39.60), (20.04, 39.55), (20.08, 39.48), (20.10, 39.41), (20.11, 39.335)]}
COL = {"Achaean": "tab:orange", "Acarnanian": "tab:green", "Illyrian": "tab:blue"}
def dens(w, step=0.5):
    o = [w[0]]
    for a, b in zip(w, w[1:]):
        n = max(1, int(km(a, b) / step)); o += [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(1, n + 1)]
    return o
def smooth(p, k):
    for _ in range(k): p = [p[0]] + [((p[i-1][0] + 2*p[i][0] + p[i+1][0]) / 4, (p[i-1][1] + 2*p[i][1] + p[i+1][1]) / 4) for i in range(1, len(p)-1)] + [p[-1]]
    return p
def snake(ctrl, R=3.2):
    pts = smooth(dens([fw(p) for p in ctrl]), 40); cum = [0]
    for a, b in zip(pts, pts[1:]): cum.append(cum[-1] + km(a, b))
    L = cum[-1]; rs = []
    for c in cum:
        r = R + 0.1 * math.sin(2 * math.pi * 6 * c / L)
        if c < 6: r = r * c / 6 + 2.0 * (1 - c / 6)
        if L - c < 6: f = 1 - (L - c) / 6; r = r * (1 - f) + (R + 0.3) * f
        rs.append(r)
    G = unary_union([Point(q).buffer(r, resolution=10) for q, r in zip(pts, rs)]); assert G.geom_type == "Polygon"
    ring = [bw(q) for q in LineString(list(G.exterior.coords)).simplify(0.25).coords][:-1]
    P = orient(Polygon([(round(x, 4), round(y, 4)) for x, y in ring]), -1.0); assert P.is_valid
    ov = P.intersection(LAND).area / P.area
    print("centreline %.0f km, %d pts, land overlap %.0f%%, bounds %s" % (L, len(ring), 100 * ov, [round(v, 2) for v in P.bounds]))
    return P
S = {k: snake(v) for k, v in ROUTES.items()}
pickle.dump({"rings": {k: list(v.exterior.coords)[:-1] for k, v in S.items()}, "routes": ROUTES, "battle": BATTLE}, open(EXP + r"\paxos229.pkl", "wb"))
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
fig, axs = plt.subplots(1, 2, figsize=(15, 7), gridspec_kw={"width_ratios": [1.6, 1]})
for ax, bx in zip(axs, [(19.4, 22.0, 37.95, 39.85), (19.7, 20.65, 39.0, 39.75)]):
    for g in getattr(LAND, "geoms", [LAND]):
        xs, ys = zip(*g.exterior.coords); ax.fill(xs, ys, color="#e8e4c8"); ax.plot(xs, ys, color="#888866", lw=.5)
    for k in ("Achaean", "Acarnanian", "Illyrian"):
        xs, ys = zip(*S[k].exterior.coords); ax.fill(xs, ys, color=COL[k], alpha=.65, label=k)
    ax.plot(*BATTLE, "rx", ms=10, mew=2)
    for nm, p in (("Patrae", (21.73, 38.25)), ("Leucas", (20.71, 38.83)), ("Paxos", (20.17, 39.20)), ("Corcyra", (19.92, 39.62)), ("Ithaca", (20.68, 38.40)), ("Cephalonia", (20.55, 38.22))):
        if bx[0] < p[0] < bx[1] and bx[2] < p[1] < bx[3]: ax.plot(*p, "ko", ms=3); ax.annotate(nm, p, fontsize=8)
    ax.axvline(20.0, color="k", lw=.5, ls="--")
    ax.set_xlim(bx[0], bx[1]); ax.set_ylim(bx[2], bx[3]); ax.set_aspect(1 / math.cos(math.radians(39))); ax.grid(alpha=.3)
axs[0].legend(loc="lower left", fontsize=9)
fig.suptitle("DRAFT: battle off Paxos (red x), -229.6 to -229.5; routes are guesses; dashed line = tile edge at 20 E", fontsize=10)
plt.tight_layout(); plt.savefig(EXP + r"\paxos229_draft.png", dpi=90)
