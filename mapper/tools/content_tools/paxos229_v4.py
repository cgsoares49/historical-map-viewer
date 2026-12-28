r"""-229 battle off Paxos v2: land-avoiding routes, allied shared edge from ~20.5,39.0, round heads.  DRAFT PNG; reads canonical."""
import sys, os, math, pickle, heapq
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from agron232_layers import *
import numpy as np
from scipy.ndimage import distance_transform_edt
from matplotlib.path import Path
from shapely.geometry.polygon import orient
LAND = land_at(-229.6)
KX = 111.32 * math.cos(math.radians(39.0)); KY = 110.57
fw = lambda p: ((p[0] - 20.0) * KX, (p[1] - 39.0) * KY); bw = lambda p: (p[0] / KX + 20.0, p[1] / KY + 39.0); km = math.dist
R = 2.7
# ---- land grid ----
H = 0.25; xs = np.arange(fw((19.6, 39))[0], fw((22.0, 39))[0], H); ys = np.arange(fw((20, 38.0))[1], fw((20, 39.8))[1], H)
GX, GY = np.meshgrid(xs, ys); pix = np.c_[GX.ravel(), GY.ravel()]
mask = np.zeros(len(pix), bool)
for g in getattr(LAND, "geoms", [LAND]):
    ring = np.array([fw(q) for q in g.exterior.coords])
    if ring[:,0].max() < xs[0] or ring[:,0].min() > xs[-1] or ring[:,1].max() < ys[0] or ring[:,1].min() > ys[-1]: continue
    mask |= Path(ring).contains_points(pix)
mask = mask.reshape(GX.shape); DIST = distance_transform_edt(~mask) * H
ij = lambda p: (int(round((p[1] - ys[0]) / H)), int(round((p[0] - xs[0]) / H)))
def path(a, b, clear):
    s, t = ij(fw(a)), ij(fw(b)); best = {s: 0}; prev = {}; q = [(0, s)]
    while q:
        d, u = heapq.heappop(q)
        if u == t: break
        if d > best[u]: continue
        for di, dj in ((1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1),(2,1),(1,2),(-2,1),(-1,2),(2,-1),(1,-2),(-2,-1),(-1,-2)):
            v = (u[0]+di, u[1]+dj)
            if not (0 <= v[0] < len(ys) and 0 <= v[1] < len(xs)): continue
            short = max(0, clear - DIST[v]) / clear
            w = math.hypot(di, dj) * H * (1 + 60 * short * short + (200 if mask[v] else 0))
            if d + w < best.get(v, 1e18): best[v] = d + w; prev[v] = u; heapq.heappush(q, (d + w, v))
    out = [t]
    while out[-1] != s: out.append(prev[out[-1]])
    return [(xs[j], ys[i]) for i, j in out[::-1]]
def dens(w, step=0.5):
    o = [w[0]]
    for a, b in zip(w, w[1:]):
        n = max(1, int(km(a, b) / step)); o += [(a[0] + (b[0]-a[0])*k/n, a[1] + (b[1]-a[1])*k/n) for k in range(1, n+1)]
    return o
def smooth(p, k):
    for _ in range(k): p = [p[0]] + [((p[i-1][0]+2*p[i][0]+p[i+1][0])/4, (p[i-1][1]+2*p[i][1]+p[i+1][1])/4) for i in range(1, len(p)-1)] + [p[-1]]
    return p
def route(pts, clear, k=60):
    w = []
    for a, b in zip(pts, pts[1:]): w += path(a, b, clear)[1 if w else 0:]
    return smooth(dens(w), k)
J, BATTLE = (20.23, 39.352), (20.112, 39.272)
spine = route([J, BATTLE], 2*R - 0.8, 60)
ls = LineString(spine); ls = LineString([ls.interpolate(d) for d in np.linspace(0, ls.length - R, 200)]); spine = list(ls.simplify(0.25).coords)
def normal(i):
    a, b = spine[max(i-1, 0)], spine[min(i+1, len(spine)-1)]; dx, dy = b[0]-a[0], b[1]-a[1]; d = math.hypot(dx, dy); return (-dy/d, dx/d)   # left of travel
side = lambda s, off: [(p[0] + s*off*normal(i)[0], p[1] + s*off*normal(i)[1]) for i, p in enumerate(spine)]
def band(s):   # everything on side s of the shared edge, out to 3R, run on past both ends
    ext = lambda l: [(2*l[0][0]-l[1][0]*1, 2*l[0][1]-l[1][1])] + l + [(2*l[-1][0]-l[-2][0], 2*l[-1][1]-l[-2][1])]
    return Polygon(ext(spine) + ext(side(s, 3*R))[::-1]).buffer(0)
left, right = side(1, R), side(-1, R)      # heading W: left = S (Acarnanians), right = N (Illyrians)
W = lambda p: bw(p)
pa = route([(21.70, 38.262), (21.20, 38.25), (20.82, 38.42), (20.50, 38.62), (20.38, 38.92), (20.12, 39.08), (20.04, 39.18), (20.10, 39.27)], R + 0.5, 50)   # Achaeans, west of Paxos
pc = route([(20.8435, 38.921), (20.755, 38.945), (20.66, 39.00), (20.45, 39.12), W(left[0])], R + 0.3, 12) + left[1:]
pc = smooth(dens(pc), 60)
pi = route([(19.97, 39.60), (20.10, 39.47), W(right[0])], R + 0.4, 30) + right[1:]
pi = smooth(dens(pi), 160)
def buf(pts, r):
    pts = smooth(dens(pts), 12)
    cum = [0]
    for a, b in zip(pts, pts[1:]): cum.append(cum[-1] + km(a, b))
    L = cum[-1]; rs = [r if c > 6 else 1.8 + (r - 1.8)*c/6 for c in cum]
    G = unary_union([Point(q).buffer(x, resolution=10) for q, x in zip(pts, rs)]); return Polygon(G.exterior).simplify(0.08), L
E, P0 = spine[-1], spine[-2]; d = math.dist(E, P0); u = ((E[0]-P0[0])/d, (E[1]-P0[1])/d); n = (-u[1], u[0])
tip = (E[0] + 2*R*u[0], E[1] + 2*R*u[1])
def half(s):   # one quarter of the combined rounded head plus its half of the shared strip
    arc = [(E[0] + 2*R*(math.cos(t)*u[0] + s*math.sin(t)*n[0]), E[1] + 2*R*(math.cos(t)*u[1] + s*math.sin(t)*n[1])) for t in np.linspace(0, math.pi/2, 19)]
    outer = side(s, 2*R)[:-1]
    return Polygon(spine + arc + outer[::-1])
A, La = buf(pa, R + 0.4)
C, Lc = buf(pc, R + 0.12); I, Li = buf(pi, R + 0.12)
C = C.difference(band(-1)).union(half(1)); I = I.difference(band(1)).union(half(-1))

rings, polys = {}, {}
for nm, g, L in (("Achaean", A, La), ("Acarnanian", C, Lc), ("Illyrian", I, Li)):
    if g.geom_type != "Polygon":
        print(nm, "extra bits km2", sorted(round(x.area, 2) for x in g.geoms)[:-1]); g = max(g.geoms, key=lambda x: x.area)
    P = orient(Polygon([(round(x, 4), round(y, 4)) for x, y in [bw(q) for q in g.exterior.coords][:-1]]), -1.0); assert P.is_valid
    polys[nm] = P; rings[nm] = list(P.exterior.coords)[:-1]
    print("%s: %.0f km, %d pts, land overlap %.1f%%" % (nm, L, len(rings[nm]), 100*P.intersection(LAND).area/P.area))
print("shared vertices", len(set(rings["Illyrian"]) & set(rings["Acarnanian"])))
pickle.dump({"rings": rings, "battle": BATTLE}, open(EXP + r"\paxos229_v4.pkl", "wb"))
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
fig, axs = plt.subplots(1, 3, figsize=(18, 7), gridspec_kw={"width_ratios": [1.45, 1, 1]})
COL = {"Achaean": "tab:orange", "Acarnanian": "tab:green", "Illyrian": "tab:blue"}
for ax, bx, ttl in zip(axs, [(19.6, 21.9, 38.0, 39.75), (19.8, 20.6, 39.0, 39.66), (19.8, 20.6, 39.0, 39.66)], ["all", "1st: Achaeans arrive", "2nd: Illyrians + Acarnanians, battle"]):
    for g in getattr(LAND, "geoms", [LAND]):
        x, y = zip(*g.exterior.coords); ax.fill(x, y, color="#e8e4c8"); ax.plot(x, y, color="#888866", lw=.5)
    for k in ("Achaean", "Acarnanian", "Illyrian"):
        if ttl.startswith("1st") and k != "Achaean": continue
        x, y = zip(*polys[k].exterior.coords); ax.fill(x, y, color=COL[k], alpha=.8 if k == "Illyrian" else .65, label=k); ax.plot(x, y, color="k", lw=.5)
    if not ttl.startswith("1st"): ax.plot(*BATTLE, "rx", ms=11, mew=2.5)
    for nm, p in (("Patrae", (21.73, 38.25)), ("Anactorium", (20.8435, 38.921)), ("Leucas", (20.71, 38.83)), ("Paxos", (20.17, 39.195)), ("Corcyra", (19.92, 39.62))):
        if bx[0] < p[0] < bx[1] and bx[2] < p[1] < bx[3]: ax.plot(*p, "ko", ms=3); ax.annotate(nm, p, fontsize=8)
    ax.set_xlim(bx[0], bx[1]); ax.set_ylim(bx[2], bx[3]); ax.set_aspect(1 / math.cos(math.radians(39))); ax.set_title(ttl, fontsize=10)
axs[0].legend(loc="lower left", fontsize=9)
plt.tight_layout(); plt.savefig(EXP + r"\paxos229_v4.png", dpi=90)
