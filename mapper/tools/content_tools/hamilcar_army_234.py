# -234 Hamilcar: (1) RERUN of the -236 march Gades -> Corduba (new date range on PAR 125/350 #59 + 125/355 #40), then
#         (2) new army Corduba -> up the Baetis to (guess) Castulo area, single tile 125/355 (new POL 28 / PAR 41). Drafts only (--write to emit).
import sys, os, math
H = r"C:\My stuff\ClaudeTest\mapper"; sys.path.insert(0, H + r"\tools\content_tools"); sys.path.insert(0, H)
import export_polity_polygons as X
from iwa_lib import parse_iwa
from par_pol_range_edit import load, save, locate_par, par_set_ranges
from shapely.geometry import Point, Polygon, box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union, nearest_points
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
M = r"C:\My stuff\mapper"; EXP = H + r"\exports"
RA, RB = -234.7, -234.5   # rerun of the -236 march
A, B = -234.5, -234.3; NAME = "Carthage - Army of Hamilcar Barca"; COL = 64; FN = "carthage0234_1"; TILE = "355"
KY = 111.2; KX = 111.32*math.cos(math.radians(37.9))
fw = lambda p: (p[0]*KX, p[1]*KY); bw = lambda q: (q[0]/KX, q[1]/KY)
CORDUBA = (-4.779, 37.888); END = (-3.70, 38.09)
WAY = [CORDUBA, (-4.60, 37.94), (-4.38, 38.00), (-4.20, 38.02), (-4.05, 38.03), (-3.88, 38.07), END]
pts = [fw(WAY[0])]
for a, b in zip(WAY, WAY[1:]):
    a, b = fw(a), fw(b); n = max(1, int(math.dist(a, b)/0.5))
    pts += [(a[0]+(b[0]-a[0])*i/n, a[1]+(b[1]-a[1])*i/n) for i in range(1, n+1)]
for _ in range(60):
    pts = [pts[0]] + [((pts[i-1][0]+2*pts[i][0]+pts[i+1][0])/4, (pts[i-1][1]+2*pts[i][1]+pts[i+1][1])/4) for i in range(1, len(pts)-1)] + [pts[-1]]
cum = [0]
for a, b in zip(pts, pts[1:]): cum.append(cum[-1]+math.dist(a, b))
L = cum[-1]
out = []
for i, p in enumerate(pts):     # gentle meander
    a, b = pts[max(i-1, 0)], pts[min(i+1, len(pts)-1)]; dx, dy = b[0]-a[0], b[1]-a[1]; d = math.hypot(dx, dy) or 1
    off = 1.2*max(0.0, math.sin(math.pi*cum[i]/L))**0.5*math.sin(2*math.pi*cum[i]/45+0.7)
    out.append((p[0]-dy/d*off, p[1]+dx/d*off))
def obstacles():
    land, lk = [], []
    T = X.load_tile("125", TILE)
    for e in T["par_entries"]:
        if e["areaType"] != 2 and any(d["from"] <= -234.6 < d["to"] for d in e["dateRanges"]):
            rg, _ = X.build_combined_ring(e["polyRefs"], T["cst_by_index"], T["pol_by_index"]); g = X.ring_to_polygon(rg, [0])
            if g is not None: land.append(g.buffer(0))
    for grp in parse_iwa(M + r"\inwaters\125\IWA%s.PRN" % TILE):
        if len(grp[0]["pts"]) > 2: lk.append(Polygon(grp[0]["pts"]).buffer(0))
    to = lambda g: Polygon([fw(q) for q in g.exterior.coords]).buffer(0)
    ld = unary_union([to(h) for g in land for h in getattr(g, "geoms", [g])])
    wl = unary_union([to(h) for g in lk for h in getattr(g, "geoms", [g])])
    frame = box(*fw((-5.3, 37.4)), *fw((-3.2, 38.6)))
    return unary_union([frame.difference(ld).buffer(-0.3).buffer(0.3), wl]), ld, wl
OB, LANDK, LAKEK = obstacles(); NEED = 5.4
for it in range(600):
    bad = 0
    for i in range(1, len(out)-1):
        p = Point(out[i]); d = p.distance(OB); inside = d == 0
        if inside or d < NEED:
            q = nearest_points(p, OB.boundary)[1]; vx, vy = p.x-q.x, p.y-q.y; n = math.hypot(vx, vy) or 1
            step = min(1.0, n+NEED) if inside else min(0.6, NEED-d); sg = -1 if inside else 1
            out[i] = (out[i][0]+sg*vx/n*step, out[i][1]+sg*vy/n*step); bad += 1
    if not bad: break
    out = [out[0]] + [((out[i-1][0]+2*out[i][0]+out[i+1][0])/4, (out[i-1][1]+2*out[i][1]+out[i+1][1])/4) for i in range(1, len(out)-1)] + [out[-1]]
print("swerve passes", it, "still tight", bad)
cum = [0]
for a, b in zip(out, out[1:]): cum.append(cum[-1]+math.dist(a, b))
L = cum[-1]
rad = lambda s: 4.7 + 0.3*s/L + 0.25*math.sin(2*math.pi*3*s/L)
G = unary_union([Point(p).buffer(rad(s), resolution=10) for p, s in zip(out, cum)])
S = orient(G.simplify(0.5), -1.0); assert S.geom_type == "Polygon" and not S.interiors
ring = [tuple(round(v, 4) for v in bw(q)) for q in list(S.exterior.coords)[:-1]]
ring = [q for i, q in enumerate(ring) if q != ring[i-1]]
P = Polygon([fw(q) for q in ring]); assert P.is_valid and min(q[0] for q in ring) > -5.0
km2 = lambda g: g.area
print("centreline %.0f km (%.1f days), pts %d, sea overlap %.0f km2, lake overlap %.1f km2, covers Corduba %s end %s, mean width %.1f km, lon range %.3f..%.3f" % (
    L, L/16.09, len(ring), km2(P.difference(LANDK)), km2(P.intersection(LAKEK)), P.contains(Point(fw(CORDUBA))), P.contains(Point(fw(END))), 2*P.area/P.length, min(q[0] for q in ring), max(q[0] for q in ring)))
fig, ax = plt.subplots(figsize=(10, 7))
T = X.load_tile("125", TILE)
for geom, col in ((unary_union([Polygon([bw(q) for q in h.exterior.coords]) for h in getattr(LANDK, "geoms", [LANDK])]), "#eeeecc"),
                  (unary_union([Polygon([bw(q) for q in h.exterior.coords]) for h in getattr(LAKEK, "geoms", [LAKEK]) if not h.is_empty]), "#9ecae1")):
    for g in getattr(geom, "geoms", [geom]):
        if not g.is_empty: ax.fill(*g.exterior.xy, color=col)
ax.fill(*zip(*ring), color="tab:purple", alpha=.6)
for nm, p in (("Corduba", CORDUBA), ("Castulo (guess)", (-3.63, 38.04))): ax.plot(*p, "ko", ms=4); ax.annotate(nm, p, fontsize=9, xytext=(4, -9), textcoords="offset points")
ax.set_xlim(-5.2, -3.3); ax.set_ylim(37.6, 38.4); ax.set_aspect(KY/KX); plt.savefig(EXP + r"\carthage0234_1_preview.png", dpi=110)
if "--write" not in sys.argv: sys.exit()

open(EXP + "\\" + FN + ".txt", "w", newline="").write("%d\r\n" % len(ring) + "".join("%.4f , %.4f\r\n" % q for q in ring))
src = M + r"\pols\125\POL%s.PRN" % TILE; raw = open(src, "rb").read(); assert raw.endswith(b"\r\n\x1a")
body = raw[:-1].split(b"\r\n")[:-1]; Pa = X.parse_cst_pol_full(X.read_lines(src)); cnt = int(body[0]); assert cnt == max(Pa) == len(Pa)
body[0] = body[0].replace(b"%d" % cnt, b"%d" % (cnt+1), 1); pol = cnt+1
body += [b" 1             %d " % pol, b" 1 ", b" -9999.0  ,   -9998.0", b"%d" % len(ring)] + [("%.4f , %.4f" % q).encode() for q in ring]
dp = EXP + r"\POL%s_125_carthage234_draft.PRN" % TILE; open(dp, "wb").write(b"\r\n".join(body) + b"\r\n\x1a")
def add_rerun(lines, entry):
    old = [r[:4] for r in locate_par(lines)[entry]["ranges"]]; new = (RA, RB, NAME, COL)
    assert not any(r[0] < new[1] and new[0] < r[1] for r in old), (entry, old)
    return par_set_ranges(lines, entry, sorted(old + [new]))
sp = M + r"\polareas\125\PAR%s.ASC" % TILE; lines = load(sp); Ea = X.parse_par_full(X.read_lines(sp)); lab = max(e["entryIndex"] for e in Ea) + 1
lines = add_rerun(lines, 40)
assert int(X.read_lines(sp)[0]) == len(Ea)
first = next(i for i, l in enumerate(lines) if l.strip()); lines[first] = lines[first].replace(b"%d" % len(Ea), b"%d" % (len(Ea)+1), 1)
while not lines[-1].strip(): lines.pop()
lines += [b" %d " % lab, b"   1", b" 1 ", b"%.1f   ,   %.1f" % (A, B), NAME.encode(), b"%d" % COL, b" 1 ", b"   %d  ,  0" % (1000+pol)]
dq = EXP + r"\PAR%s_125_carthage234_draft.ASC" % TILE; save(dq, lines)
Eb = X.parse_par_full(X.read_lines(dq)); Pb = X.parse_cst_pol_full(X.read_lines(dp)); b1 = open(dq, "rb").read(); b2 = open(dp, "rb").read()
print("POL", len(Pa), "->", len(Pb), all(Pa[k] == Pb[k] for k in Pa), "| PAR", len(Ea), "->", len(Eb), [a["entryIndex"] for a, b in zip(Ea, Eb) if a != b] == [40], "new #%d" % Eb[-1]["entryIndex"], Eb[-1]["polyRefs"], "resolves", Eb[-1]["polyRefs"][0][0]-1000 in Pb,
      "| bareLF", b1.count(b"\n")-b1.count(b"\r\n"), b2.count(b"\n")-b2.count(b"\r\n"), "ctrlZ", b1.endswith(b"\x1a"), b2.endswith(b"\x1a"), "window", Pb[pol]["dateRanges"])
# PAR 125/350 #59: rerun range only
s350 = M + r"\polareas\125\PAR350.ASC"; l350 = load(s350)
# PAR 125/350 has two entries labeled 39 (old quirk), so locate #59 (the last entry) by position and patch its range block directly
i59 = max(i for i, l in enumerate(l350) if l.strip() == b"59" and l350[i+1].strip() == b"1")
assert l350[i59+2].strip() == b"1" and l350[i59+3].strip() == b"-236.7   ,   -236.5" and l350[i59+5].strip() == b"64", l350[i59:i59+7]
l350[i59+2] = b" 2 "; l350[i59+6:i59+6] = [b"%.1f   ,   %.1f" % (RA, RB), NAME.encode(), b"%d" % COL]

d350 = EXP + r"\PAR350_125_carthage234_draft.ASC"; save(d350, l350)
A350 = X.parse_par_full(X.read_lines(s350)); B350 = X.parse_par_full(X.read_lines(d350)); b3 = open(d350, "rb").read()
print("PAR350", len(A350), "->", len(B350), "changed positions", [k for k, (a, b) in enumerate(zip(A350, B350)) if a != b], [A350[k]["entryIndex"] for k, (a, b) in enumerate(zip(A350, B350)) if a != b], "ranges #59", [(r["from"], r["to"], r["name"], r["colorIndex"]) for e in B350 if e["entryIndex"] == 59 for r in e["dateRanges"]],
      "bareLF", b3.count(b"\n")-b3.count(b"\r\n"), "ctrlZ", b3.endswith(b"\x1a"))
rdesc = "rerun exp of Hamilcar Barca from Gades up the Baetis to (guess) Corduba against the Tartessians and their Celtic mercenaries"
desc = "exp of Hamilcar Barca from Corduba up the Baetis against the Tartessians and their Celtic mercenaries (the 50,000 under Istolatius and Indortes), battle site (guess) near Castulo"
D = "12/15/2026"
open(EXP + r"\transients_rows_carthage234.tsv", "w", newline="").write(
    "\t".join(map(str, [6166, D, "carthage0236_1a&b", RA, RB, rdesc, "125/350", 25, 59, "125/355", 27, 40])) + "\r\n" +
    "\t".join(map(str, [6167, D, FN, A, B, desc, "125/355", pol, lab])) + "\r\n")
open(EXP + r"\actions_rows_carthage234.tsv", "w", newline="").write(
    "\t".join(map(str, [13134, D, RA, "carthage0236_1a&b", rdesc, RB, "125/350", "125/355"])) + "\r\n" +
    "\t".join(map(str, [13135, D, A, FN, desc, B, "125/355"])) + "\r\n")
print("label", lab, "pol", pol)
