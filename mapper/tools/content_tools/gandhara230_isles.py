r"""Check the 120/70 part of the Gandhara line against river water polygons and their islands (read only)."""
import pickle, re, math
from shapely.geometry import Polygon, LineString, Point
E = r"C:\My stuff\ClaudeTest\mapper\exports"; M = r"C:\My stuff\mapper"
line = pickle.load(open(E + r"\gandhara230_v2.pkl", "rb"))["line"]
start, end = (70.0, 31.7134), (72.13545, 31.18561)
L = [start] + [p for p in line if 70.001 < p[0] < 72.05 and p[1] < 32] + [end]
pat = re.compile(r"^\s*(\d+(?:\.\d+)?)\s*[,\t ]\s*(\d+(?:\.\d+)?)\s*$")
def rings(path):
    out, cur = [], []
    for s in open(path, encoding="latin-1").read().split("\n"):
        m = pat.match(s.strip("\r\x1a "))
        if m and 60 < float(m[1]) < 80 and 25 < float(m[2]) < 40: cur.append((float(m[1]), float(m[2])))
        else:
            if len(cur) > 2: out.append(cur)
            cur = []
    if len(cur) > 2: out.append(cur)
    return out
W = [Polygon(r).buffer(0) for r in rings(M + r"\inwaters\120\IWA070.PRN")]
depth = [sum(1 for j, o in enumerate(W) if i != j and o.area > w.area and o.contains(w.representative_point())) for i, w in enumerate(W)]
water = [w for w, d in zip(W, depth) if d % 2 == 0]; isles = [w for w, d in zip(W, depth) if d % 2]
ln = LineString(L)
km = lambda a, b: math.hypot((a[0] - b[0]) * 95, (a[1] - b[1]) * 111)
print("water rings", len(water), "islands", len(isles), "line points", len(L))
for what, S in (("ISLAND", isles), ("water", water)):
    for w in S:
        if ln.intersects(w):
            x = ln.intersection(w); c = x.centroid
            print("  crosses %s at %.4f, %.4f  length %.2f km" % (what, c.x, c.y, x.length * 100))
near = sorted((ln.distance(w) * 100, w.representative_point().coords[0]) for w in isles)[:5]
print("nearest islands (km):", [(round(d, 2), tuple(round(v, 3) for v in p)) for d, p in near])

# re-route the river crossing: two points bracketing the channel, closest to the original latitude, clear of every island by >= 0.3 km
def ylat(x): return ln.intersection(LineString([(x, 29), (x, 34)])).y
a_x, b_x = 70.70, 70.92
best = None
I = [w for w in isles if w.distance(LineString([(a_x, 31.47), (b_x, 31.47)])) < 0.3]
for i in range(-120, 121):
    for j in range(-120, 121):
        a, b = (a_x, round(ylat(a_x) + i * 0.001, 4)), (b_x, round(ylat(b_x) + j * 0.001, 4))
        s = LineString([a, b])
        if any(s.distance(w) < 0.003 for w in I): continue
        cost = abs(i) + abs(j)
        if best is None or cost < best[0]: best = (cost, a, b)
_, a, b = best
new = [p for p in L if p[0] < a_x - 0.02] + [a, b] + [p for p in L if p[0] > b_x + 0.02]
ln2 = LineString(new)
print("new crossing", a, b, "shift km %.1f / %.1f" % ((a[1] - ylat(a_x)) * 111, (b[1] - ylat(b_x)) * 111))
print("islands cut after:", sum(ln2.intersects(w) for w in isles), "| nearest island km %.2f" % (min(ln2.distance(w) for w in isles) * 100), "| simple", ln2.is_simple)
pickle.dump(new, open(E + r"\gandhara230_line70.pkl", "wb"))
for p in new: print("  %.5f , %.5f" % p)
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
fig, ax = plt.subplots(figsize=(11, 9), dpi=110)
for w, d in zip(W, depth):
    for p in getattr(w, "geoms", [w]): ax.fill(*p.exterior.xy, fc="#e8d8a0" if d % 2 else "#7db3e8", ec="#335577", lw=0.4, zorder=2 if d % 2 else 1)
ax.plot(*zip(*L), "r--", lw=1, label="old line", zorder=3); ax.plot(*zip(*new), c="#0000c0", lw=1.8, label="new line", zorder=4)
ax.set_xlim(70.65, 70.98); ax.set_ylim(31.33, 31.62); ax.set_aspect(1.17); ax.legend(); ax.set_title("Indus crossing: islands tan, water blue")
fig.tight_layout(); fig.savefig(E + r"\gandhara230_indus.png")
