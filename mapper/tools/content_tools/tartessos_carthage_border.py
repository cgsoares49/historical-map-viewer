r"""Proposed Tartessos / Carthage border (-234): Carthage takes Andalusia (CAH VII.24 pp 786-7: 'Tartessians = Andalusia'; empire 'from the
Guadiana to C. Nao and inland to the Sierra Morena'). West = Guadiana (hand-placed lower course; the river file is fragmentary), north = the
Sierra Morena crest (least-cost path along high ground, contours CTR350/355). Writes coordinates + preview only."""
import sys, math, heapq, re
H = r"C:\My stuff\ClaudeTest\mapper"; sys.path.insert(0, H + r"\tools\content_tools"); sys.path.insert(0, H)
import export_polity_polygons as X; X.DATA_DIR = r"C:\My stuff\mapper"
import numpy as np, shapely
from shapely.geometry import Polygon, LineString, Point, MultiPoint
from shapely.ops import unary_union, nearest_points
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
M = r"C:\My stuff\mapper"; EXP = H + r"\exports"
W, E, S, N, C = -7.85, -3.0, 37.4, 38.9, 0.01
GUAD = [(-7.4615, 37.409), (-7.468, 37.440), (-7.478, 37.480), (-7.510, 37.545), (-7.540, 37.592), (-7.600, 37.625), (-7.660, 37.640)]   # head of the Guadiana inlet (already a gap in the outline) upriver
CREST = [GUAD[-1], (-7.10, 37.93), (-6.62, 37.93), (-6.00, 37.98), (-5.40, 38.06), (-4.85, 38.14), (-4.35, 38.30), (-3.95, 38.34), (-3.50, 38.40), (-3.10, 38.46)]
def contours(tile):
    L = [l.strip() for l in open(M + r"\terrain\125\CTR%s.PRN" % tile, encoding="latin-1") if l.strip()]
    i, out = 1, []
    for _ in range(int(L[0])):
        i += 1; el = float(L[i]); i += 1; n = int(float(L[i])); i += 1; pts = []; got = 0
        while got < n:
            t = L[i].replace(",", " ").split(); i += 1; rep = 1
            if t[0].startswith("["): rep = int(t[0][2:-1]); t = t[1:]
            pts += [(float(t[0]), float(t[1]))] * rep; got += rep
        if len(pts) > 2: out.append((el, pts))
    return out
nx, ny = int((E - W) / C) + 1, int((N - S) / C) + 1
XX, YY = np.meshgrid(W + np.arange(nx) * C, S + np.arange(ny) * C); Z = np.zeros(XX.size)
for el, pts in sorted(contours("350") + contours("355"), key=lambda t: t[0]):
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    if max(xs) < W or min(xs) > E or max(ys) < S or min(ys) > N: continue
    P = Polygon(pts).buffer(0); shapely.prepare(P); Z[shapely.contains_xy(P, XX.ravel(), YY.ravel())] = el
Z = Z.reshape(ny, nx)
for _ in range(3): Z = (Z + np.roll(Z, 1, 0) + np.roll(Z, -1, 0) + np.roll(Z, 1, 1) + np.roll(Z, -1, 1)) / 5
top = np.percentile(Z, 98); HI = 1 + 6 * (np.clip(top - Z, 0, None) / max(top - np.percentile(Z, 5), 1)) ** 1.5
KX, KY = 111.32 * math.cos(math.radians(38.0)), 110.57
guide = LineString([(x * KX, y * KY) for x, y in CREST])
GX = (XX.reshape(ny, nx) * KX); GY = (YY.reshape(ny, nx) * KY)
dist = np.zeros((ny, nx))
for j in range(ny):
    dist[j] = [guide.distance(Point(GX[j, k], GY[j, k])) for k in range(0, nx)]
COST = HI * (1 + (dist / 14.0) ** 2)      # stay near the guide line, prefer high ground
cell = lambda p: (int(round((p[0] - W) / C)), int(round((p[1] - S) / C)))
def route(a, b):
    s, g = cell(a), cell(b); q = [(0, s)]; best = {s: 0}; came = {}
    while q:
        d, u = heapq.heappop(q)
        if u == g: break
        if d > best[u]: continue
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                v = (u[0] + dx, u[1] + dy)
                if v == u or not (0 <= v[0] < nx and 0 <= v[1] < ny): continue
                c = d + math.hypot(dx * 0.79, dy) * (COST[v[1], v[0]] + COST[u[1], u[0]]) / 2
                if c < best.get(v, 1e18): best[v] = c; came[v] = u; heapq.heappush(q, (c, v))
    path = [g]
    while path[-1] != s: path.append(came[path[-1]])
    return [(W + p[0] * C, S + p[1] * C) for p in path[::-1]]
crest = []
for a, b in zip(CREST, CREST[1:]):
    seg = route(a, b); seg[0], seg[-1] = a, b; crest += seg if not crest else seg[1:]
# Tartessos outline (both tiles) to snap the two ends onto it
parts = []
for t in ("350", "355"):
    T = X.load_tile("125", t)
    for e in T["par_entries"]:
        d = [r for r in e["dateRanges"] if r["from"] <= -234.5 <= r["to"]]
        if d and e["polyRefs"] and d[-1]["name"].startswith("Tartessos") and not X.is_transient(e["polyRefs"], T["pol_by_index"]):
            try: rg, _ = X.build_combined_ring(e["polyRefs"], T["cst_by_index"], T["pol_by_index"]); g = X.ring_to_polygon(rg, [0])
            except Exception: continue
            if g is not None: parts += [h.buffer(0) for h in getattr(g, "geoms", [g])]
TART = unary_union(parts).buffer(1e-9); OUT = TART.boundary
sp = nearest_points(Point(GUAD[0]), OUT)[1]; print("start snap: head of the Guadiana inlet", GUAD[0], "-> outline", (round(sp.x, 4), round(sp.y, 4)))
line = LineString(GUAD[:-1] + crest)
ix = line.intersection(OUT); print("crest/outline intersections:", [(round(p.x, 3), round(p.y, 3)) for p in getattr(ix, "geoms", [ix]) if not p.is_empty][:8])
full = [(sp.x, sp.y)] + GUAD[1:-1] + crest
# truncate where the crest leaves the Tartessos polygon in the NE
inside = [TART.contains(Point(p)) for p in full]
last_in = max(i for i, v in enumerate(inside) if v)
a, b = full[last_in], full[min(last_in + 1, len(full) - 1)]
seg = LineString([a, b]); xp = seg.intersection(OUT); 
endp = nearest_points(Point(b), OUT)[1] if xp.is_empty else (xp if xp.geom_type == "Point" else list(xp.geoms)[0])
full = full[:last_in + 1] + [(endp.x, endp.y)]
print("end on outline:", (round(endp.x, 4), round(endp.y, 4)))
# vertices ~ every 4 km, small irregular bends (+-0.5 km, fixed seed) like a hand-drawn border; river part follows the river more closely
km = LineString([(x * KX, y * KY) for x, y in full]).simplify(0.6)
n = max(2, int(round(km.length / 4.0))); rng = np.random.default_rng(234); vs = []
for k in range(n + 1):
    d = km.length * k / n; p = km.interpolate(d); a_, b_ = km.interpolate(max(d - 1.0, 0)), km.interpolate(min(d + 1.0, km.length))
    dx, dy = b_.x - a_.x, b_.y - a_.y; h = math.hypot(dx, dy) or 1
    off = 0 if k in (0, n) else (1 if k % 2 else -1) * rng.uniform(0.15, 0.55)
    vs.append((round((p.x - dy / h * off) / KX, 4), round((p.y + dx / h * off) / KY, 4)))
vs[0] = (round(sp.x, 4), round(sp.y, 4)); vs[-1] = (round(endp.x, 4), round(endp.y, 4))
ln = LineString([(x * KX, y * KY) for x, y in vs])
print("border: %d vertices, %.0f km, mean spacing %.1f km, mean elevation along crest part %.0f" % (len(vs), ln.length, ln.length / (len(vs) - 1), np.mean([Z[int(round((p[1] - S) / C)), int(round((p[0] - W) / C))] for p in crest])))
open(EXP + r"\tartessos_carthage_border.txt", "w", newline="").write("%d\r\n" % len(vs) + "".join("%.4f , %.4f\r\n" % q for q in vs))
fig, ax = plt.subplots(figsize=(14, 7.5))
ax.imshow(Z, extent=(W, E, S, N), origin="lower", cmap="terrain", vmin=0, vmax=1800, alpha=.7, aspect=1 / math.cos(math.radians(38)))
for h in getattr(TART, "geoms", [TART]): ax.plot(*h.exterior.xy, color="darkorange", lw=1)
ax.plot(*zip(*vs), "-", color="red", lw=2); ax.plot(*zip(*vs), "r.", ms=4)
for nm, p in (("Corduba", (-4.779, 37.888)), ("Hispalis", (-5.99, 37.39)), ("Castulo", (-3.63, 38.04)), ("Mértola", (-7.66, 37.64)), ("Pomarão", (-7.537, 37.592)), ("Ayamonte", (-7.40, 37.215))):
    ax.plot(*p, "ko", ms=3); ax.annotate(nm, p, fontsize=8, xytext=(3, 3), textcoords="offset points")
ax.set_xlim(W, E); ax.set_ylim(S, N); ax.set_aspect(1 / math.cos(math.radians(38))); ax.grid(alpha=.25)
plt.tight_layout(); plt.savefig(EXP + r"\tartessos_carthage_border.png", dpi=85)
