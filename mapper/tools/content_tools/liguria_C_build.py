r"""Liguria branch C (-235): Pisa -> Luna -> Genua -> Albenga -> western dot #46 (7.65, 44.30), tile 130/006.
Route (A* per leg on land), reuse search over transients in 130/006 + 135/006, snake, ring -> liguria_C_ring.pkl, preview PNG."""
import sys, os, math, pickle
sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper"); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import liguria_route_B as B
import export_polity_polygons as X
from shapely.geometry import Polygon, LineString, Point
from shapely.geometry.polygon import orient
from shapely.ops import unary_union, nearest_points
B.BB = (7.0, 43.4, 11.3, 45.0)
fw, bw, km = B.fw, B.bw, B.km
HERE = os.path.dirname(os.path.abspath(__file__))
PISA, DOT46 = B.PISA, (7.65, 44.30)
VIA = [PISA, (10.08, 44.14), (9.80, 44.20), (9.55, 44.31), (9.30, 44.41), (8.93, 44.48), (8.66, 44.45), (8.43, 44.37),
       (8.30, 44.23), (8.14, 44.11), DOT46]   # just inland of Luna, Sestri, Chiavari, Genua, Savona, Finale, Albenga
AMP, WL, PH = 2.0, 55.0, 0.4
R0, WOB = 5.0, 0.25
RNEED = R0 + 1.5 * WOB + 0.8
RTAIL, RHEAD, TOL = 4.7, 5.0, 0.5
LAND = B.load_land(); ALL_LAK = B.load_lakes()
# waters under 3 km2 are ignored: buffered by the body radius they would force 12 km detours around a pond
LAK = unary_union([g for g in getattr(ALL_LAK, "geoms", [ALL_LAK]) if g.area >= 3.0])
OBST = unary_union([LAND.boundary, LAK]) if not LAK.is_empty else LAND.boundary
def inland(q, need=RNEED + 1.5):
    """push a waypoint away from coast/lakes until it is clear enough for the route search"""
    p = Point(fw(q))
    for _ in range(200):
        ins = LAND.contains(p); d = p.distance(OBST)
        if ins and d >= need: return bw((p.x, p.y))
        _, b = nearest_points(p, OBST); vx, vy = (p.x - b.x, p.y - b.y) if ins else (b.x - p.x, b.y - p.y); nr = math.hypot(vx, vy) or 1
        p = Point(p.x + vx / nr * 0.7, p.y + vy / nr * 0.7)
    raise SystemExit("cannot place waypoint %s" % (q,))
VIA = [VIA[0]] + [inland(q) for q in VIA[1:-1]] + [VIA[-1]]
print("waypoints:", [(round(x, 3), round(y, 3)) for x, y in VIA])
way = []
for a, b in zip(VIA, VIA[1:]):
    w, _ = B.astar_route(a, b, LAND, LAK, RNEED + 0.3, lake_clr=RNEED)
    way += w if not way else w[1:]
print("route vertices:", [tuple(round(v, 2) for v in bw(q)) for q in way])
line = B.dens(way, 0.5); LN = LineString(line)

cand = B.transients("130", "006") + B.transients("135", "006")
res = sorted(((LN.intersection(c[5].buffer(0.5)).length / LN.length, c) for c in cand), key=lambda r: -r[0])
print("reuse search over %d transient shapes:" % len(cand))
for f, c in res[:6]:
    print("  cover %3.0f%% | %s/%s PAR#%d | %s %s" % (100 * f, c[0], c[1], c[2], c[3][-1][2], c[3][-1][:2]))

pts = list(line); n = len(pts)
def smooth(p, k):
    for _ in range(k): p = [p[0]] + [((p[i-1][0] + 2*p[i][0] + p[i+1][0]) / 4, (p[i-1][1] + 2*p[i][1] + p[i+1][1]) / 4) for i in range(1, len(p)-1)] + [p[-1]]
    return p
def cumul(p):
    c = [0]
    for a, b in zip(p, p[1:]): c.append(c[-1] + km(a, b))
    return c
pts = smooth(pts, 10); cum = cumul(pts); L = cum[-1]; out = []
for i, p in enumerate(pts):
    a = pts[max(i-1, 0)]; b = pts[min(i+1, n-1)]; dx, dy = b[0]-a[0], b[1]-a[1]; d = math.hypot(dx, dy) or 1
    env = math.sin(math.pi * cum[i] / L) ** 0.5
    off = AMP * env * (math.sin(2*math.pi*cum[i]/WL + PH) + 0.5*math.sin(2*math.pi*cum[i]/(WL*0.37) + PH*2.1)) / 1.5
    q = (p[0] - dy/d*off, p[1] + dx/d*off)
    out.append(q if Point(q).distance(OBST) >= RNEED else p)
out = smooth(out, 4)
for it in range(400):                 # swerve away from coast/lakes, never shrink the radius
    bad = 0
    for i in range(1, n-1):
        p = Point(out[i]); d = p.distance(OBST) if LAND.contains(p) else -p.distance(OBST)
        if d < RNEED:
            _, b = nearest_points(p, OBST); vx, vy = p.x-b.x, p.y-b.y; nr = math.hypot(vx, vy) or 1; s = 1 if d >= 0 else -1
            out[i] = (out[i][0] + s*vx/nr*(RNEED-d)*1.1 if s > 0 else b.x - vx/nr*RNEED, out[i][1] + s*vy/nr*(RNEED-d)*1.1 if s > 0 else b.y - vy/nr*RNEED); bad += 1
    if not bad: break
    out = smooth(out, 1)
out[0] = fw(PISA); out[-1] = fw(DOT46)
print("min centreline clearance %.2f km (need %.2f), swerve iterations %d" % (min(Point(q).distance(OBST) for q in out[1:-1]), RNEED, it))
cum = cumul(out); L = cum[-1]
r = [R0 + WOB*math.sin(2*math.pi*(7*cum[i]/L) + PH) + 0.5*WOB*math.sin(2*math.pi*(19*cum[i]/L) + 1.7) for i in range(n)]
for _ in range(8): r = [r[0]] + [(r[i-1] + 2*r[i] + r[i+1]) / 4 for i in range(1, n-1)] + [r[-1]]
for i in range(n):
    ds, de = cum[i], L - cum[i]
    if ds < 6: f = 1 - ds/6; r[i] = r[i]*(1-f) + RTAIL*f
    if de < 6: f = 1 - de/6; r[i] = r[i]*(1-f) + RHEAD*f
r[0], r[-1] = RTAIL, RHEAD
G = unary_union([Point(q).buffer(rr, resolution=10) for q, rr in zip(out, r)]); assert G.geom_type == "Polygon", G.geom_type
S = orient(Polygon(G.exterior).simplify(TOL), -1.0)
coords = list(S.exterior.coords)[:-1]
k = min(range(len(coords)), key=lambda i: km(coords[i], (fw(PISA)[0] + 1.0, fw(PISA)[1] - RTAIL)))
coords = coords[k:] + coords[:k]
ring = [(round(bw(q)[0], 4), round(bw(q)[1], 4)) for q in coords]
P = Polygon([fw(q) for q in ring]); assert P.is_valid
ws = []
for i in range(20, n-10, 20):
    a, b = out[i-1], out[i+1]; dx, dy = b[0]-a[0], b[1]-a[1]; d = math.hypot(dx, dy) or 1
    ws.append(LineString([(out[i][0]+dy/d*14, out[i][1]-dx/d*14), (out[i][0]-dy/d*14, out[i][1]+dx/d*14)]).intersection(P).length)
print("centreline %.0f km (%.1f days at 16.09 km/d), %d pts, area %.0f km2, width min/median/max %.1f/%.1f/%.1f km" % (L, L/16.09, len(ring), P.area, min(ws), sorted(ws)[len(ws)//2], max(ws)))
print("sea/outside land %.2f km2 | lakes %.2f km2 | ring lon %.3f..%.3f lat %.3f..%.3f" % (P.difference(LAND).area, P.intersection(LAK).area if not LAK.is_empty else 0,
      min(q[0] for q in ring), max(q[0] for q in ring), min(q[1] for q in ring), max(q[1] for q in ring)))
print("small waters crossed:", [(tuple(round(v, 3) for v in bw((g.centroid.x, g.centroid.y))), round(P.intersection(g).area, 2)) for g in getattr(ALL_LAK, "geoms", [ALL_LAK]) if g.area < 3.0 and P.intersects(g)])
pickle.dump({"ring": ring}, open(os.path.join(HERE, "liguria_C_ring.pkl"), "wb"))

import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
fig, ax = plt.subplots(figsize=(13, 7.5))
for g in getattr(LAND, "geoms", [LAND]):
    xs, ys = zip(*[bw(q) for q in g.exterior.coords]); ax.fill(xs, ys, color="#eeeecc"); ax.plot(xs, ys, color="#999977", lw=.6)
T = X.load_tile("130", "006")
for e in T["par_entries"]:
    if e["entryIndex"] in (115, 116, 119):
        rg, _ = X.build_combined_ring(e["polyRefs"], T["cst_by_index"], T["pol_by_index"]); xs, ys = zip(*rg)
        ax.fill(xs, ys, alpha=.3, label={115: "common piece (rerun)", 116: "route 1 (-238, -236)", 119: "route 2 (-237)"}[e["entryIndex"]])
xs = [q[0] for q in ring] + [ring[0][0]]; ys = [q[1] for q in ring] + [ring[0][1]]
ax.fill(xs, ys, color="tab:red", alpha=.5, label="route 3 (new, -235)"); ax.plot(xs, ys, color="tab:red", lw=.8)
for nm, p in (("Pisa", PISA), ("Luna", (10.03, 44.07)), ("Genua", (8.93, 44.41)), ("Savona", (8.48, 44.31)), ("Albenga", (8.21, 44.05)), ("dot #46", DOT46)):
    ax.plot(*p, "ko", ms=4); ax.annotate(nm, p, xytext=(3, 3), textcoords="offset points", fontsize=9)
ax.set_xlim(7.2, 11.0); ax.set_ylim(43.5, 44.95); ax.set_aspect(1/math.cos(math.radians(44))); ax.grid(alpha=.3); ax.legend(loc="lower left", fontsize=9)
plt.tight_layout(); plt.savefig(r"C:\My stuff\ClaudeTest\mapper\exports\liguria_C_preview.png", dpi=110)
