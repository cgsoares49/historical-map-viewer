r"""Boii raid on Ariminum (-237.6..-237.4): Boii dot #40 (11.1862, 43.9791) -> head STOPPING SHORT of Ariminum (user: does not like the head covering Ariminum).
Tail in 130/006, head in 130/012, split at lon 12.0 (exact-lon chord vertices shared by both pieces). Swerve (centreline clearance = body radius + margin), never pinch.
Run: py boii_raid_237.py [gap_km=8.5]   -> boii_raid_rings.pkl (next to this file) + exports/boii_raid_237_preview.png"""
import sys, os, math, heapq, pickle
sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper"); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import export_polity_polygons as X
X.DATA_DIR = r"C:\My stuff\mapper"
import numpy as np, shapely
from shapely.geometry import Polygon, LineString, Point, box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union, nearest_points
from iwa_lib import parse_iwa
HERE = os.path.dirname(os.path.abspath(__file__))
GAP = float(sys.argv[1]) if len(sys.argv) > 1 else 11.0          # head CENTRE this far (km along the path) before Ariminum; head radius 5 -> edge gap = GAP-5
LAT0 = 44.0; KX = 111.32 * math.cos(math.radians(LAT0)); KY = 110.57
fw = lambda p: ((p[0] - 10.8) * KX, (p[1] - 43.4) * KY); bw = lambda p: (p[0] / KX + 10.8, p[1] / KY + 43.4)
km = math.dist
DOT40 = (11.1862, 43.9791); ARIM = (12.5632, 44.0590); XB = fw((12.0, 44.0))[0]
BB = (10.8, 43.5, 13.0, 44.7)
R0, WOB, RTAIL, RHEAD, AMP, WL, PH, TOL = 5.0, 0.25, 4.7, 5.0, 2.0, 45.0, 0.7, 0.5
RNEED = R0 + 1.5 * WOB + 0.8; CLR = 6.5

def load_land():
    land = []
    for lo, la in (("006", "130"), ("012", "130")):
        T = X.load_tile(la, lo)
        for e in T["par_entries"]:
            if e["areaType"] != 1 or not e["polyRefs"]: continue
            if not any(d["name"] == "UNKNOWN" and d["from"] <= -9000 for d in e["dateRanges"]): continue
            try:
                ring, has = X.build_combined_ring(e["polyRefs"], T["cst_by_index"], T["pol_by_index"])
                if not has or len(ring) < 4: continue
                P = X.ring_to_polygon(ring, [0]).buffer(0)
            except Exception: continue
            b = P.bounds
            if b[2] < BB[0] or b[0] > BB[2] or b[3] < BB[1] or b[1] > BB[3]: continue
            for g in (P.geoms if hasattr(P, "geoms") else [P]): land.append(Polygon([fw(q) for q in g.exterior.coords]).buffer(0))
    return unary_union(land)
def load_lakes():
    out = []
    for f in ("IWA006.PRN", "IWA012.PRN"):
        for rings in parse_iwa(r"C:\My stuff\mapper\inwaters\130\%s" % f):
            if len(rings[0]["pts"]) < 3: continue
            p = Polygon(rings[0]["pts"]).buffer(0); b = p.bounds
            if b[2] > BB[0] and b[0] < BB[2] and b[3] > BB[1] and b[1] < BB[3]: out.append(Polygon([fw(q) for q in p.exterior.coords]).buffer(0))
    return unary_union(out) if out else Polygon()
def astar(a, b, ok, cell=1.5):
    x0, y0 = fw((BB[0], BB[1])); x1, y1 = fw((BB[2], BB[3])); nx = int((x1 - x0) / cell) + 1; ny = int((y1 - y0) / cell) + 1
    XX, YY = np.meshgrid(x0 + np.arange(nx) * cell, y0 + np.arange(ny) * cell)
    free = shapely.contains_xy(ok, XX.ravel(), YY.ravel()).reshape(ny, nx)
    cl = lambda p: (int(round((p[0] - x0) / cell)), int(round((p[1] - y0) / cell)))
    s, g = cl(a), cl(b); free[s[1], s[0]] = True; free[g[1], g[0]] = True
    q = [(0, s)]; came = {}; cost = {s: 0}
    nb = [(1, 0, 1), (-1, 0, 1), (0, 1, 1), (0, -1, 1), (1, 1, 1.4142), (1, -1, 1.4142), (-1, 1, 1.4142), (-1, -1, 1.4142)]
    while q:
        _, u = heapq.heappop(q)
        if u == g: break
        for dx, dy, w in nb:
            v = (u[0] + dx, u[1] + dy)
            if not (0 <= v[0] < nx and 0 <= v[1] < ny) or not free[v[1], v[0]]: continue
            c = cost[u] + w
            if c < cost.get(v, 1e18): cost[v] = c; came[v] = u; heapq.heappush(q, (c + math.hypot(v[0] - g[0], v[1] - g[1]), v))
    if g not in came and s != g: raise SystemExit("no route")
    path = [g]
    while path[-1] != s: path.append(came[path[-1]])
    pts = [(x0 + c[0] * cell, y0 + c[1] * cell) for c in path[::-1]]; pts[0] = a; pts[-1] = b
    out = [pts[0]]; i = 0; okb = ok.buffer(0.01)
    while i < len(pts) - 1:
        j = len(pts) - 1
        while j > i + 1 and not okb.contains(LineString([pts[i], pts[j]])): j -= 1
        out.append(pts[j]); i = j
    return out
def dens(w, step=0.5):
    o = [w[0]]
    for a, b in zip(w, w[1:]):
        d = km(a, b); n = max(1, int(d / step))
        for k in range(1, n + 1): o.append((a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n))
    return o
def smooth(pts, k):
    for _ in range(k): pts = [pts[0]] + [((pts[i - 1][0] + 2 * pts[i][0] + pts[i + 1][0]) / 4, (pts[i - 1][1] + 2 * pts[i][1] + pts[i + 1][1]) / 4) for i in range(1, len(pts) - 1)] + [pts[-1]]
    return pts

LAND = load_land(); LAK = load_lakes(); SEA = LAND.boundary
OBST = unary_union([SEA, LAK]) if not LAK.is_empty else SEA
ok = LAND.buffer(-CLR).difference(LAK.buffer(RNEED)); shapely.prepare(ok)
VIA = (float(sys.argv[2]), float(sys.argv[3])) if len(sys.argv) > 3 else (12.30, 44.13)   # direction the Boii come from: Romagna foothills NW of the Rubicon, not over the Apennines
A_ = fw(ARIM); vv = fw(VIA); ux, uy = vv[0] - A_[0], vv[1] - A_[1]; un = math.hypot(ux, uy); ux, uy = ux / un, uy / un
goal = None
for dist in np.arange(GAP, 30, 0.5):      # head centre on the ray Ariminum->VIA at >= GAP km, and inside the allowed mask (>= body radius + margin from lakes, >= 6.5 km from the coast)
    g_ = (A_[0] + ux * dist, A_[1] + uy * dist)
    if ok.contains(Point(g_)): goal = g_; break
assert goal, "no head position"
via_pt = (A_[0] + ux * max(dist + 8.0, 22.0), A_[1] + uy * max(dist + 8.0, 22.0))
via_pt = nearest_points(ok, Point(via_pt))[0]; via_pt = (via_pt.x, via_pt.y)
print("head centre on the Ariminum->VIA ray at %.1f km from the town (head edge gap %.1f km)" % (km(goal, A_), km(goal, A_) - RHEAD))
way = astar(fw(DOT40), via_pt, ok) + astar(via_pt, goal, ok)[1:]; line = dens(way)
cum = [0]
for a, b in zip(line, line[1:]): cum.append(cum[-1] + km(a, b))
# head centre already fixed at 'goal' (path ends there)
iend = len(line) - 1
while iend > 0 and (km(line[iend], A_) < GAP or Point(line[iend]).distance(OBST) < RNEED): iend -= 1
line = line[:iend + 1]; n = len(line)
pts = smooth(line, 10); cum = [0]
for a, b in zip(pts, pts[1:]): cum.append(cum[-1] + km(a, b))
L = cum[-1]; out = []
for i, p in enumerate(pts):
    a = pts[max(i - 1, 0)]; b = pts[min(i + 1, n - 1)]; dx, dy = b[0] - a[0], b[1] - a[1]; d = math.hypot(dx, dy) or 1
    env = math.sin(math.pi * cum[i] / L) ** 0.5
    off = AMP * env * (math.sin(2 * math.pi * cum[i] / WL + PH) + 0.5 * math.sin(2 * math.pi * cum[i] / (WL * 0.37) + PH * 2.1)) / 1.5
    q = (p[0] - dy / d * off, p[1] + dx / d * off)
    out.append(q if Point(q).distance(OBST) >= RNEED else p)
out = smooth(out, 4)
def swerve(pts, need, iters=400):
    pts = list(pts)
    for it in range(iters):
        bad = 0
        for i in range(1, len(pts) - 1):
            p_ = Point(pts[i]); d_ = p_.distance(OBST)
            if d_ < need:
                a_, b_ = nearest_points(p_, OBST); vx, vy = p_.x - b_.x, p_.y - b_.y; nr = math.hypot(vx, vy) or 1
                pts[i] = (pts[i][0] + vx / nr * (need - d_) * 1.1, pts[i][1] + vy / nr * (need - d_) * 1.1); bad += 1
        if bad == 0: break
        pts = smooth(pts, 1)
    worst = min(Point(q).distance(OBST) for q in pts[1:-1]); print("swerve: iterations %d, min centreline clearance %.2f km (need %.2f)" % (it, worst, need)); assert worst >= need - 0.05
    return pts
out = swerve(out, RNEED); out[0] = fw(DOT40)
cum = [0]
for a, b in zip(out, out[1:]): cum.append(cum[-1] + km(a, b))
L = cum[-1]; r = []
for i in range(n):
    s = cum[i] / L; r.append(R0 + WOB * math.sin(2 * math.pi * (3 * s) + PH) + 0.5 * WOB * math.sin(2 * math.pi * (9 * s) + 1.7))   # constant width: no shrinking
for _ in range(8): r = [r[0]] + [(r[i - 1] + 2 * r[i] + r[i + 1]) / 4 for i in range(1, n - 1)] + [r[-1]]
for i in range(n):
    ds = cum[i]; de = L - cum[i]
    if ds < 6: f = 1 - ds / 6; r[i] = r[i] * (1 - f) + RTAIL * f
    if de < 6: f = 1 - de / 6; r[i] = r[i] * (1 - f) + RHEAD * f
r[0] = RTAIL; r[-1] = RHEAD
G = unary_union([Point(q).buffer(rr, resolution=10) for q, rr in zip(out, r)]); assert G.geom_type == "Polygon", G.geom_type
head_c = out[-1]
print("centreline %.0f km (%.1f days at 16.09 km/d); head centre %.1f km from Ariminum; head edge to Ariminum %.1f km; polygon covers Ariminum: %s; area %.0f km2" % (L, L / 16.09, km(head_c, A_), G.distance(Point(A_)), G.contains(Point(A_)), G.area))
# ---- split at lon 12.0 ----
Wp = G.intersection(box(-1e5, -1e5, XB, 1e5)); Ep = G.intersection(box(XB, -1e5, 1e5, 1e5)); assert Wp.geom_type == "Polygon" and Ep.geom_type == "Polygon", (Wp.geom_type, Ep.geom_type)
def arc_ring(g, tol):
    coords = list(g.exterior.coords)[:-1]; m = len(coords)
    on = [i for i, q in enumerate(coords) if abs(q[0] - XB) < 1e-6]; k = next(k for k in range(m) if k in on and (k + 1) % m in on)
    arc = coords[(k + 1) % m:] + coords[:k + 1] if (k + 1) % m != 0 else coords[:]
    return [bw(q) for q in LineString(arc).simplify(tol).coords]
Wr = arc_ring(Wp, TOL); Er = arc_ring(Ep, TOL)
for ring in (Wr, Er):
    ends = sorted([ring[0], ring[-1]], key=lambda q: q[1]); ring[ring.index(ends[0])] = (12.0, ends[0][1]); ring[ring.index(ends[1])] = (12.0, ends[1][1])
def rot(ring, pt):
    k = min(range(len(ring)), key=lambda i: km(fw(ring[i]), fw(pt))); return ring[k:] + ring[:k]
Wr = rot(Wr, DOT40)
Er = rot(Er, head_c and bw(head_c))
rnd = lambda ring: [(round(x, 4), round(y, 4)) for x, y in ring]
Wr, Er = rnd(Wr), rnd(Er)
cw = sorted(q for q in Wr if q[0] == 12.0); ce = sorted(q for q in Er if q[0] == 12.0); assert cw == ce and len(cw) == 2, (cw, ce)
GW = Polygon([fw(q) for q in Wr]).buffer(0); GE = Polygon([fw(q) for q in Er]).buffer(0)
for nm, g in (("tail W (130/006)", GW), ("head E (130/012)", GE)):
    print("%-17s pts %2d | valid %s | area %5.0f km2 | outside land %.2f km2 | lake overlap %.3f | min dist to lakes %.2f km" % (nm, len(g.exterior.coords) - 1, g.is_valid, g.area, g.difference(LAND).area, g.intersection(LAK).area, g.distance(LAK) if not LAK.is_empty else 99))
TT = unary_union([GW, GE]); print("W+E vs unsplit area diff %.1f km2 (%.2f%%) | chord vertices %s | chord length %.1f km | covers Ariminum %s | head edge to Ariminum %.1f km" % (abs(TT.area - G.area), 100 * abs(TT.area - G.area) / G.area, cw, km(fw(cw[0]), fw(cw[1])), TT.contains(Point(A_)), TT.distance(Point(A_))))
ws = []
for i in range(0, n, 20):
    a = out[max(i - 1, 0)]; b = out[min(i + 1, n - 1)]; dx, dy = b[0] - a[0], b[1] - a[1]; d = math.hypot(dx, dy) or 1
    ws.append(round(LineString([(out[i][0] + dy / d * 20, out[i][1] - dx / d * 20), (out[i][0] - dy / d * 20, out[i][1] + dx / d * 20)]).intersection(TT).length, 1))
print("width samples (km) every ~10 km:", ws)
pickle.dump({"Wr": Wr, "Er": Er, "centre": [bw(q) for q in out], "r": r}, open(os.path.join(HERE, "boii_raid_rings.pkl"), "wb"))
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
T12 = X.load_tile("130", "012"); T6 = X.load_tile("130", "006")
fig, ax = plt.subplots(figsize=(12, 7.5))
for g in (LAND.geoms if hasattr(LAND, "geoms") else [LAND]):
    xs, ys = zip(*[bw(q) for q in g.exterior.coords]); ax.fill(xs, ys, color="#eeeecc")
if not LAK.is_empty:
    for g in (LAK.geoms if hasattr(LAK, "geoms") else [LAK]):
        xs, ys = zip(*[bw(q) for q in g.exterior.coords]); ax.fill(xs, ys, color="#9ecae1")
for T, ents, lab, col in ((T12, (809,), "Ariminum colony territory", "gold"), (T12, (807,), "Boii (130/012 #807)", "tab:blue"), (T6, (99,), "Boii (130/006 #99)", "tab:blue"), (T12, (808,), "Rome (ager Gallicus #808)", "tab:red")):
    for e in T["par_entries"]:
        if e["entryIndex"] in ents and e["areaType"] == 1:
            rg, h = X.build_combined_ring(e["polyRefs"], T["cst_by_index"], T["pol_by_index"]); xs, ys = zip(*rg); ax.fill(xs, ys, alpha=.2, color=col); ax.plot(xs, ys, color=col, lw=.6)
for ring, c, l in ((Wr, "tab:orange", "raid tail (130/006)"), (Er, "tab:purple", "raid head (130/012)")):
    xs = [q[0] for q in ring] + [ring[0][0]]; ys = [q[1] for q in ring] + [ring[0][1]]; ax.fill(xs, ys, color=c, alpha=.4); ax.plot(xs, ys, color=c, lw=1, label=l); ax.plot(xs, ys, ".", color=c, ms=3)
ax.axvline(12.0, color="k", ls="--", lw=.8)
for nm, p in (("dot #40", DOT40), ("Ariminum", ARIM), ("Bononia", (11.3455, 44.4946)), ("Ravenna", (12.2, 44.42)), ("Sarsina", (12.15, 43.92)), ("Rubicon (approx)", (12.41, 44.10))):
    ax.plot(*p, "ko", ms=4); ax.annotate(nm, p, xytext=(3, 3), textcoords="offset points", fontsize=8)
ax.set_xlim(10.9, 13.0); ax.set_ylim(43.7, 44.6); ax.set_aspect(1 / math.cos(math.radians(44.1))); ax.grid(alpha=.3); ax.legend(loc="lower left", fontsize=8)
plt.tight_layout(); plt.savefig(r"C:\My stuff\ClaudeTest\mapper\exports\boii_raid_237_preview.png", dpi=95)
