"""-230 spring: existing illyria0232_1 a/b/c raid shapes + DRAFT v3 leg starts at piece c's tip (Pylos) -> Phoenice (head covers it), PNG only (MAIN exports)."""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from agron232_layers import *
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
KX = 111.32 * math.cos(math.radians(38.5)); KY = 110.57
def ring(n): return [tuple(map(float, l.split(','))) for l in open(r"C:\My stuff\mapper\digin files\illyria0232_1%s.txt" % n).read().split('\n')[1:] if l.strip()]
shapes = {n: Polygon(ring(n)).buffer(0) for n in "abc"}
land = land_at(-230.7)
# DRAFT leg v2: sea-only path (grid Dijkstra around coast+islands, 4 km margin), then ashore to Phoenice
import heapq, numpy as np, shapely
cl_land = land_polys(); W = (18.9, 22.3, 36.5, 40.2); H = 0.01
xs_ = np.arange(W[0], W[1], H); ys_ = np.arange(W[2], W[3], H); GX, GY = np.meshgrid(xs_, ys_)
blocked = shapely.contains_xy(cl_land.buffer(0.04), GX, GY)
def cell(p): return (int(round((p[1]-W[2])/H)), int(round((p[0]-W[0])/H)))
def nearest_free(p):
    c = cell(p)
    for r in range(0, 40):
        for dy in range(-r, r+1):
            for dx in range(-r, r+1):
                y, x = c[0]+dy, c[1]+dx
                if 0 <= y < len(ys_) and 0 <= x < len(xs_) and not blocked[y, x]: return (y, x)
S0 = nearest_free((21.55, 36.80)); G0 = nearest_free((19.93, 39.83)); dist = {S0: 0.0}; prev = {}; pq = [(0.0, S0)]
while pq:
    d, c = heapq.heappop(pq)
    if c == G0: break
    if d > dist.get(c, 1e9): continue
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            if dy == dx == 0: continue
            n = (c[0]+dy, c[1]+dx)
            if not (0 <= n[0] < len(ys_) and 0 <= n[1] < len(xs_)) or blocked[n]: continue
            nd = d + math.hypot(dx*KX/KY if False else dx*0.78, dy)
            if nd < dist.get(n, 1e9): dist[n] = nd; prev[n] = c; heapq.heappush(pq, (nd, n))
path = [G0]
while path[-1] != S0: path.append(prev[path[-1]])
cl = [(xs_[x], ys_[y]) for y, x in path[::-1]]
cl = list(LineString(cl).simplify(0.02).coords)
def chaikin(pts, n=2):
    for _ in range(n): pts = [pts[0]] + [q for a, b in zip(pts, pts[1:]) for q in ((.75*a[0]+.25*b[0], .75*a[1]+.25*b[1]), (.25*a[0]+.75*b[0], .25*a[1]+.75*b[1]))] + [pts[-1]]
    return pts
cl = [(21.75, 36.90)] + chaikin(cl, 2) + [(20.02, 39.88), (20.0588, 39.9134)]   # starts at the tip of red piece c (#1141) at Pylos
leg = unary_union([LineString(cl).buffer(0.035, cap_style=1), Point(20.0588, 39.9134).buffer(0.05)])
over = leg.intersection(cl_land.difference(Point(20.0588, 39.9134).buffer(0.12)).difference(Point(21.75, 36.90).buffer(0.08)))
fig, ax = plt.subplots(figsize=(8.5, 12))
for g in getattr(land, "geoms", [land]):
    xs, ys = zip(*g.exterior.coords); ax.fill(xs, ys, color="#e4e0d4", lw=0); ax.plot(xs, ys, color="#8a8574", lw=.5)
for n, g in shapes.items():
    for gg in getattr(g, "geoms", [g]): xs, ys = zip(*gg.exterior.coords); ax.fill(xs, ys, color="#c0392b", alpha=.45, lw=0); ax.plot(xs, ys, color="#c0392b", lw=.7)
for gg in getattr(leg, "geoms", [leg]): xs, ys = zip(*gg.exterior.coords); ax.fill(xs, ys, color="#1f5fbf", alpha=.45, lw=0); ax.plot(xs, ys, color="#1f5fbf", lw=1)
for nm, p in {"Phoenice": (20.0588, 39.9134), "Pylos": (21.70, 36.91), "Elis (Kyllene)": (21.15, 37.92), "Corcyra": (19.92, 39.62), "Epidamnus": (19.45, 41.32)}.items():
    ax.plot(*p, "ko", ms=4); ax.annotate(nm, p, fontsize=8, xytext=(4, 3), textcoords="offset points")
ax.set_xlim(18.4, 22.4); ax.set_ylim(36.6, 42.7); ax.set_aspect(1 / math.cos(math.radians(39.5))); ax.grid(alpha=.25)
ax.set_title("-230.7/-230.6 spring: red = existing illyria0232_1 a+b+c (rerun, unchanged); blue = DRAFT v3 leg starts at piece c's tip (Pylos) -> Phoenice (head covers it)", fontsize=8)
out = r"C:\My stuff\ClaudeTest\mapper\exports\teuta230_raid_leg_draft.png"; plt.savefig(out, dpi=75, bbox_inches="tight"); print(out)
print("path pts", len(cl)); print("leg area %.0f km2, over land %.0f km2 (%.0f%%)" % (leg.area * KX * KY, over.area * KX * KY, 100 * over.area / leg.area))
