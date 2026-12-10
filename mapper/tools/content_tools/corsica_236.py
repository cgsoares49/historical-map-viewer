# -236 Corsica: two naval reruns (Clineas, then Varus) + new consular army Aleria -> native interior.
# Drafts only (mapper/exports); never writes C:\My stuff\mapper.
import sys, math
sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper\tools\content_tools"); sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper")
import export_polity_polygons as X
from par_pol_range_edit import load, save, locate_par, par_set_ranges
from shapely.geometry import Point, Polygon
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
M = r"C:\My stuff\mapper"; EXP = r"C:\My stuff\ClaudeTest\mapper\exports"
KY = 111.2; KX = 111.32 * math.cos(math.radians(42.2))
fw = lambda p: (p[0]*KX, p[1]*KY); bw = lambda q: (q[0]/KX, q[1]/KY)
ALERIA = (9.5113, 42.1023)
# valley route (guess): tail just inland of Aleria, up the Tavignano toward Corte
WAY = [(9.465,42.108),(9.415,42.140),(9.375,42.178),(9.322,42.198),(9.270,42.232),(9.230,42.270),(9.175,42.292)]
pts = [fw(WAY[0])]
for a, b in zip(WAY, WAY[1:]):
    a, b = fw(a), fw(b); n = max(1, int(math.dist(a, b)/0.4))
    pts += [(a[0]+(b[0]-a[0])*i/n, a[1]+(b[1]-a[1])*i/n) for i in range(1, n+1)]
for _ in range(60):
    pts = [pts[0]] + [((pts[i-1][0]+2*pts[i][0]+pts[i+1][0])/4, (pts[i-1][1]+2*pts[i][1]+pts[i+1][1])/4) for i in range(1, len(pts)-1)] + [pts[-1]]
cum = [0]
for a, b in zip(pts, pts[1:]): cum.append(cum[-1]+math.dist(a, b))
L = cum[-1]
rad = lambda s: 4.7 + 0.3*s/L + 0.25*math.sin(2*math.pi*3*s/L)
G = unary_union([Point(p).buffer(rad(s), resolution=10) for p, s in zip(pts, cum)])
S = orient(G.simplify(0.35), -1.0)
ring = [tuple(round(v, 4) for v in bw(q)) for q in list(S.exterior.coords)[:-1]]
P = Polygon(ring)

T = X.load_tile("130", "006")
def poly(n):
    e = next(e for e in T["par_entries"] if e["entryIndex"] == n)
    rg, _ = X.build_combined_ring(e["polyRefs"], T["cst_by_index"], T["pol_by_index"]); return X.ring_to_polygon(rg, [0]).buffer(0)
isl, blob = poly(3), poly(113)
print("length %.0f km, %d pts, valid %s, outside island %.5f deg2, share in native blob %.0f%%, head in blob %s, covers Aleria %s" % (
    L, len(ring), P.is_valid, P.difference(isl).area, 100*P.intersection(blob).area/P.area, blob.contains(Point(WAY[-1])), P.contains(Point(ALERIA))))

# POL 130/006: append transient block
src = M + r"\pols\130\POL006.PRN"; raw = open(src, "rb").read(); assert raw.endswith(b"\r\n\x1a")
body = raw[:-1].split(b"\r\n")[:-1]; cnt = int(body[0]); assert cnt == 90
body[0] = body[0].replace(b"90", b"91", 1)
body += [b" 1             91 ", b" 1 ", b" -9999.0  ,   -9998.0", b" %d" % len(ring)] + [("%.4f , %.4f" % q).encode() for q in ring]
open(EXP + r"\POL006_130_corsica236_draft.PRN", "wb").write(b"\r\n".join(body) + b"\r\n\x1a")

NAV = (-236.7, -236.6, 'Roman Republic - Naval expedition', 50)
CNAV = (-236.5, -236.1, 'Roman Republic - Consular naval expedition', 56)
def add(lines, e):
    old = [r[:4] for r in locate_par(lines)[e]['ranges']]
    assert not any(r[0] < CNAV[1] and NAV[0] < r[1] for r in old), (e, old)
    return par_set_ranges(lines, e, sorted(old + [NAV, CNAV]))
p6 = M + r"\polareas\130\PAR006.ASC"; L6 = load(p6); assert max(locate_par(L6)) == 123
L6 = add(add(L6, 109), 118)
i = [k for k, l in enumerate(L6) if l.strip()][0]; assert L6[i].strip() == b"123"; L6[i] = L6[i].replace(b"123", b"124")
L6 += [b" 124 ", b"   1", b" 1 ", b"-236.4   ,   -236.2", b"Roman Republic - Consular army", b"15", b" 1 ", b"   1091  ,  0"]
save(EXP + r"\PAR006_130_corsica236_draft.ASC", L6)
p12 = M + r"\polareas\130\PAR012.ASC"; save(EXP + r"\PAR012_130_corsica236_draft.ASC", add(load(p12), 863))

open(EXP + r"\rome0236_1.txt", "w", newline="").write("%d\r\n" % len(ring) + "".join("%.4f , %.4f\r\n" % q for q in ring))
d1 = 'rerun naval exp of (M. Claudius Clineas) from (guess) Ostia via Olbia to Aleria'
d2 = 'rerun consular naval exp of (C. Licinius Varus) from (guess) Ostia via Olbia to Aleria'
d3 = 'exp of consular army from Aleria into the native interior of Corsica (guess toward Corte)'
sea = ['130/6', 85, 118, '130/12', 865, 863, '130/6', 74, 109]
rows = [[6150, '', 'revolt0238_1a&b & rome0259_3', -236.7, -236.6, d1] + sea,
        [6151, '', 'revolt0238_1a&b & rome0259_3', -236.5, -236.1, d2] + sea,
        [6152, '', 'rome0236_1', -236.4, -236.2, d3, '130/6', 91, 124]]
open(EXP + r"\transients_rows_corsica236.tsv", "w", newline="").write("".join("\t".join(map(str, r)) + "\r\n" for r in rows))
acts = [[13112 + k, '', r[3], r[2], r[5], r[4]] + (['130/6', '130/12'] if k < 2 else ['130/6']) for k, r in enumerate(rows)]
open(EXP + r"\actions_rows_corsica236.tsv", "w", newline="").write("".join("\t".join(map(str, r)) + "\r\n" for r in acts))

# verify drafts with the app parsers
for a, b in ((p6, "PAR006_130_corsica236_draft.ASC"), (p12, "PAR012_130_corsica236_draft.ASC")):
    A = X.parse_par_full(X.read_lines(a)); B = X.parse_par_full(X.read_lines(EXP + "\\" + b))
    print(b, len(A), "->", len(B), "changed", [x["entryIndex"] for x, y in zip(A, B) if x != y], "new", [e["entryIndex"] for e in B[len(A):]])
A = X.parse_cst_pol_full(X.read_lines(src)); B = X.parse_cst_pol_full(X.read_lines(EXP + r"\POL006_130_corsica236_draft.PRN"))
print("POL", len(A), "->", len(B), "old unchanged", all(A[k] == B[k] for k in A))

fig, ax = plt.subplots(figsize=(8, 9))
for g, st, lab in ((isl, dict(color="#eeeecc"), "Corsica"), (blob, dict(color="#bbbbbb"), "native interior"), (P, dict(color="tab:red", alpha=.6), "army")):
    ax.fill(*g.exterior.xy, label=lab, **st)
for nm, p in (("Aleria", ALERIA), ("Corte (approx.)", (9.150, 42.306))):
    ax.plot(*p, "ko", ms=4); ax.annotate(nm, p, fontsize=9, xytext=(3, 3), textcoords="offset points")
ax.set_aspect(1/math.cos(math.radians(42.2))); ax.legend(); plt.savefig(EXP + r"\corsica236_preview.png", dpi=110)
