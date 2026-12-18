# -233 v2 of the Eleusis -> Academy extension (POL 125/020 #1095): narrow (Greek snakes ~4 km), land only, starts at the east tip of the sparta0446 raid shape.
# Writes POL020_125_bithys233_v2_draft.PRN (canonical POL020 with ONLY the last block replaced) + achaea0233_2_v2.txt. PAR unchanged. Never writes C:\My stuff\mapper.
import sys, os, math
H = r"C:\My stuff\ClaudeTest\mapper"; sys.path.insert(0, H + r"\tools\content_tools"); sys.path.insert(0, H)
import export_polity_polygons as X
from iwa_lib import parse_iwa
from shapely.geometry import Point, Polygon, box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union, nearest_points
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
M = r"C:\My stuff\mapper"; EXP = H + r"\exports"
KY = 111.2; KX = 111.32*math.cos(math.radians(38.0)); fw = lambda p: (p[0]*KX, p[1]*KY); bw = lambda q: (q[0]/KX, q[1]/KY)
ELEUSIS = (23.5374, 38.0411); ACADEMY = (23.712, 38.003)
WAY = [(23.530, 38.064), (23.585, 38.045), (23.625, 38.027), (23.655, 38.011), ACADEMY]; R0 = 2.1
T = X.load_tile("125", "020"); land = []
for e in T["par_entries"]:
    if e["areaType"] == 0 or not e["polyRefs"] or X.is_transient(e["polyRefs"], T["pol_by_index"]): continue
    if any(d["from"] <= -233.15 < d["to"] for d in e["dateRanges"]):
        try:
            rg, _ = X.build_combined_ring(e["polyRefs"], T["cst_by_index"], T["pol_by_index"]); g = X.ring_to_polygon(rg, [0])
            if g is not None and g.area*9800 < 150000: land.append(g.buffer(0))
        except Exception: pass
to = lambda g: Polygon([fw(q) for q in g.exterior.coords]).buffer(0)
LANDK = unary_union([to(h) for g in land for h in getattr(g, "geoms", [g])])
OB = box(*fw((23.3, 37.85)), *fw((23.9, 38.2))).difference(LANDK).buffer(-0.2).buffer(0.2)
pts = [fw(WAY[0])]
for a, b in zip(WAY, WAY[1:]):
    a, b = fw(a), fw(b); n = max(1, int(math.dist(a, b)/0.4)); pts += [(a[0]+(b[0]-a[0])*i/n, a[1]+(b[1]-a[1])*i/n) for i in range(1, n+1)]
for _ in range(40): pts = [pts[0]] + [((pts[i-1][0]+2*pts[i][0]+pts[i+1][0])/4, (pts[i-1][1]+2*pts[i][1]+pts[i+1][1])/4) for i in range(1, len(pts)-1)] + [pts[-1]]
out = list(pts); NEED = R0+0.15
for it in range(500):
    bad = 0
    for i in range(2, len(out)-2):
        p = Point(out[i]); d = p.distance(OB); inside = d == 0
        if inside or d < NEED:
            q = nearest_points(p, OB.boundary)[1]; vx, vy = p.x-q.x, p.y-q.y; n = math.hypot(vx, vy) or 1
            step = min(0.5, n+NEED) if inside else min(0.3, NEED-d); sg = -1 if inside else 1
            out[i] = (out[i][0]+sg*vx/n*step, out[i][1]+sg*vy/n*step); bad += 1
    if not bad: break
    out = [out[0]] + [((out[i-1][0]+2*out[i][0]+out[i+1][0])/4, (out[i-1][1]+2*out[i][1]+out[i+1][1])/4) for i in range(1, len(out)-1)] + [out[-1]]
G = unary_union([Point(p).buffer(R0, resolution=10) for p in out]); S = orient(G.simplify(0.25), -1.0); assert S.geom_type == "Polygon" and not S.interiors
ring = [tuple(round(v, 4) for v in bw(q)) for q in list(S.exterior.coords)[:-1]]; ring = [q for i, q in enumerate(ring) if q != ring[i-1]]
P = Polygon([fw(q) for q in ring]); L = sum(math.dist(a, b) for a, b in zip(out, out[1:]))
print("centreline %.0f km, pts %d, sea overlap %.2f km2, mean width %.1f km, swerve passes %d still tight %d, covers Academy %s" % (L, len(ring), P.difference(LANDK).area, 2*P.area/P.length, it, bad, P.contains(Point(fw(ACADEMY)))))
old = X.parse_cst_pol_full(X.read_lines(M + r"\pols\125\POL020.PRN"))
xy = lambda k: [(p[0], p[1]) if not isinstance(p, dict) else (p["lon"], p["lat"]) for p in old[k]["points"]]
fig, ax = plt.subplots(figsize=(11, 8))
for h in getattr(LANDK, "geoms", [LANDK]): ax.fill(*zip(*[bw(q) for q in h.exterior.coords]), color="#eeeecc")
ax.fill(*zip(*xy(303)), color="tab:orange", alpha=.5, label="sparta0446 (existing raid)"); ax.fill(*zip(*xy(1095)), color="tab:red", alpha=.3, label="old extension (applied)")
ax.fill(*zip(*ring), color="tab:green", alpha=.6, label="new extension")
for nm, p in (("Eleusis", ELEUSIS), ("Academy", ACADEMY), ("Athens", (23.7262, 37.9758))): ax.plot(*p, "ko", ms=3); ax.annotate(nm, p, fontsize=8, xytext=(3, 3), textcoords="offset points")
ax.legend(); ax.set_xlim(23.35, 23.85); ax.set_ylim(37.88, 38.15); ax.set_aspect(KY/KX); plt.savefig(EXP + r"\bithys_233_ext_v2_preview.png", dpi=110)
if "--write" not in sys.argv: sys.exit()
src_p = M + r"\pols\125\POL020.PRN"; raw = open(src_p, "rb").read(); assert raw.endswith(b"\r\n\x1a")
Pa = X.parse_cst_pol_full(X.read_lines(src_p)); assert max(Pa) == 1095 == len(Pa)
body = raw[:-1].split(b"\r\n")[:-1]
i = max(j for j, l in enumerate(body) if l.strip() == b"1             1095")
new = body[:i] + [b" 1             1095 ", b" 1 ", b" -9999.0  ,   -9998.0", b"%d" % len(ring)] + [("%.4f , %.4f" % q).encode() for q in ring]
dp = EXP + r"\POL020_125_bithys233_v2_draft.PRN"; open(dp, "wb").write(b"\r\n".join(new) + b"\r\n\x1a")
open(EXP + r"\achaea0233_2_v2.txt", "w", newline="").write("%d\r\n" % len(ring) + "".join("%.4f , %.4f\r\n" % q for q in ring))
Pb = X.parse_cst_pol_full(X.read_lines(dp)); d = open(dp, "rb").read()
print("POL", len(Pa), "->", len(Pb), "| changed blocks:", [k for k in Pa if Pa[k] != Pb[k]], "| pts", len(Pa[1095]["points"]), "->", len(Pb[1095]["points"]), "| bareLF", d.count(b"\n") - d.count(b"\r\n"), "ctrlZ", d.endswith(b"\x1a"))
