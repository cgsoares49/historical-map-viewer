r"""-231 Medeon relief: connector snake ring from the A* path.  Draft only."""
import sys, math, pickle
sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper\tools\content_tools")
from medion231_shape import *
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
path = pickle.load(open(EXP + r"\medion231_path.pkl", "rb"))
tokm = lambda p: (p[0] * KX, p[1] * KY); fromkm = lambda q: (q[0] / KX, q[1] / KY)
def smooth(p, k):
    for _ in range(k): p = [p[0]] + [((p[i-1][0] + 2*p[i][0] + p[i+1][0]) / 4, (p[i-1][1] + 2*p[i][1] + p[i+1][1]) / 4) for i in range(1, len(p)-1)] + [p[-1]]
    return p
def dens(w, step=1.0):
    o = [w[0]]
    for a, b in zip(w, w[1:]):
        n = max(1, int(math.dist(a, b) / step)); o += [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(1, n + 1)]
    return o
# start EXACTLY on #326's tile-crossing chord at lon 20.0 (same two vertices), first leg along #326's own heading, then the A* path
CH = [(20.0, 38.7343), (20.0, 38.5422)]; mid = ((CH[0][0] + CH[1][0]) / 2, (CH[0][1] + CH[1][1]) / 2)
north = [p for p in g326.exterior.coords if 38.85 < p[1] < 38.95]; nmid = (sum(p[0] for p in north) / len(north), sum(p[1] for p in north) / len(north))
hx, hy = (mid[0] - nmid[0]) * KX, (mid[1] - nmid[1]) * KY; hd = math.hypot(hx, hy); hx, hy = hx / hd, hy / hd
print("#326 heading at the chord (unit km): %.3f, %.3f" % (hx, hy))
lead = (mid[0] + hx * 12 / KX, mid[1] + hy * 12 / KY)
back = (mid[0] - hx * 16 / KX, mid[1] - hy * 16 / KY)
ctrl = [back, mid, lead] + [p for p in path[1:-1] if p[0] > 20.30] + [(20.855, 38.765)]
w = dens([tokm(p) for p in ctrl], 1.0); c = smooth(w, 90)
for i in range(6): c[i] = w[i]; c[-1 - i] = w[-1 - i]
cum = [0]
for a, b in zip(c, c[1:]): cum.append(cum[-1] + math.dist(a, b))
L = cum[-1]; left, right = [], []; WS, WM, WE, TAP = 7.4, 5.3, 2.5, 0.30
for i, p in enumerate(c):
    a, b = c[max(i - 1, 0)], c[min(i + 1, len(c) - 1)]; dx, dy = b[0] - a[0], b[1] - a[1]; d = math.hypot(dx, dy) or 1; nx, ny = -dy / d, dx / d
    t = cum[i] / L; wd = WM
    if t < TAP: wd = WS + (WM - WS) * t / TAP
    if t > 1 - TAP: wd = WE + (WM - WE) * (1 - t) / TAP
    left.append((p[0] + nx * wd / 2, p[1] + ny * wd / 2)); right.append((p[0] - nx * wd / 2, p[1] - ny * wd / 2))
thin = lambda s, k=5: s[::k][:-1] + [s[-1]]
ring = [fromkm(q) for q in thin(left)] + [fromkm(q) for q in thin(right)[::-1]]
full = Polygon(ring).buffer(0)
clip = full.intersection(box(20.0, 38.0, 22.0, 40.0)); assert clip.geom_type == "Polygon", clip.geom_type
pts = list(clip.exterior.coords)[:-1]; edge = [i for i, p in enumerate(pts) if abs(p[0] - 20.0) < 1e-9]; print("vertices on lon 20.0:", [(round(pts[i][0], 4), round(pts[i][1], 4)) for i in edge])
assert len(edge) == 2
for i in edge: pts[i] = CH[0] if pts[i][1] > 38.64 else CH[1]
if Polygon(pts).exterior.is_ccw is False: pass
ring = pts
ring = [(round(x, 4), round(y, 4)) for x, y in ring]
print("min lon %.4f" % min(p[0] for p in ring), "| n", len(ring))
poly = Polygon(ring); print("connector: %d pts, %.0f km, area %.0f km2, valid %s" % (len(ring), L, Polygon([tokm(q) for q in ring]).area, poly.is_valid))
print("land overlap %.1f km2" % (poly.buffer(0).intersection(land).area * KX * KY), "| overlap with #326 %.0f km2" % (poly.buffer(0).intersection(g326).area * KX * KY))
pass
print("overlap with #326 %.1f km2" % (poly.buffer(0).intersection(g326).area * KX * KY))
pickle.dump(ring, open(EXP + r"\medion231_ring.pkl", "wb"))
fig, ax = plt.subplots(figsize=(10, 7))
for cc in list(T15["cst_by_index"].values()) + list(T20["cst_by_index"].values()):
    xs = [q[0] for q in cc["points"]]; ys = [q[1] for q in cc["points"]]; ax.plot(xs, ys, color="#777", lw=.6)
xs, ys = zip(*g326.exterior.coords); ax.fill(xs, ys, color="tab:blue", alpha=.35); ax.plot(xs, ys, color="tab:blue", lw=.7)
xs, ys = zip(*(ring + [ring[0]])); ax.fill(xs, ys, color="tab:cyan", alpha=.55); ax.plot(xs, ys, color="navy", lw=.8)
g1125 = ent(T20, 1125); xs, ys = zip(*g1125.exterior.coords); ax.fill(xs, ys, color="tab:red", alpha=.45); ax.plot(xs, ys, color="darkred", lw=.8)
ax.plot([21.125], [38.7825], "k*", ms=14); ax.annotate("Medion (battle here)", (21.14, 38.80), fontsize=9)
ax.set_xlim(19.6, 21.9); ax.set_ylim(38.25, 39.2); ax.set_aspect(1 / math.cos(math.radians(38.7))); ax.grid(alpha=.3)
ax.set_title("-231 Medeon: Illyrian fleet (blue #326 + new cyan connector), Aetolian army #1125 (red)")
plt.tight_layout(); plt.savefig(EXP + r"\medion231_preview.png", dpi=80)
ax.set_xlim(19.8, 20.5); ax.set_ylim(38.4, 38.9); ax.set_title("junction at lon 20.0 (tile line): #326 (blue) -> connector (cyan)")
plt.savefig(EXP + r"\medion231_junction.png", dpi=80)
