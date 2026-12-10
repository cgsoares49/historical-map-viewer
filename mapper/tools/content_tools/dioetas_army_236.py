# -236 Dioetas: Achaean army Aigion -> Cleitor -> Ladon valley -> Thelpusa -> Heraea (tile 125/020). Drafts only.
import sys, os, math
H = r"C:\My stuff\ClaudeTest\mapper"; sys.path.insert(0, H + r"\tools\content_tools"); sys.path.insert(0, H)
import export_polity_polygons as X
from iwa_lib import parse_iwa
from par_pol_range_edit import load, save
from shapely.geometry import Point, Polygon, LineString, box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union, nearest_points
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
M = r"C:\My stuff\mapper"; EXP = H + r"\exports"
A, B = -236.6, -236.4; NAME = "Achaean League - Army of Dioetas"; COL = 20; FN = "achaea0236"
KY = 111.2; KX = 111.32*math.cos(math.radians(37.9))
fw = lambda p: (p[0]*KX, p[1]*KY); bw = lambda q: (q[0]/KX, q[1]/KY)
TOWNS = {"Aigion": (22.083, 38.249), "Cleitor": (22.11, 37.89), "Thelpusa": (21.89, 37.73), "Heraea": (21.86, 37.61)}
WAY = [(22.078,38.218),(22.100,38.150),(22.130,38.095),(22.115,38.030),(22.140,37.965),TOWNS["Cleitor"],(22.050,37.840),
       (21.975,37.815),(21.935,37.765),TOWNS["Thelpusa"],(21.870,37.675),TOWNS["Heraea"]]
pts = [fw(WAY[0])]
for a, b in zip(WAY, WAY[1:]):
    a, b = fw(a), fw(b); n = max(1, int(math.dist(a, b)/0.4))
    pts += [(a[0]+(b[0]-a[0])*i/n, a[1]+(b[1]-a[1])*i/n) for i in range(1, n+1)]
for _ in range(60):
    pts = [pts[0]] + [((pts[i-1][0]+2*pts[i][0]+pts[i+1][0])/4, (pts[i-1][1]+2*pts[i][1]+pts[i+1][1])/4) for i in range(1, len(pts)-1)] + [pts[-1]]
cum = [0]
for a, b in zip(pts, pts[1:]): cum.append(cum[-1]+math.dist(a, b))
L = cum[-1]
out = []
for i, p in enumerate(pts):     # gentle meander
    a, b = pts[max(i-1,0)], pts[min(i+1,len(pts)-1)]; dx, dy = b[0]-a[0], b[1]-a[1]; d = math.hypot(dx, dy) or 1
    off = 1.4*max(0.0, math.sin(math.pi*cum[i]/L))**0.5*math.sin(2*math.pi*cum[i]/34+0.6)
    out.append((p[0]-dy/d*off, p[1]+dx/d*off))
cum = [0]
for a, b in zip(out, out[1:]): cum.append(cum[-1]+math.dist(a, b))
L = cum[-1]
rad = lambda s: 4.95 + 0.4*s/L + 0.25*math.sin(2*math.pi*4*s/L)
G = unary_union([Point(p).buffer(rad(s), resolution=10) for p, s in zip(out, cum)])
S = orient(G.simplify(0.4), -1.0); assert S.geom_type == "Polygon" and not S.interiors and S.is_valid
ring = [tuple(round(v, 4) for v in bw(q)) for q in list(S.exterior.coords)[:-1]]

T = X.load_tile("125", "020"); land = []
for e in T["par_entries"]:
    if any(d["from"] <= -236.6 < d["to"] for d in e["dateRanges"]):
        rg, _ = X.build_combined_ring(e["polyRefs"], T["cst_by_index"], T["pol_by_index"]); g = X.ring_to_polygon(rg, [0])
        if g is not None and not any(" - Army" in d["name"] or "xpedition" in d["name"] for d in e["dateRanges"]): land.append(g.buffer(0))
to = lambda g: Polygon([fw(q) for q in g.exterior.coords]).buffer(0)
LAND = unary_union([to(h) for g in land for h in getattr(g, "geoms", [g])])
lakes = []
for grp in parse_iwa(M + r"\inwaters\125\IWA020.PRN"):
    if len(grp[0]["pts"]) > 2: lakes.append(to(Polygon(grp[0]["pts"]).buffer(0)))
LAKES = unary_union(lakes)
area = S.area
print("length %.0f km (%.1f days at 16 km/day) | mean width %.1f km | area %.0f km2 | off-land %.1f km2 | lake %.1f km2 | %d points"
      % (L, L/16, 2*area/S.length, area, S.difference(LAND).area, S.intersection(LAKES).area, len(ring)))
for n, q in TOWNS.items(): print("  covers", n, S.contains(Point(fw(q))), "centreline %.1f km" % LineString(out).distance(Point(fw(q))))

fig, ax = plt.subplots(figsize=(8, 10))
for g in getattr(LAND, "geoms", [LAND]): ax.fill(*g.exterior.xy, color="#eee8d8", ec="#999", lw=0.5)
for g in getattr(LAKES, "geoms", [LAKES]):
    if not g.is_empty: ax.fill(*g.exterior.xy, color="#8cc4ee")
ax.fill(*S.exterior.xy, color="#cc5555", alpha=0.7)
for n, q in TOWNS.items(): x, y = fw(q); ax.plot(x, y, "k."); ax.text(x+1, y, n)
x0, y0, x1, y1 = S.bounds; ax.set_xlim(x0-25, x1+25); ax.set_ylim(y0-15, y1+15); ax.set_aspect("equal"); ax.axis("off")
plt.tight_layout(); plt.savefig(EXP + "\\" + FN + "_preview.png", dpi=110)
if "--write" not in sys.argv: sys.exit()

open(EXP + "\\" + FN + ".txt", "w", newline="").write("%d\r\n" % len(ring) + "".join("%.4f , %.4f\r\n" % q for q in ring))
src = M + r"\pols\125\POL020.PRN"; raw = open(src, "rb").read(); assert raw.endswith(b"\r\n\x1a")
body = raw[:-1].split(b"\r\n")[:-1]; Pa = X.parse_cst_pol_full(X.read_lines(src)); cnt = int(body[0]); assert cnt == max(Pa) == len(Pa)
body[0] = body[0].replace(b"%d" % cnt, b"%d" % (cnt+1), 1); pol = cnt+1
body += [b" 1             %d " % pol, b" 1 ", b" -9999.0  ,   -9998.0", b"%d" % len(ring)] + [("%.4f , %.4f" % q).encode() for q in ring]
dp = EXP + r"\POL020_125_achaea236_draft.PRN"; open(dp, "wb").write(b"\r\n".join(body) + b"\r\n\x1a")
sp = M + r"\polareas\125\PAR020.ASC"; nb = load(sp)
Ea = X.parse_par_full(X.read_lines(sp)); lab = max(e["entryIndex"] for e in Ea) + 1
assert int(X.read_lines(sp)[0]) == len(Ea)
first = next(i for i, l in enumerate(nb) if l.strip()); nb[first] = nb[first].replace(b"%d" % len(Ea), b"%d" % (len(Ea)+1), 1)
while not nb[-1].strip(): nb.pop()
nb += [b" %d " % lab, b"   1", b" 1 ", b"%.1f   ,   %.1f" % (A, B), NAME.encode(), b"%d" % COL, b" 1 ", b"   %d  ,  0" % (1000+pol)]
dq = EXP + r"\PAR020_125_achaea236_draft.ASC"; save(dq, nb)
Eb = X.parse_par_full(X.read_lines(dq)); Pb = X.parse_cst_pol_full(X.read_lines(dp))
print("POL", len(Pa), "->", len(Pb), all(Pa[k] == Pb[k] for k in Pa), "| PAR", len(Ea), "->", len(Eb), Ea == Eb[:-1], Eb[-1]["entryIndex"], Eb[-1]["polyRefs"])
row = [6154, "12/10/2026", FN, A, B, "exp of Dioetas from (guess) Aigion to Heraea", "125/20", pol, lab]
open(EXP + r"\transients_rows_achaea236.tsv", "w", newline="").write("\t".join(map(str, row)) + "\r\n")
