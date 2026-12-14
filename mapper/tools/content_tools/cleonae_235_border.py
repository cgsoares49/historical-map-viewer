r"""Proposed Argos-Cleonae border (-235): least-cost path along high ground (terrain contours CTR020) from a Phlius-line vertex
(POL 579 #8) to a Corinthia-line vertex (POL 111 #8). Writes coordinates + preview only."""
import sys, math, heapq
sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper")
import export_polity_polygons as X
X.DATA_DIR = r"C:\My stuff\mapper"
import numpy as np, shapely
from shapely.geometry import Polygon, LineString, Point, box
W, E, S, N, C = 22.66, 22.94, 37.72, 37.88, 0.0015
A, B = (22.7092, 37.7875), (22.8969, 37.8121)
VIA = [A, (22.765, 37.774), (22.83, 37.782), B]
CLE = (22.77624, 37.81972)
L = [l.strip() for l in open(r"C:\My stuff\mapper\terrain\125\CTR020.PRN", encoding="latin-1") if l.strip()]
i, polys = 1, []
while i < len(L) and len(polys) < int(L[0]):
    i += 1; el = float(L[i]); i += 1; n = int(float(L[i])); i += 1; pts = []; got = 0
    while got < n:
        t = L[i].replace(",", " ").split(); i += 1; rep = 1
        if t[0].startswith("["): rep = int(t[0][2:-1]); t = t[1:]
        pts += [(float(t[0]), float(t[1]))] * rep; got += rep
    if len(pts) > 2:
        xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
        if max(xs) > W and min(xs) < E and max(ys) > S and min(ys) < N: polys.append((el, Polygon(pts).buffer(0), pts))
nx, ny = int((E - W) / C) + 1, int((N - S) / C) + 1
XX, YY = np.meshgrid(W + np.arange(nx) * C, S + np.arange(ny) * C); Z = np.zeros(XX.size)
for el, P, _ in sorted(polys, key=lambda t: t[0]):
    shapely.prepare(P); Z[shapely.contains_xy(P, XX.ravel(), YY.ravel())] = el
Z = Z.reshape(ny, nx)
for _ in range(3):   # soften the contour steps so the path has a crest to follow
    Z = (Z + np.roll(Z, 1, 0) + np.roll(Z, -1, 0) + np.roll(Z, 1, 1) + np.roll(Z, -1, 1)) / 5
top = np.percentile(Z, 98); COST = 1 + 8 * (np.clip(top - Z, 0, None) / max(top - np.percentile(Z, 5), 1)) ** 1.5
print("contours used %d, elevation range %.0f..%.0f" % (len(polys), Z.min(), Z.max()))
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
full = []
for a, b in zip(VIA, VIA[1:]):
    seg = route(a, b); seg[0], seg[-1] = a, b; full += seg if not full else seg[1:]
# vertices about every 1.2 km along the crest route, with small irregular bends (+-0.4 km, fixed seed) like a hand-drawn border
KX, KY = 111.32 * math.cos(math.radians(37.8)), 110.57
km = LineString([(x * KX, y * KY) for x, y in full]).simplify(0.35)
n = max(2, int(round(km.length / 1.2))); rng = np.random.default_rng(235); line = []
for k in range(n + 1):
    d = km.length * k / n; p = km.interpolate(d); a_, b_ = km.interpolate(max(d - 0.5, 0)), km.interpolate(min(d + 0.5, km.length))
    dx, dy = b_.x - a_.x, b_.y - a_.y; h = math.hypot(dx, dy) or 1
    off = 0 if k in (0, n) else (1 if k % 2 else -1) * rng.uniform(0.1, 0.42)
    line.append(((p.x - dy / h * off) / KX, (p.y + dx / h * off) / KY))
line = [(round(x, 4), round(y, 4)) for x, y in line]; line[0], line[-1] = A, B
assert LineString(line).is_simple
T = X.load_tile("125", "020")
north = [(22.7092, 37.7875), (22.7117, 37.8217), (22.7008, 37.84), (22.7058, 37.8583), (22.7045, 37.8721), (22.7334, 37.871), (22.7614, 37.8741), (22.7893, 37.8721),
         (22.8172, 37.87), (22.8431, 37.8638), (22.869, 37.8535), (22.8855, 37.8338), (22.8969, 37.8121)]
area = Polygon(north + line[::-1][1:-1]).buffer(0)
print("border: %d vertices | Cleonae territory %.0f km2 | Cleonae inside %s, %.1f km from the new line" % (len(line), area.area * 111.32 * 110.57 * math.cos(math.radians(37.8)), area.contains(Point(CLE)), LineString(line).distance(Point(CLE)) * 100))
open(r"C:\My stuff\ClaudeTest\mapper\exports\cleonae235_border.txt", "w", newline="").write("%d\n" % len(line) + "".join("%.4f , %.4f\n" % p for p in line))
for p in line: print("  %.4f , %.4f" % p)
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
fig, ax = plt.subplots(figsize=(12, 9))
ax.imshow(Z, origin="lower", extent=(W, E, S, N), cmap="terrain", vmin=-Z.max() * 0.25, aspect="auto")
for el, _, pts in polys: ax.plot([p[0] for p in pts], [p[1] for p in pts], color="#555555", lw=.25)
ax.plot(*zip(*north), "k-", lw=1.8, label="existing Phlius / Corinthia lines"); ax.plot(*zip(*line), "r.-", lw=2.2, label="proposed Argos-Cleonae line")
for nm, p in (("Cleonae", CLE), ("Mycenae", (22.756, 37.731)), ("Nemea", (22.71, 37.809))): ax.plot(*p, "ko", ms=5); ax.annotate(nm, p, xytext=(4, 3), textcoords="offset points")
ax.set_xlim(W, E); ax.set_ylim(S, N); ax.set_aspect(1 / math.cos(math.radians(37.8))); ax.legend(loc="lower right")
plt.tight_layout(); plt.savefig(r"C:\My stuff\ClaudeTest\mapper\exports\cleonae235_border.png", dpi=100)
