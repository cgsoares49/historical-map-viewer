r"""-230 Scerdilaidas' army Rhizon -> Antigoneia (Jerme) pass -> near Phoenice. DRAFT preview only (PNG first). Never writes canonical.
Head ends over the approved Epirote blob (epirus0230_1). Reads canonical; waypoints are guesses."""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from agron232_layers import *
from iwa_lib import parse_iwa
LAND = land_at(-230.6)
LAT0 = 41.0; KX = 111.32 * math.cos(math.radians(LAT0)); KY = 110.57
fw = lambda p: ((p[0] - 19.5) * KX, (p[1] - LAT0) * KY); bw = lambda p: (p[0] / KX + 19.5, p[1] / KY + LAT0)
km = math.dist
lakes = []
for tl in ("130/018", "125/015", "125/020"):
    a, b = tl.split("/")
    for rings in parse_iwa(r"C:\My stuff\mapper\inwaters\%s\IWA%s.PRN" % (a, b)):
        if len(rings[0]["pts"]) >= 3:
            p = Polygon(rings[0]["pts"]).buffer(0)
            if p.bounds[2] > 18.3 and p.bounds[0] < 20.8 and p.bounds[3] > 39.7 and p.bounds[1] < 42.7: lakes.append(p)
LAK = unary_union(lakes)
import heapq, numpy as np, shapely
CLEAR = float(os.environ.get("CLEAR", "4.0"))
KEY = [(18.693, 42.517), (19.52, 42.05), (19.64, 41.78), (19.95, 40.70), (20.02, 40.30), (20.15, 40.02), (20.20, 39.915)]
LANDK = Polygon([fw(q) for q in LAND.exterior.coords]) if LAND.geom_type == "Polygon" else unary_union([Polygon([fw(q) for q in g.exterior.coords]) for g in LAND.geoms])
LAKK = unary_union([Polygon([fw(q) for q in g.exterior.coords]) for g in getattr(LAK, "geoms", [LAK])])
OK = LANDK.buffer(-CLEAR).difference(LAKK.buffer(CLEAR)); shapely.prepare(OK)
CELL = 1.5; x0, y0 = fw((18.4, 39.7)); x1, y1 = fw((20.6, 42.7)); nx = int((x1-x0)/CELL)+1; ny = int((y1-y0)/CELL)+1
XX, YY = np.meshgrid(x0 + np.arange(nx)*CELL, y0 + np.arange(ny)*CELL)
free = shapely.contains_xy(OK, XX.ravel(), YY.ravel()).reshape(ny, nx)
cell = lambda p: (int(round((fw(p)[0]-x0)/CELL)), int(round((fw(p)[1]-y0)/CELL)))
def nearest_free(c):
    for rad in range(0, 40):
        for dx in range(-rad, rad+1):
            for dy in range(-rad, rad+1):
                v = (c[0]+dx, c[1]+dy)
                if 0 <= v[0] < nx and 0 <= v[1] < ny and free[v[1], v[0]]: return v
def astar(a, b):
    s = nearest_free(cell(a)); g = nearest_free(cell(b)); q = [(0, s)]; came = {}; cost = {s: 0}
    nb = [(1,0,1),(-1,0,1),(0,1,1),(0,-1,1),(1,1,1.4142),(1,-1,1.4142),(-1,1,1.4142),(-1,-1,1.4142)]
    while q:
        _, u = heapq.heappop(q)
        if u == g: break
        for dx, dy, w in nb:
            v = (u[0]+dx, u[1]+dy)
            if not (0 <= v[0] < nx and 0 <= v[1] < ny) or not free[v[1], v[0]]: continue
            c = cost[u] + w
            if c < cost.get(v, 1e18): cost[v] = c; came[v] = u; heapq.heappush(q, (c + math.hypot(v[0]-g[0], v[1]-g[1]), v))
    if g not in came and g != s: raise SystemExit("NO PATH %s -> %s at clearance %s" % (a, b, CLEAR))
    path = [g]
    while path[-1] != s: path.append(came[path[-1]])
    pts = [(x0 + c[0]*CELL, y0 + c[1]*CELL) for c in path[::-1]]
    out = [pts[0]]; i = 0
    while i < len(pts)-1:                                        # string-pull
        j = len(pts)-1
        while j > i+1 and not OK.contains(LineString([pts[i], pts[j]])): j -= 1
        out.append(pts[j]); i = j
    return out
route = []
for a_, b_ in zip(KEY, KEY[1:]):
    sgm = astar(a_, b_); route += sgm if not route else sgm[1:]
CTRL = [bw(q) for q in route]; CTRL[0] = KEY[0]; CTRL[-1] = KEY[-1]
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
    env = min(1, cum[i] / 25) * min(1, (L - cum[i]) / 25)
    off = 1.0 * env * (math.sin(2 * math.pi * cum[i] / 60 + 0.4) + 0.5 * math.sin(2 * math.pi * cum[i] / 23 + 1.3)) / 1.5
    out.append((p[0] - dy/d*off, p[1] + dx/d*off))
r = []
for i in range(n):
    rr = 4.6 + 0.2 * math.sin(2 * math.pi * 6 * cum[i] / L + 0.5)
    if cum[i] < 8: f = 1 - cum[i] / 8; rr = rr * (1 - f) + 3.2 * f          # tail thinner
    if L - cum[i] < 7: f = 1 - (L - cum[i]) / 7; rr = rr * (1 - f) + 5.4 * f  # round head
    r.append(rr)
for _ in range(4): r = [r[0]] + [(r[i-1] + 2*r[i] + r[i+1]) / 4 for i in range(1, n-1)] + [r[-1]]
G = unary_union([Point(q).buffer(rr, resolution=10) for q, rr in zip(out, r)]); assert G.geom_type == "Polygon", G.geom_type
ring = [bw(q) for q in LineString(list(G.exterior.coords)).simplify(0.35).coords][:-1]
P = Polygon([(round(x, 4), round(y, 4)) for x, y in ring]); Q = Polygon([fw(q) for q in P.exterior.coords])
print("centreline %.0f km (%.1f d at 16.09 km/d)  ring %d pts  area %.0f km2  width %.1f km  valid %s" % (L, L/16.09, len(ring), Q.area, 2*Q.area/Q.length, P.is_valid))
print("land overlap-miss (sea inside ring) %.0f km2 ; lake overlap %.1f km2" % (P.difference(LAND).area * KX * KY, P.intersection(LAK).area * KX * KY))
import pickle; pickle.dump({"ring": ring, "ctrl": CTRL}, open(HERE + r"\scerd230_ring.pkl", "wb"))
blob = [tuple(map(float, l.split(" , "))) for l in open(EXP + r"\epirus0230_1.txt").read().split("\n")[1:] if l.strip()]
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
fig, axs = plt.subplots(1, 2, figsize=(14, 9), gridspec_kw={"width_ratios": [1, 1.1]})
for ax, bx in zip(axs, [(18.4, 20.8, 39.7, 42.7), (19.8, 20.45, 39.75, 40.45)]):
    for g in getattr(LAND, "geoms", [LAND]):
        xs, ys = zip(*g.exterior.coords); ax.fill(xs, ys, color="#e8e4c8"); ax.plot(xs, ys, color="#888866", lw=.5)
    for g in getattr(LAK, "geoms", [LAK]):
        xs, ys = zip(*g.exterior.coords); ax.fill(xs, ys, color="#bcd4f0")
    xs, ys = zip(*(ring + [ring[0]])); ax.fill(xs, ys, color="tab:red", alpha=.55); ax.plot(xs, ys, color="tab:red", lw=.8)
    bx_, by_ = zip(*(blob + [blob[0]])); ax.fill(bx_, by_, color="none", edgecolor="green", lw=1.3)
    for nm, p in (("Rhizon", (18.693, 42.517)), ("Scodra", (19.52, 42.05)),("Bar",(19.10,42.09)),("Budva",(18.84,42.29)), ("Lissus", (19.64, 41.78)), ("Apollonia", (19.47, 40.72)), ("Berat", (19.95, 40.70)), ("Tepelene", (20.02, 40.30)), ("Antigoneia", (20.15, 40.02)), ("Phoenice", (20.06, 39.92)), ("Dyrrhachium", (19.45, 41.32))):
        ax.plot(*p, "ko", ms=3); ax.annotate(nm, p, fontsize=8)
    xs, ys = zip(*CTRL); ax.plot(xs, ys, "k.", ms=2)
    ax.set_xlim(bx[0], bx[1]); ax.set_ylim(bx[2], bx[3]); ax.set_aspect(1 / math.cos(math.radians((bx[2] + bx[3]) / 2))); ax.grid(alpha=.3)
fig.suptitle("DRAFT v1: Army of Scerdilaidas, Rhizon -> Antigoneia (Jerme) -> head over Epirote blob (green); 5,000 men; guess route", fontsize=9)
plt.tight_layout(); plt.savefig(EXP + r"\teuta230_scerd_army_draft.png", dpi=75)
