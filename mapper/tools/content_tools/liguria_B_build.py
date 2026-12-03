r"""Liguria branch B shape (-237): Pisa -> Ligurian dot #44 (9.231, 44.6331), tile 130/006 only.
Builds the snake from the A* centreline in liguria_route_B.py (needs $TMPD/ligB_route.pkl from that script), writes the ring to
liguria_B_ring.pkl (next to this file) and a preview PNG. Parameters at the top. Run: py liguria_B_build.py"""
import sys, os, math, pickle
sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper"); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import liguria_route_B as B
import export_polity_polygons as X
from shapely.geometry import Polygon, LineString, Point
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
fw, bw, km = B.fw, B.bw, B.km
HERE = os.path.dirname(os.path.abspath(__file__)); TMPD = B.TMPD
AMP, WL, PH = 2.0, 55.0, 1.3          # lateral meander amplitude (km), wavelength (km), phase
R0, WOB = 5.0, 0.25                   # body radius (km) ~ 10 km wide like branch A (mean 10.6 km), tiny wobble
RNEED = R0 + 1.5 * WOB + 0.8          # the CENTRELINE must stay this far from lakes/coast: the snake SWERVES, the radius is never shrunk (user rule)
RTAIL, RHEAD = 4.7, 5.0               # round tail at Pisa / head centred on the dot (branch A: tail 4.6 km S of Pisa, head 5.1 km N of its dot)
TOL = 0.5                             # simplify tolerance (km) -> few POL points
LAND = B.load_land(); LAK = B.load_lakes()
SEA = LAND.boundary
from shapely.ops import nearest_points
OBST = unary_union([SEA, LAK]) if not LAK.is_empty else SEA
way = pickle.load(open(TMPD + "/ligB_route.pkl", "rb"))["way"]
pts = B.dens(way, 0.5); n = len(pts)
for _ in range(10):      # round the string-pull corners
    pts = [pts[0]] + [((pts[i - 1][0] + 2 * pts[i][0] + pts[i + 1][0]) / 4, (pts[i - 1][1] + 2 * pts[i][1] + pts[i + 1][1]) / 4) for i in range(1, n - 1)] + [pts[-1]]
cum = [0]
for a, b in zip(pts, pts[1:]): cum.append(cum[-1] + km(a, b))
L = cum[-1]; out = []
for i, p in enumerate(pts):
    a = pts[max(i - 1, 0)]; b = pts[min(i + 1, n - 1)]; dx, dy = b[0] - a[0], b[1] - a[1]; d = math.hypot(dx, dy) or 1
    env = math.sin(math.pi * cum[i] / L) ** 0.5
    off = AMP * env * (math.sin(2 * math.pi * cum[i] / WL + PH) + 0.5 * math.sin(2 * math.pi * cum[i] / (WL * 0.37) + PH * 2.1)) / 1.5
    q = (p[0] - dy / d * off, p[1] + dx / d * off)
    out.append(q if Point(q).distance(OBST) >= RNEED else p)
for _ in range(4): out = [out[0]] + [((out[i - 1][0] + 2 * out[i][0] + out[i + 1][0]) / 4, (out[i - 1][1] + 2 * out[i][1] + out[i + 1][1]) / 4) for i in range(1, n - 1)] + [out[-1]]

def swerve(pts, need, iters=400):
    """push centreline points away from lakes/coast until all are >= need km clear, with light smoothing so the swerve is a smooth bend"""
    pts = list(pts)
    for it in range(iters):
        bad = 0
        for i in range(1, len(pts) - 1):
            p_ = Point(pts[i]); d_ = p_.distance(OBST)
            if d_ < need:
                a_, b_ = nearest_points(p_, OBST); vx, vy = p_.x - b_.x, p_.y - b_.y; nr = math.hypot(vx, vy) or 1
                pts[i] = (pts[i][0] + vx / nr * (need - d_) * 1.1, pts[i][1] + vy / nr * (need - d_) * 1.1); bad += 1
        if bad == 0: break
        pts = [pts[0]] + [((pts[i - 1][0] + 2 * pts[i][0] + pts[i + 1][0]) / 4, (pts[i - 1][1] + 2 * pts[i][1] + pts[i + 1][1]) / 4) for i in range(1, len(pts) - 1)] + [pts[-1]]
    worst = min(Point(q).distance(OBST) for q in pts[1:-1]); print("swerve: iterations %d, min centreline clearance %.2f km (need %.2f)" % (it, worst, need)); assert worst >= need - 0.05
    return pts
out = swerve(out, RNEED)
out[0] = fw(B.PISA); out[-1] = fw(B.DOT44)
cum = [0]
for a, b in zip(out, out[1:]): cum.append(cum[-1] + km(a, b))
L = cum[-1]; r = []
for i, q in enumerate(out):
    s = cum[i] / L; base = R0 + WOB * math.sin(2 * math.pi * (4 * s) + PH) + 0.5 * WOB * math.sin(2 * math.pi * (11 * s) + 1.7)
    r.append(base)                    # constant width: NO shrinking next to lakes/coast (the centreline swerves instead)
for _ in range(8): r = [r[0]] + [(r[i - 1] + 2 * r[i] + r[i + 1]) / 4 for i in range(1, n - 1)] + [r[-1]]
for i in range(n):
    ds = cum[i]; de = L - cum[i]
    if ds < 6: f = 1 - ds / 6; r[i] = r[i] * (1 - f) + RTAIL * f
    if de < 6: f = 1 - de / 6; r[i] = r[i] * (1 - f) + RHEAD * f
r[0] = RTAIL; r[-1] = RHEAD
G = unary_union([Point(q).buffer(rr, resolution=10) for q, rr in zip(out, r)]); assert G.geom_type == "Polygon", G.geom_type
S = orient(G.simplify(TOL), -1.0)                      # clockwise like branch A
coords = list(S.exterior.coords)[:-1]
k = min(range(len(coords)), key=lambda i: km(coords[i], (fw(B.PISA)[0] + 1.0, fw(B.PISA)[1] - RTAIL)))
coords = coords[k:] + coords[:k]
ring = [(round(bw(q)[0], 4), round(bw(q)[1], 4)) for q in coords]
P = Polygon([fw(q) for q in ring]).buffer(0)
sea_ov = P.difference(LAND).area; lake_ov = P.intersection(LAK).area if not LAK.is_empty else 0.0
print("centreline %.0f km (%.0f mi, %.1f days at 10 mi/day), polygon %d pts (before simplify %d), valid %s, area %.0f km2, mean width %.1f km" % (L, L / 1.609, L / 16.09, len(ring), len(G.exterior.coords) - 1, P.is_valid, P.area, 2 * P.area / P.length))
print("overlap with sea/outside land %.1f km2 | lakes %.2f km2 | min dist to lakes %.1f km | head centre inside %s | covers dot %s, Pisa %s" % (sea_ov, lake_ov, P.distance(LAK) if not LAK.is_empty else 99, P.contains(Point(fw(B.DOT44))), P.contains(Point(fw(B.DOT44))), P.contains(Point(fw(B.PISA)))))
# measure width every ~10 km perpendicular
ws = []
for i in range(0, n, 20):
    a = out[max(i - 1, 0)]; b = out[min(i + 1, n - 1)]; dx, dy = b[0] - a[0], b[1] - a[1]; d = math.hypot(dx, dy) or 1
    seg = LineString([(out[i][0] + dy / d * 20, out[i][1] - dx / d * 20), (out[i][0] - dy / d * 20, out[i][1] + dx / d * 20)]).intersection(P)
    ws.append(round(seg.length, 1))
print("width samples (km) every ~10 km:", ws)
# overlap with branch A and with common piece heads
T = X.load_tile("130", "006"); polA = None
for e in T["par_entries"]:
    if e["entryIndex"] in (116, 115):
        rg, h = X.build_combined_ring(e["polyRefs"], T["cst_by_index"], T["pol_by_index"]); g = X.ring_to_polygon(rg, [0]).buffer(0)
        gg = Polygon([fw(q) for q in max((g.geoms if hasattr(g, "geoms") else [g]), key=lambda z: z.area).exterior.coords]).buffer(0)
        print("overlap with PAR #%d (%s): %.0f km2" % (e["entryIndex"], "branch A" if e["entryIndex"] == 116 else "common head", P.intersection(gg).area))
pickle.dump({"ring": ring, "centre": [bw(q) for q in out], "r": r}, open(os.path.join(HERE, "liguria_B_ring.pkl"), "wb"))
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
fig, ax = plt.subplots(figsize=(11, 8))
for g in (LAND.geoms if hasattr(LAND, "geoms") else [LAND]):
    xs, ys = zip(*[bw(q) for q in g.exterior.coords]); ax.fill(xs, ys, color="#eeeecc")
if not LAK.is_empty:
    for g in (LAK.geoms if hasattr(LAK, "geoms") else [LAK]):
        xs, ys = zip(*[bw(q) for q in g.exterior.coords]); ax.fill(xs, ys, color="#9ecae1")
for e in T["par_entries"]:
    if e["entryIndex"] in (116, 115):
        rg, h = X.build_combined_ring(e["polyRefs"], T["cst_by_index"], T["pol_by_index"]); xs, ys = zip(*rg); ax.fill(xs, ys, alpha=.25, color="tab:blue" if e["entryIndex"] == 116 else "tab:orange", label="PAR #%d (%s)" % (e["entryIndex"], "branch A -> dot #42" if e["entryIndex"] == 116 else "common piece head"))
xs = [q[0] for q in ring] + [ring[0][0]]; ys = [q[1] for q in ring] + [ring[0][1]]
ax.fill(xs, ys, color="tab:green", alpha=.4); ax.plot(xs, ys, color="tab:green", lw=1, label="branch B -> dot #44 (new, %d pts)" % len(ring)); ax.plot(xs, ys, "g.", ms=3)
for nm, p in (("Pisa", B.PISA), ("dot #44", B.DOT44), ("dot #42", B.DOT42), ("Luna", (10.03, 44.07)), ("Genua", (8.93, 44.41)), ("Pontremoli", (9.88, 44.38)), ("Parma", (10.33, 44.80)), ("Piacenza", (9.69, 45.05))):
    ax.plot(*p, "ko", ms=4); ax.annotate(nm, p, xytext=(3, 3), textcoords="offset points", fontsize=8)
ax.set_xlim(8.7, 10.9); ax.set_ylim(43.55, 45.0); ax.set_aspect(1 / math.cos(math.radians(44))); ax.grid(alpha=.3); ax.legend(loc="lower left", fontsize=8)
plt.tight_layout(); plt.savefig(r"C:\My stuff\ClaudeTest\mapper\exports\liguria_B_preview.png", dpi=95)
