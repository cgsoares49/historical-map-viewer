r"""-235 Cleonae: Aratus reuses PAR 125/020 #609 (Corinth->Cleonae); Aristippus gets a new Argos->Cleonae army. Never writes C:\My stuff\mapper."""
import sys, os, math, difflib
sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper"); sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper\tools\content_tools")
import export_polity_polygons as X
X.DATA_DIR = r"C:\My stuff\mapper"
import xlsx_shared as x
from par_pol_range_edit import load, save, locate_par, par_set_ranges
from shapely.geometry import Polygon, Point
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
M = r"C:\My stuff\mapper"; EXP = r"C:\My stuff\ClaudeTest\mapper\exports"
D0, D1 = -235.2, -235.1
ACH, ACOL, ARG, GCOL = "Achaean League - Army of Aratus", 3, "Antigonid Ally - Argos - Army", 90
K = 111.32 * math.cos(math.radians(37.7)); fw = lambda p: ((p[0] - 22.7) * K, (p[1] - 37.6) * 110.57); bw = lambda p: (round(p[0] / K + 22.7, 4), round(p[1] / 110.57 + 37.6, 4))
VIA = [(22.722, 37.636), (22.742, 37.685), (22.752, 37.722), (22.74, 37.75), (22.727, 37.772)]   # Argos, up past Mycenae, to the Aratus head
pts = [fw(VIA[0])]
for a, b in zip(VIA, VIA[1:]):
    a, b = fw(a), fw(b); n = max(1, int(math.dist(a, b) / 0.4)); pts += [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(1, n + 1)]
for _ in range(25): pts = [pts[0]] + [((pts[i-1][0] + 2*pts[i][0] + pts[i+1][0]) / 4, (pts[i-1][1] + 2*pts[i][1] + pts[i+1][1]) / 4) for i in range(1, len(pts)-1)] + [pts[-1]]
cum = [0]
for a, b in zip(pts, pts[1:]): cum.append(cum[-1] + math.dist(a, b))
L = cum[-1]; rad = [4.4 + 0.25 * math.sin(2 * math.pi * 3 * s / L + 0.8) + 0.6 * s / L for s in cum]
G = unary_union([Point(q).buffer(r, resolution=10) for q, r in zip(pts, rad)]); assert G.geom_type == "Polygon"
c = list(orient(Polygon(G.exterior).simplify(0.3), -1.0).exterior.coords)[:-1]
k = min(range(len(c)), key=lambda i: math.dist(c[i], (pts[0][0] + 1, pts[0][1] - rad[0]))); ring = [bw(q) for q in c[k:] + c[:k]]
P = Polygon([fw(q) for q in ring]); assert P.is_valid

T = X.load_tile("125", "020")
def poly(i):
    e = next(e for e in T["par_entries"] if e["entryIndex"] == i)
    r, _ = X.build_combined_ring(e["polyRefs"], T["cst_by_index"], T["pol_by_index"]); return Polygon([fw(q) for q in r]).buffer(0), e
A609, e609 = poly(609)
coast = sum(Polygon([fw(q) for q in c_["points"]]).buffer(0).intersection(P).area for c_ in T["cst_by_index"].values() if len(c_["points"]) > 2 and Polygon([fw(q) for q in c_["points"]]).area < 500)
print("new army: %d pts, %.0f km, mean width %.1f km, overlaps Aratus shape %.0f km2, small-island overlap %.1f" % (len(ring), L, 2 * P.area / P.length, P.intersection(A609).area, coast))
open(EXP + r"\argos0235.txt", "w", newline="").write("%d\n" % len(ring) + "".join("%.4f , %.4f\n" % q for q in ring))

src = M + r"\pols\125\POL020.PRN"; raw = open(src, "rb").read(); A = X.parse_cst_pol_full(X.read_lines(src))
end = b"\r\n\x1a" if raw.endswith(b"\x1a") else b"\r\n"; body = raw.rstrip(b"\x1a").rstrip(b"\r\n").split(b"\r\n"); cnt = int(body[0]); assert cnt == len(A) == max(A), (cnt, len(A), max(A))
body[0] = body[0].replace(str(cnt).encode(), str(cnt + 1).encode(), 1); polno = cnt + 1
body += [b" 1             %d " % polno, b" 1 ", b" -9999.0  ,   -9998.0", b"%d" % len(ring)] + [("%.4f , %.4f" % q).encode() for q in ring]
pout = EXP + r"\POL020_125_cleonae235_draft.PRN"; open(pout, "wb").write(b"\r\n".join(body) + end)
B = X.parse_cst_pol_full(X.read_lines(pout)); d = open(pout, "rb").read()
print("POL %d -> %d | old unchanged %s | bareLF %d, ends ctrl-Z %s (src %s)" % (len(A), len(B), all(A[i] == B[i] for i in A), d.count(b"\n") - d.count(b"\r\n"), d.endswith(b"\x1a"), raw.endswith(b"\x1a")))

psrc = M + r"\polareas\125\PAR020.ASC"; Lp = load(psrc)
old = [r[:4] for r in locate_par(Lp)[609]["ranges"]]; assert not any(r[0] < D1 and D0 < r[1] for r in old), old
Lp = par_set_ranges(Lp, 609, sorted(old + [(D0, D1, ACH, ACOL)]))
E = X.parse_par_full(X.read_lines(psrc)); pc = len(E); assert max(e["entryIndex"] for e in E) == pc
first = [i for i, l in enumerate(Lp) if l.strip()][0]; assert Lp[first].strip() == str(pc).encode(); Lp[first] = Lp[first].replace(str(pc).encode(), str(pc + 1).encode(), 1)
parno = pc + 1; Lp += [b" %d " % parno, b"   1", b" 1 ", b"%.1f   ,   %.1f" % (D0, D1), ARG.encode(), b"%d" % GCOL, b" 1 ", b"   %d  ,  0" % (1000 + polno)]
out = EXP + r"\PAR020_125_cleonae235_draft.ASC"; save(out, Lp)
E2 = X.parse_par_full(X.read_lines(out)); d = open(out, "rb").read()
print("PAR %d -> %d | changed %s | bareLF %d, ends ctrl-Z %s" % (len(E), len(E2), [a["entryIndex"] for a, b in zip(E, E2) if a != b], d.count(b"\n") - d.count(b"\r\n"), d.endswith(b"\x1a")))
for e in E2:
    if e["entryIndex"] in (609, parno): print("   #%d refs %s %s" % (e["entryIndex"], e["polyRefs"], [(r["from"], r["to"], r["name"], r["colorIndex"]) for r in e["dateRanges"]]))

# file name of the #609 shape from the transients sheet
f609 = None
for n, r in x.rows("ancient index.xlsx", "transients"):
    v = list(r.items()); cols = [r.get(chr(ord("G") + j)) for j in range(0, 18)]
    for j in range(0, 16, 3):
        if cols[j] == "125/20" and str(cols[j + 2]) == "609": f609 = f609 or r.get("C"); print("   sheet row", n, r.get("C"), r.get("D"), "POL", cols[j + 1])
pol609 = e609["polyRefs"][0][0] - 1000
assert f609, "#609 not found in transients sheet"
d1 = "rerun exp of Aratus from (guess) Corinth into Cleonae"
d2 = "exp of Aristippus from Argos against Cleonae, defeated and killed by Aratus"
tr = [[6161, "12/14/2026", f609, D0, D1, d1, "125/20", pol609, 609], [6162, "12/14/2026", "argos0235", D0, D1, d2, "125/20", polno, parno]]
ac = [[13126, "12/14/2026", D0, f609, d1, D1, "125/20"], [13127, "12/14/2026", D0, "argos0235", d2, D1, "125/20"]]
for name, rows in (("transients_rows_cleonae235.tsv", tr), ("actions_rows_cleonae235.tsv", ac)):
    open(EXP + "\\" + name, "w", newline="").write("".join("\t".join(map(str, r)) + "\r\n" for r in rows))
print("file for #609:", f609, "| new POL", polno, "PAR", parno)

import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
fig, ax = plt.subplots(figsize=(8, 8))
for c_ in T["cst_by_index"].values():
    q = c_["points"]
    if any(22.3 < v[0] < 23.3 and 37.4 < v[1] < 38.1 for v in q): ax.plot([v[0] for v in q], [v[1] for v in q], color="#888866", lw=.7)
for g, col, lab in ((A609, "tab:blue", "Aratus (reused #609)"), (P, "tab:red", "Aristippus (new)")):
    xy = [bw(q) for q in g.exterior.coords]; ax.fill([v[0] for v in xy], [v[1] for v in xy], color=col, alpha=.6, label=lab)
for n, p in (("Corinth", (22.88, 37.906)), ("Cleonae", (22.745, 37.81)), ("Argos", (22.722, 37.633)), ("Mycenae", (22.756, 37.731))): ax.plot(*p, "ko", ms=4); ax.annotate(n, p, xytext=(4, 2), textcoords="offset points")
ax.set_xlim(22.55, 23.05); ax.set_ylim(37.55, 37.98); ax.set_aspect(1 / math.cos(math.radians(37.8))); ax.legend(loc="lower right")
plt.tight_layout(); plt.savefig(EXP + r"\cleonae235_preview.png", dpi=95)
