r"""-232 Rome in Sardinia/Corsica: build the 3 new shapes (5 pieces).  Rings -> rome232_rings.pkl + preview PNG.  Never writes canonical."""
import sys, os, math, pickle
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from rome232_layers import *
from shapely.geometry.polygon import orient
LAND = pickle.load(open(EXP + r"\rome232_land.pkl", "rb"))
LK = lambda lat: 111.32 * math.cos(math.radians(lat))
def tokm(p, lat0): return ((p[0]) * LK(lat0), p[1] * 110.57)
def fromkm(q, lat0): return (q[0] / LK(lat0), q[1] / 110.57)
def smooth(p, k):
    for _ in range(k): p = [p[0]] + [((p[i-1][0] + 2*p[i][0] + p[i+1][0]) / 4, (p[i-1][1] + 2*p[i][1] + p[i+1][1]) / 4) for i in range(1, len(p)-1)] + [p[-1]]
    return p
def dens(w, step=1.0):
    o = [w[0]]
    for a, b in zip(w, w[1:]):
        n = max(1, int(math.dist(a, b) / step)); o += [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(1, n + 1)]
    return o
def centreline(ctrl, lat0, nsm=25, step=1.0, pin=2):
    """control points lon/lat -> smoothed centreline in km (first/last `pin` samples kept straight for chords)"""
    w = dens([tokm(p, lat0) for p in ctrl], step); s = smooth(w, nsm)
    for i in range(pin * 4): s[i] = w[i]; s[-1 - i] = w[-1 - i]       # keep the ends exactly on the control legs
    return s
def snake(ctrl, lat0, w_start, w_end, w_mid=5.8, start_chord=None, end_chord=None, nsm=25, wiggle=0.0, taper=0.25, sample=6):
    """thin snake polygon (lon/lat ring).  Half-width ramps w_start -> w_mid -> w_end over the first/last `taper` of the length.  Chords: ((x,y),(x,y)) exact lon/lat."""
    c = centreline(ctrl, lat0, nsm); cum = [0]
    for a, b in zip(c, c[1:]): cum.append(cum[-1] + math.dist(a, b))
    L = cum[-1]; left, right = [], []
    for i, p in enumerate(c):
        a, b = c[max(i - 1, 0)], c[min(i + 1, len(c) - 1)]; dx, dy = b[0] - a[0], b[1] - a[1]; d = math.hypot(dx, dy) or 1; nx, ny = -dy / d, dx / d
        t = cum[i] / L; w = w_mid
        if t < taper: w = w_start + (w_mid - w_start) * t / taper
        if t > 1 - taper: w = w_end + (w_mid - w_end) * (1 - t) / taper
        off = wiggle * math.sin(math.pi * t) * math.sin(2 * math.pi * cum[i] / 34 + 0.6)
        q = (p[0] + nx * off, p[1] + ny * off); left.append((q[0] + nx * w / 2, q[1] + ny * w / 2)); right.append((q[0] - nx * w / 2, q[1] - ny * w / 2))
    left = [fromkm(q, lat0) for q in left]; right = [fromkm(q, lat0) for q in right]
    def thin(side): return side[::sample][:-1] + [side[-1]] if len(side) > 2 else side
    left, right = thin(left), thin(right)
    if start_chord:                                                                  # chord order: the endpoint nearest `left` first
        a, b = start_chord; a, b = (a, b) if math.dist(a, left[0]) <= math.dist(b, left[0]) else (b, a); left[0], right[0] = a, b
    if end_chord:
        a, b = end_chord; a, b = (a, b) if math.dist(a, left[-1]) <= math.dist(b, left[-1]) else (b, a); left[-1], right[-1] = a, b
    ring = left + right[::-1]
    ring = [(round(x, 4), round(y, 4)) for x, y in ring]
    return ring, L
def report(nm, ring, L, lat0):
    P = Polygon([tokm(q, lat0) for q in ring]); v = P.is_valid
    land = Polygon(ring).buffer(0).intersection(LAND).area * LK(lat0) * 110.57
    print("%-22s %3d pts  %5.0f km (%4.1f d @16.09)  area %5.0f km2  width %4.1f km  valid %s  land overlap %5.1f km2 (%2.0f%%)" % (nm, len(ring), L, L / 16.09, P.area, 2 * P.area / P.length, v, land, 100 * land / P.area))
    return v

rings = {}
# ---- A: army march Caralis -> Olbia, one ring, then split at 40N
HEAD = (9.22, 39.78)
VIA = [HEAD, (9.28, 39.92), (9.33, 40.10), (9.36, 40.28), (9.42, 40.45), (9.47, 40.62), (9.49, 40.78), (9.50, 40.89)]
lat0 = 40.3; pts = smooth(dens([tokm(p, lat0) for p in VIA], 0.5), 40); cum = [0]
for a, b in zip(pts, pts[1:]): cum.append(cum[-1] + math.dist(a, b))
LA = cum[-1]; out = []
for i, p in enumerate(pts):
    a, b = pts[max(i-1, 0)], pts[min(i+1, len(pts)-1)]; dx, dy = b[0]-a[0], b[1]-a[1]; d = math.hypot(dx, dy) or 1
    off = 1.4 * math.sin(math.pi * cum[i] / LA) ** 0.5 * math.sin(2 * math.pi * cum[i] / 34 + 0.6); out.append((p[0] - dy/d*off, p[1] + dx/d*off))
r = [5.0 + 0.3 * math.sin(2 * math.pi * 5 * cum[i] / LA + 1.1) for i in range(len(pts))]; r[0], r[-1] = 4.7, 5.1
G = unary_union([Point(q).buffer(rr, resolution=10) for q, rr in zip(out, r)]); assert G.geom_type == "Polygon"
S = orient(Polygon(G.exterior).simplify(0.45), -1.0)
A_ll = Polygon([fromkm(q, lat0) for q in S.exterior.coords]); print("army march: centreline %.0f km (%.1f d)" % (LA, LA / 16.09))
south = A_ll.intersection(box(8, 38, 11, 40.0)); north = A_ll.intersection(box(8, 40.0, 11, 42))
assert south.geom_type == "Polygon" and north.geom_type == "Polygon", (south.geom_type, north.geom_type)
def chord_pts(g): return sorted({(round(x, 4), round(y, 4)) for x, y in g.exterior.coords if abs(y - 40.0) < 1e-9})
cs, cn = chord_pts(south), chord_pts(north); print("chord south", cs, "chord north", cn)
xl, xr = min(x for x, y in cs + cn), max(x for x, y in cs + cn); CH = ((xl, 40.0), (xr, 40.0))
def with_chord(g, ch):
    pts = [(round(x, 4), round(y, 4)) for x, y in g.exterior.coords][:-1]; keep = [p for p in pts if abs(p[1] - 40.0) > 1e-6]
    i0 = [i for i, p in enumerate(pts) if abs(p[1] - 40.0) < 1e-6]
    # rotate so the ring starts right after the chord, then chord ends come first/last
    k = i0[-1] + 1 if i0 and i0[-1] + 1 < len(pts) and abs(pts[(i0[-1] + 1) % len(pts)][1] - 40.0) > 1e-6 else (i0[0] + 1) % len(pts)
    seq = pts[k:] + pts[:k]; seq = [p for p in seq if abs(p[1] - 40.0) > 1e-6]
    a, b = ch; first, last = (a, b) if math.dist(a, seq[0]) <= math.dist(b, seq[0]) else (b, a)
    last_ = (b, a) if first == a else (a, b)
    return [first] + seq + [last_[0] if False else last]
army_s, army_n = with_chord(south, CH), with_chord(north, CH)
rings["rome0232_1a"] = ("125/005", army_s); rings["rome0232_1b"] = ("130/006", army_n)
# ---- B: fleet east coast chord(40N) -> Olbia
CH_B = ((9.7833, 40.0), (9.8767, 40.0))
ctrlB = [(9.83, 40.0), (9.83, 40.09), (9.97, 40.30), (10.02, 40.48), (10.0, 40.66), (9.97, 40.84), (9.88, 40.95), (9.72, 40.97), (9.60, 40.94), (9.53, 40.925)]
ringB, LB = snake(ctrlB, 40.5, 3.0, 3.0, 5.8, start_chord=CH_B, nsm=18); rings["rome0232_2"] = ("130/006", ringB)
# ---- C: return Aleria -> 12E north pair, and D: pair -> Ostia
CH_C = ((12.0, 41.8866), (12.0, 41.9416))
ctrlC = [(9.4856, 42.0917), (9.58, 42.085), (9.95, 42.045), (10.6, 41.99), (11.3, 41.955), (11.8, 41.925), (11.93, 41.914), (12.0, 41.914)]
ringC, LC = snake(ctrlC, 42.0, 3.5, 6.1, 5.8, end_chord=CH_C, nsm=30, taper=0.15); rings["rome0232_3a"] = ("130/006", ringC)
ctrlD = [(12.0, 41.914), (12.07, 41.905), (12.16, 41.855), (12.23, 41.805), (12.272, 41.77), (12.2877, 41.7549)]
ringD, LD = snake(ctrlD, 41.85, 6.1, 3.0, 5.8, start_chord=CH_C, nsm=12, taper=0.35); rings["rome0232_3b"] = ("130/012", ringD)
for nm, (tl, ring) in rings.items():
    lat0 = sum(q[1] for q in ring) / len(ring); Lk = {"rome0232_2": LB, "rome0232_3a": LC, "rome0232_3b": LD}.get(nm, LA)
    report(nm + " " + tl, ring, Lk, lat0)
pickle.dump(rings, open(HERE + r"\rome232_rings.pkl", "wb"))
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
fig, ax = plt.subplots(figsize=(11, 10))
for g in getattr(LAND, "geoms", [LAND]):
    xs, ys = zip(*g.exterior.coords); ax.fill(xs, ys, color="#e8e4c8", zorder=1); ax.plot(xs, ys, color="#888866", lw=.5, zorder=2)
def fill(r, c, lab=None, a=.7): xs, ys = zip(*(list(r) + [r[0]])); ax.fill(xs, ys, color=c, alpha=a, label=lab, zorder=3)
for tl, k, i in ((("125", "005"), 0, 52), (("130", "006"), 0, 93), (("125", "005"), 0, 11), (("130", "006"), 0, 74), (("130", "012"), 0, 865)): fill(pol_ring(tl, i), "#bbbbbb", None, .6)
fill(army_s, "tab:red", "army 1a (125/005)"); fill(army_n, "tab:orange", "army 1b (130/006)"); fill(ringB, "tab:green", "fleet to Olbia (2)"); fill(ringC, "tab:blue", "Aleria>12E (3a)"); fill(ringD, "tab:purple", "12E>Ostia (3b)")
ax.axhline(40.0, color="k", lw=.5, ls="--"); ax.axvline(12.0, color="k", lw=.5, ls="--")
for nm, p in (("Ostia", (12.29, 41.755)), ("Caralis", (9.11, 39.22)), ("Olbia", (9.50, 40.92)), ("Aleria", (9.51, 42.11))): ax.plot(*p, "ko", ms=4, zorder=5); ax.annotate(nm, p, xytext=(4, 3), textcoords="offset points", zorder=5)
ax.set_xlim(8.2, 12.6); ax.set_ylim(38.9, 42.5); ax.set_aspect(1 / math.cos(math.radians(41))); ax.legend(loc="lower right", fontsize=8); ax.grid(alpha=.3)
plt.tight_layout(); plt.savefig(EXP + r"\rome232_preview.png", dpi=90)
