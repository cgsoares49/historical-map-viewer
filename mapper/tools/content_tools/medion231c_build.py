r"""-231 Medeon (c): build 3 shapes + PNGs only (NO PAR/POL/TSV files until the user OKs the PNGs):
   conn  = Illyrian fleet, #326 tile crossing (lon 20.0) -> offshore past Leukos/Taphos -> landing (20.975, 38.665)
   march = Illyrian land snake, landing -> Medion
   siege = Aetolian siege crescent around Medion (dot left clear), open to the W/SW"""
import sys, math, heapq, pickle
sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper\tools\content_tools"); sys.stdout.reconfigure(encoding="utf-8")
import numpy as np
from medion231_shape import *
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from shapely.affinity import rotate
MED = (21.125024, 38.782497); LAND = (20.975, 38.665)
D = np.load(EXP + r"\medion231c_dist.npy"); isl = np.load(EXP + r"\medion231c_island.npy"); step = .005
xs = np.arange(19.95, 21.15, step); ys = np.arange(38.35, 38.95, step); sea = ~isl
ix = lambda x: int(round((x - 19.95) / step)); iy = lambda y: int(round((y - 38.35) / step))
CH = [(20.0, 38.7343), (20.0, 38.5422)]; mid = (20.0, (CH[0][1] + CH[1][1]) / 2)
north = [p for p in g326.exterior.coords if 38.85 < p[1] < 38.95]; nm = (sum(p[0] for p in north) / len(north), sum(p[1] for p in north) / len(north))
hx, hy = (mid[0] - nm[0]) * KX, (mid[1] - nm[1]) * KY; hd = math.hypot(hx, hy); hx, hy = hx / hd, hy / hd
lead = (mid[0] + hx * 12 / KX, mid[1] + hy * 12 / KY); back = (mid[0] - hx * 16 / KX, mid[1] - hy * 16 / KY)
# --- offshore A*: step cost x (1 + 5*((6-d)/6)^2) for d<6 km from the coast; hard no-go below 1.3 km except the last 3 km before the landing
S = (ix(lead[0]), iy(lead[1])); G = (ix(LAND[0]), iy(LAND[1])); assert sea[S] and sea[G], (sea[S], sea[G])
def cost(a, b, w):
    d = D[b]; near_goal = math.hypot((xs[b[0]] - LAND[0]) * KX, (ys[b[1]] - LAND[1]) * KY) < 3.5
    if d < 1.3 and not near_goal: return None
    return w * (1 + 5 * max(0.0, (6 - d) / 6) ** 2)
pq = [(0, S)]; dist = {S: 0}; prev = {}
while pq:
    dd, u = heapq.heappop(pq)
    if u == G: break
    if dd > dist[u]: continue
    for di in (-1, 0, 1):
        for dj in (-1, 0, 1):
            v = (u[0] + di, u[1] + dj)
            if (di or dj) and 0 <= v[0] < len(xs) and 0 <= v[1] < len(ys) and sea[v]:
                c = cost(u, v, math.hypot(di * step * KX, dj * step * KY))
                if c is None: continue
                nd = dd + c
                if nd < dist.get(v, 1e18): dist[v] = nd; prev[v] = u; heapq.heappush(pq, (nd, v))
path = [G]
while path[-1] != S: path.append(prev[path[-1]])
path = [(float(xs[i]), float(ys[j])) for i, j in path[::-1]]
print("route cells %d" % len(path), "min coast dist along route %.1f km" % min(D[ix(x), iy(y)] for x, y in path[:-6]))
tokm = lambda p: (p[0] * KX, p[1] * KY); fromkm = lambda q: (q[0] / KX, q[1] / KY)
def smooth(p, k):
    for _ in range(k): p = [p[0]] + [((p[i-1][0] + 2*p[i][0] + p[i+1][0]) / 4, (p[i-1][1] + 2*p[i][1] + p[i+1][1]) / 4) for i in range(1, len(p)-1)] + [p[-1]]
    return p
def dens(w, st=1.0):
    o = [w[0]]
    for a, b in zip(w, w[1:]):
        n = max(1, int(math.dist(a, b) / st)); o += [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(1, n + 1)]
    return o
def snake(ctrl, ws, wm, we, tap, nsm, samp=5, pin=6):
    w = dens([tokm(p) for p in ctrl]); c = smooth(w, nsm)
    for i in range(pin): c[i] = w[i]; c[-1 - i] = w[-1 - i]
    cum = [0]
    for a, b in zip(c, c[1:]): cum.append(cum[-1] + math.dist(a, b))
    L = cum[-1]; left, right = [], []
    for i, p in enumerate(c):
        a, b = c[max(i - 1, 0)], c[min(i + 1, len(c) - 1)]; dx, dy = b[0] - a[0], b[1] - a[1]; d = math.hypot(dx, dy) or 1; nx, ny = -dy / d, dx / d; t = cum[i] / L; wd = wm
        if t < tap: wd = ws + (wm - ws) * t / tap
        if t > 1 - tap: wd = we + (wm - we) * (1 - t) / tap
        left.append((p[0] + nx * wd / 2, p[1] + ny * wd / 2)); right.append((p[0] - nx * wd / 2, p[1] - ny * wd / 2))
    th = lambda s: s[::samp][:-1] + [s[-1]]
    return [fromkm(q) for q in th(left)] + [fromkm(q) for q in th(right)[::-1]], L
# conn: clip at lon 20.0, snap to the crossing vertices
ring, Lc = snake([back, mid, lead] + [p for p in path[1:-1] if p[0] > 20.20] + [LAND], 7.4, 5.3, 2.5, 0.30, 90, samp=6)
full = Polygon(ring).buffer(0); clip = full.intersection(box(20.0, 38.0, 22.0, 40.0)); assert clip.geom_type == "Polygon", clip.geom_type
pts = list(clip.exterior.coords)[:-1]; edge = [i for i, p in enumerate(pts) if abs(p[0] - 20.0) < 1e-9]; assert len(edge) == 2, edge
for i in edge: pts[i] = CH[0] if pts[i][1] > 38.64 else CH[1]
k = pts.index(CH[1]); nb = [(k + 1) % len(pts), (k - 1) % len(pts)]
for j in nb:
    if pts[j][0] < 20.05 and pts[j][0] > 20.0 + 1e-9: pts.pop(j); break
conn = [(round(x, 4), round(y, 4)) for x, y in pts]
# march: landing -> Medion (gentle S-swerve), overlapping the siege/army head
mx, my = (MED[0] - LAND[0]) * KX, (MED[1] - LAND[1]) * KY; ml = math.hypot(mx, my); px, py = -my / ml, mx / ml
mid1 = (LAND[0] + (MED[0] - LAND[0]) * .35 + px * 1.8 / KX, LAND[1] + (MED[1] - LAND[1]) * .35 + py * 1.8 / KY); mid2 = (LAND[0] + (MED[0] - LAND[0]) * .7 - px * 1.8 / KX, LAND[1] + (MED[1] - LAND[1]) * .7 - py * 1.8 / KY)
end = (MED[0] - (MED[0] - LAND[0]) / ml * 4.2 / KX * 1.0 * (1), MED[1] - (MED[1] - LAND[1]) / ml * 4.2 / KY * 1.0)   # stops ~4 km short of the dot (inside the crescent mouth)
march, Lm = snake([(LAND[0] - 0.004, LAND[1] - 0.002), mid1, mid2, end], 3.0, 5.0, 3.0, 0.2, 40)
march = [(round(x, 4), round(y, 4)) for x, y in march]
# siege crescent: annulus sector around Medion, open to the SW (angle ~ 225 deg), r 3.2..8.5 km, spans +-110 deg about 45 deg (NE)
def km_poly(cx, cy, r, a0, a1, n=40): return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]
cx, cy = tokm(MED); a0, a1 = 45 - 105, 45 + 105
sector = Polygon(km_poly(cx, cy, 6.8, a0, a1) + km_poly(cx, cy, 3.4, a1, a0)[:]).buffer(0)
sector = sector.buffer(-0.7).buffer(0.7)                      # round the horns
siege = [(round(x, 4), round(y, 4)) for x, y in [fromkm(q) for q in list(sector.exterior.coords)[:-1]]][::2]
pickle.dump({"conn": conn, "march": march, "siege": siege, "path": path}, open(EXP + r"\medion231c_rings.pkl", "wb"))
Pk = lambda r: Polygon([tokm(q) for q in r])
for nme, r in (("conn", conn), ("march", march), ("siege", siege)):
    g = Polygon(r); print("%-5s %2d pts  area %4.0f km2  valid %s  land overlap %5.1f km2  covers Medion dot: %s" % (nme, len(r), Pk(r).area, g.is_valid, g.buffer(0).intersection(land).area * KX * KY, g.buffer(0).contains(Point(MED))))
print("conn length %.0f km, march length %.0f km" % (Lc, Lm))
