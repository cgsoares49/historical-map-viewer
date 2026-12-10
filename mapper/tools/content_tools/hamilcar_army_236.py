# -236 Hamilcar's army Gades -> Corduba, split at lon -5.0 (tiles 125/350 + 125/355). Drafts only.
import sys, os, math
H = r"C:\My stuff\ClaudeTest\mapper"; sys.path.insert(0, H + r"\tools\content_tools"); sys.path.insert(0, H)
import export_polity_polygons as X
from iwa_lib import parse_iwa
from par_pol_range_edit import load, save, locate_par, par_insert_after
from shapely.geometry import Point, Polygon, LineString, box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
M = r"C:\My stuff\mapper"; EXP = H + r"\exports"
A, B = -236.7, -236.5; NAME = "Carthage - Army of Hamilcar Barca"; COL = 64; FN = "carthage0236_1"
KY = 111.2; KX = 111.32*math.cos(math.radians(37.3))
fw = lambda p: (p[0]*KX, p[1]*KY); bw = lambda q: (q[0]/KX, q[1]/KY)
GADES = (-6.29, 36.53); CORDUBA = (-4.779, 37.888)
WAY = [(-6.262,36.515),(-6.20,36.47),(-6.07,36.47),(-5.95,36.55),(-5.88,36.70),(-5.77,36.88),(-5.63,37.00),(-5.66,37.14),
       (-5.78,37.26),(-5.89,37.38),(-5.87,37.52),(-5.72,37.63),(-5.52,37.67),(-5.30,37.70),(-5.12,37.75),(-4.94,37.82),CORDUBA]
pts = [fw(WAY[0])]
for a, b in zip(WAY, WAY[1:]):
    a, b = fw(a), fw(b); n = max(1, int(math.dist(a, b)/0.5))
    pts += [(a[0]+(b[0]-a[0])*i/n, a[1]+(b[1]-a[1])*i/n) for i in range(1, n+1)]
for _ in range(120):
    pts = [pts[0]] + [((pts[i-1][0]+2*pts[i][0]+pts[i+1][0])/4, (pts[i-1][1]+2*pts[i][1]+pts[i+1][1])/4) for i in range(1, len(pts)-1)] + [pts[-1]]
cum = [0]
for a, b in zip(pts, pts[1:]): cum.append(cum[-1]+math.dist(a, b))
L = cum[-1]
out = []
for i, p in enumerate(pts):     # gentle meander
    a, b = pts[max(i-1,0)], pts[min(i+1,len(pts)-1)]; dx, dy = b[0]-a[0], b[1]-a[1]; d = math.hypot(dx, dy) or 1
    off = 1.5*max(0.0, math.sin(math.pi*cum[i]/L))**0.5*math.sin(2*math.pi*cum[i]/50+1.1)
    out.append((p[0]-dy/d*off, p[1]+dx/d*off))
# swerve the centreline (never shrink the radius) clear of the sea and lakes, except by Gades itself
from shapely.ops import nearest_points
def obstacles():
    land, lk = [], []
    for t in ("350", "355"):
        T = X.load_tile("125", t)
        for e in T["par_entries"]:
            if any(d["from"] <= -236.6 < d["to"] for d in e["dateRanges"]):
                rg, _ = X.build_combined_ring(e["polyRefs"], T["cst_by_index"], T["pol_by_index"]); g = X.ring_to_polygon(rg, [0])
                if g is not None: land.append(g.buffer(0))
        for grp in parse_iwa(M + r"\inwaters\125\IWA%s.PRN" % t):
            if len(grp[0]["pts"]) > 2: lk.append(Polygon(grp[0]["pts"]).buffer(0))
    to = lambda g: Polygon([fw(q) for q in g.exterior.coords]).buffer(0)
    ld = unary_union([to(h) for g in land for h in getattr(g, "geoms", [g])])
    wl = unary_union([to(h) for g in lk for h in getattr(g, "geoms", [g])])
    frame = box(*fw((-7.0, 36.0)), *fw((-4.2, 38.4)))
    return unary_union([frame.difference(ld).buffer(-0.3).buffer(0.3), wl])
OB = obstacles(); NEED = 5.4
for it in range(600):
    bad = 0
    for i in range(1, len(out)-1):
        if cum[i] < 18 or cum[i] > L-4: continue
        try: p = Point(out[i])
        except TypeError: print(i, len(out), repr(out[i-1:i+2]), it); raise
        d = p.distance(OB); inside = d == 0
        if inside or d < NEED:
            q = nearest_points(p, OB.boundary)[1]; vx, vy = p.x-q.x, p.y-q.y; n = math.hypot(vx, vy) or 1
            step = min(1.0, n+NEED) if inside else min(0.6, NEED-d)
            sg = -1 if inside else 1
            out[i] = (out[i][0]+sg*vx/n*step, out[i][1]+sg*vy/n*step); bad += 1
    if not bad: break
    out = [out[0]] + [((out[i-1][0]+2*out[i][0]+out[i+1][0])/4, (out[i-1][1]+2*out[i][1]+out[i+1][1])/4) for i in range(1, len(out)-1)] + [out[-1]]
print("swerve passes", it, "still tight", bad)
cum = [0]
for a, b in zip(out, out[1:]): cum.append(cum[-1]+math.dist(a, b))
L = cum[-1]
rad = lambda s: 4.7 + 0.3*s/L + 0.25*math.sin(2*math.pi*5*s/L)
G = unary_union([Point(p).buffer(rad(s), resolution=10) for p, s in zip(out, cum)])
S = orient(G.simplify(0.5), -1.0); assert S.geom_type == "Polygon" and not S.interiors

# split at lon -5.0 with exact shared chord vertices
X0 = -5.0*KX
def piece(side):
    g = S.intersection(box(-1e4, 0, X0, 1e4) if side == "w" else box(X0, 0, 1e4, 1e4)); assert g.geom_type == "Polygon"
    c = list(orient(g, -1.0).exterior.coords)[:-1]
    c = [(-5.0, round(q[1]/KY, 4)) if abs(q[0]-X0) < 1e-6 else tuple(round(v, 4) for v in bw(q)) for q in c]
    c = [q for i, q in enumerate(c) if q != c[i-1]]
    k = [i for i, q in enumerate(c) if q[0] == -5.0]; assert len(k) == 2, k
    # start the ring at one chord end so the chord is the closing edge
    i, j = k; start = j if j == i+1 else i
    return c[start:] + c[:start]
rings = {"350": piece("w"), "355": piece("e")}

land, lakes = [], []
for t in rings:
    T = X.load_tile("125", t)
    for e in T["par_entries"]:
        if e["areaType"] != 2 and any(d["from"] <= -236.6 < d["to"] for d in e["dateRanges"]) if "areaType" in e else any(d["from"] <= -236.6 < d["to"] for d in e["dateRanges"]):
            rg, _ = X.build_combined_ring(e["polyRefs"], T["cst_by_index"], T["pol_by_index"]); g = X.ring_to_polygon(rg, [0])
            if g is not None: land.append(g.buffer(0))
    for grp in parse_iwa(M + r"\inwaters\125\IWA%s.PRN" % t):
        if len(grp[0]["pts"]) > 2: lakes.append(Polygon(grp[0]["pts"]).buffer(0))
LAND, LAK = unary_union(land), unary_union(lakes)
P = unary_union([Polygon(r) for r in rings.values()]).buffer(1e-9)
km2 = lambda g: g.area*KX*KY
print("centreline %.0f km (%.1f days), pts %d + %d, sea overlap %.0f km2, lake overlap %.1f km2, covers Gades %s Corduba %s, mean width %.1f km" % (
    L, L/16.09, len(rings["350"]), len(rings["355"]), km2(P.difference(LAND)), km2(P.intersection(LAK)), P.contains(Point(GADES)), P.contains(Point(CORDUBA)), 2*S.area/S.length))
for r in rings.values(): print("  chord", [q for q in r if q[0] == -5.0], Polygon(r).is_valid)

fig, ax = plt.subplots(figsize=(10, 9))
for geom, col in ((LAND, "#eeeecc"), (LAK, "#9ecae1")):
    for g in getattr(geom, "geoms", [geom]):
        if not g.is_empty: ax.fill(*g.exterior.xy, color=col)
for r in rings.values(): ax.fill(*zip(*r), color="tab:purple", alpha=.6)
ax.axvline(-5.0, color="k", lw=.5, ls=":")
for nm, p in (("Gades", GADES), ("Hispalis", (-5.99,37.39)), ("Corduba", CORDUBA)):
    ax.plot(*p, "ko", ms=4); ax.annotate(nm, p, fontsize=9, xytext=(4, -8), textcoords="offset points")
ax.set_xlim(-6.7, -4.4); ax.set_ylim(36.2, 38.2); ax.set_aspect(KY/KX); plt.savefig(EXP + r"\carthage0236_1_preview.png", dpi=110)

if "--write" not in sys.argv: sys.exit()
row = [6153, "", FN + "a&b", A, B, "exp of Hamilcar Barca from Gades up the Baetis to (guess) Corduba against the Tartessians and their Celtic mercenaries"]
for t, sfx in (("350", "a"), ("355", "b")):
    ring = rings[t]
    open(EXP + "\\" + FN + sfx + ".txt", "w", newline="").write("%d\r\n" % len(ring) + "".join("%.4f , %.4f\r\n" % q for q in ring))
    src = M + r"\pols\125\POL%s.PRN" % t; raw = open(src, "rb").read(); assert raw.endswith(b"\r\n\x1a")
    body = raw[:-1].split(b"\r\n")[:-1]; Pa = X.parse_cst_pol_full(X.read_lines(src)); cnt = int(body[0]); assert cnt == max(Pa) == len(Pa)
    body[0] = body[0].replace(b"%d" % cnt, b"%d" % (cnt+1), 1); pol = cnt+1
    body += [b" 1             %d " % pol, b" 1 ", b" -9999.0  ,   -9998.0", b"%d" % len(ring)] + [("%.4f , %.4f" % q).encode() for q in ring]
    dp = EXP + r"\POL%s_125_carthage236_draft.PRN" % t; open(dp, "wb").write(b"\r\n".join(body) + b"\r\n\x1a")
    sp = M + r"\polareas\125\PAR%s.ASC" % t; lines = load(sp); loc = locate_par(lines) if t == "355" else None
    Ea = X.parse_par_full(X.read_lines(sp)); lab = max(e["entryIndex"] for e in Ea) + 1
    assert int(X.read_lines(sp)[0]) == len(Ea)
    nb = [x for x in lines]
    first = next(i for i, l in enumerate(nb) if l.strip()); nb[first] = nb[first].replace(b"%d" % len(Ea), b"%d" % (len(Ea)+1), 1)
    while not nb[-1].strip(): nb.pop()
    nb += [b" %d " % lab, b"   1", b" 1 ", b"%.1f   ,   %.1f" % (A, B), NAME.encode(), b"%d" % COL, b" 1 ", b"   %d  ,  0" % (1000+pol)]
    dq = EXP + r"\PAR%s_125_carthage236_draft.ASC" % t; save(dq, nb)
    Eb = X.parse_par_full(X.read_lines(dq)); Pb = X.parse_cst_pol_full(X.read_lines(dp))
    print(t, "POL", len(Pa), "->", len(Pb), all(Pa[k] == Pb[k] for k in Pa), "| PAR", len(Ea), "->", len(Eb), Ea == Eb[:-1], Eb[-1]["entryIndex"], Eb[-1]["polyRefs"], "resolves", Eb[-1]["polyRefs"][0][0]-1000 in Pb)
    row += ["125/" + t, pol, lab]
open(EXP + r"\transients_rows_carthage236.tsv", "w", newline="").write("\t".join(map(str, row)) + "\r\n")
open(EXP + r"\actions_rows_carthage236.tsv", "w", newline="").write("\t".join(map(str, [13115, "", A, row[2], row[5], B, "125/350", "125/355"])) + "\r\n")
