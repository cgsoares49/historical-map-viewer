r"""Zhao 232 BC incursions into Qin (K13174, Histodome): two one-year 'Zhao - Army' (color 1) transients in 125/110.
 zhao0232_1 = W wedge (Histodome new frame 233->232, clipped to MAPPER's Qin, smoothed); zhao0232_2 = small S bump (old frame; bridged to Zhao's S tip).
POL 125/110 #667 #668 (range -9999.0,-9998.0), PAR 125/110 #462 #463 appended at END (drawn on top).  Never writes C:\My stuff\mapper."""
import sys, os, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper")
import zhao232_geom as Z, histodome_new_register as R, export_polity_polygons as X
from par_pol_range_edit import load, save, par_insert_after, _fmt_pol_range, locate_par
from PIL import Image
from shapely.geometry import Polygon, LineString
from shapely.geometry.polygon import orient
from shapely.ops import unary_union, nearest_points
M = r"C:\My stuff\mapper"; EXP = r"C:\My stuff\ClaudeTest\mapper\exports"; X.DATA_DIR = M
km = lambda g: g.area * 111.32 * 110.57 * np.cos(np.radians(37))
T = X.load_tile("125", "110"); PO = {"Qin": [], "Zhao": []}
for e in T["par_entries"]:
    if e["areaType"] != 1 or e.get("dotPoint") or not e["polyRefs"]: continue
    d = X.match_date(e["dateRanges"], -232.4)
    if not d or X.is_transient(e["polyRefs"], T["pol_by_index"]): continue
    r = d["name"].split(" - ")[0]
    if r not in PO: continue
    try: ring, _ = X.build_combined_ring(e["polyRefs"], T["cst_by_index"], T["pol_by_index"]); PO[r].append(X.ring_to_polygon(ring, [0]).buffer(0))
    except Exception: pass
QIN, ZHAO = unary_union(PO["Qin"]), unary_union(PO["Zhao"])
# W wedge
gain = Z.opened(Z.mask('232', 3) & Z.mask('233', 0) & ~Z.mask('233', 3), 2); lab, nb = Z.label(gain)
W = Z.to_poly(max((lab == i for i in range(1, nb+1)), key=lambda m: m.sum()))
W = W.buffer(0.03, join_style=1).buffer(-0.05, join_style=1).buffer(0.02, join_style=1)      # round off the pixel stairs
W = W.intersection(QIN).difference(ZHAO)
# S bump (old edition)
OLD = "C:/My stuff/HISTORY/downloaded maps/03C BC/China/histodome %s BC.png"
def omask(y, c):
    a = np.array(Image.open(OLD % y).convert('RGB'), int); k = np.abs(a - R.PAL['old'][c]).sum(2) < 50
    k = Z.opened(k, 1); k[:, :1100] = False; k[:150] = False; k[-150:] = False; return k
og = Z.opened(omask('232', 3) & omask('233', 0) & ~omask('233', 3), 2); lab, nb = Z.label(og); S = None
for i in range(1, nb+1):
    mk = lab == i; ys, xs = np.nonzero(mk); cells = []; seen = set()
    for y, x in zip(ys, xs):
        k = (y//4, x//4)
        if k in seen: continue
        seen.add(k); y0, x0 = k[0]*4, k[1]*4; cells.append(Polygon(Z.inv(np.array([[x0, y0], [x0+4, y0], [x0+4, y0+4], [x0, y0+4]], float))))
    g = unary_union(cells).buffer(0.01).buffer(-0.01)
    if g.centroid.y < 37: S = g
a, b = nearest_points(S, ZHAO)                                      # bridge the 12 km georeferencing gap to Zhao's S tip
S = unary_union([S, LineString([a, b]).buffer(0.07, cap_style=2)]).buffer(0.01, join_style=1).buffer(-0.01, join_style=1).intersection(QIN).difference(ZHAO)
def largest(g): return max(g.geoms, key=lambda q: q.area) if hasattr(g, "geoms") else g
SHAPES = [("zhao0232_1", orient(largest(W).simplify(0.008), -1.0)), ("zhao0232_2", orient(largest(S).simplify(0.004), -1.0))]
for nme, g in SHAPES: print(nme, "%.0f km2" % km(g), "pts", len(g.exterior.coords) - 1, "touches Zhao:", g.distance(ZHAO) < 1e-6, "overlap Zhao %.2f km2" % km(g.intersection(ZHAO)), "outside Qin %.2f km2" % km(g.difference(QIN)))
# POL + PAR drafts
L = load(M + r"\pols\125\POL110.PRN"); P = load(M + r"\polareas\125\PAR110.ASC")
pols = X.parse_cst_pol_full(X.read_lines(M + r"\pols\125\POL110.PRN")); assert max(pols) == 666 and max(locate_par(P)) == 461
first = next(i for i, l in enumerate(L) if l.decode("latin-1").strip()); L[first] = L[first].replace(b"666", b"668")
body = []
for k, (nme, g) in enumerate(SHAPES):
    pts = list(g.exterior.coords)[:-1]
    body += [(" 1             %d " % (667 + k)).encode(), b" 1 ", _fmt_pol_range(-9999.0, -9998.0), (" %d " % len(pts)).encode()] + [("%.4f , %.4f" % p).encode() for p in pts]
    open(EXP + "\\%s.txt" % nme, "w", newline="").write("%d\r\n" % len(pts) + "".join("%.4f , %.4f\r\n" % p for p in pts))
sub = L[-1] == b"\x1a"
L = (L[:-1] if sub else L) + body + ([b"\x1a"] if sub else [])
for k in range(2): P = par_insert_after(P, 461 + k, 462 + k, [(-232.5, -231.5, "Zhao - Army", 1)], [(1667 + k, 0)])
save(EXP + r"\POL110_125_zhao232_draft.PRN", L); save(EXP + r"\PAR110_125_zhao232_draft.ASC", P)
for f in ("POL110_125_zhao232_draft.PRN", "PAR110_125_zhao232_draft.ASC"):
    raw = open(EXP + "\\" + f, "rb").read(); print(f, len(raw), "bareLF", raw.count(b"\n") - raw.count(b"\r\n"), raw.endswith(b"\x1a"))
