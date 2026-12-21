r"""zhao232c: follow-up to zhao232 (already applied).  (1) PAR 125/110 #462 #463 moved to the PHYSICAL END of the file (draw order = file order; the helper had inserted them
after #461 mid-file, so later Qin entries painted over them in legacy viewers).  (2) shapes smoothed (rounded + Chaikin) instead of pixel stairs.  POL 667/668 point lists replaced."""
import sys, os, re, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper")
import zhao232_geom as Z, histodome_new_register as R, export_polity_polygons as X
from par_pol_range_edit import load, save, _fmt_pol_range
from PIL import Image
from shapely.geometry import Polygon, LineString
from shapely.geometry.polygon import orient
from shapely.ops import unary_union, nearest_points
M = r"C:\My stuff\mapper"; EXP = r"C:\My stuff\ClaudeTest\mapper\exports"; X.DATA_DIR = M
km = lambda g: g.area * 111.32 * 110.57 * np.cos(np.radians(37))
def chaikin(coords, n=2):
    p = list(coords)[:-1]
    for _ in range(n):
        q = []
        for i in range(len(p)):
            a, b = np.array(p[i]), np.array(p[(i+1) % len(p)]); q += [tuple(0.75*a + 0.25*b), tuple(0.25*a + 0.75*b)]
        p = q
    return p + [p[0]]
def smooth(g, open_r, close_r, n=2):
    g = g.buffer(close_r, join_style=1).buffer(-(close_r + open_r), join_style=1).buffer(open_r, join_style=1)
    g = max(g.geoms, key=lambda q: q.area) if hasattr(g, "geoms") else g
    return Polygon(chaikin(g.simplify(0.006).exterior.coords, n))
T = X.load_tile("125", "110"); PO = {"Qin": [], "Zhao": []}
for e in T["par_entries"]:
    if e["areaType"] != 1 or e.get("dotPoint") or not e["polyRefs"]: continue
    d = X.match_date(e["dateRanges"], -232.4)
    if not d or X.is_transient(e["polyRefs"], T["pol_by_index"]): continue
    r = d["name"].split(" - ")[0]
    if r in PO:
        try: ring, _ = X.build_combined_ring(e["polyRefs"], T["cst_by_index"], T["pol_by_index"]); PO[r].append(X.ring_to_polygon(ring, [0]).buffer(0))
        except Exception: pass
QIN, ZHAO = unary_union(PO["Qin"]), unary_union(PO["Zhao"])
gain = Z.opened(Z.mask('232', 3) & Z.mask('233', 0) & ~Z.mask('233', 3), 2); lab, nb = Z.label(gain)
W = smooth(Z.to_poly(max((lab == i for i in range(1, nb+1)), key=lambda m: m.sum())), 0.05, 0.06)
W = W.intersection(QIN).difference(ZHAO)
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
from shapely.geometry import Point                                   # S: one smooth blob = raw bump + a spot just inside Zhao's tip (overlap with home territory is fine)
a, b = nearest_points(S, ZHAO); zc = ZHAO.centroid; v = np.array([zc.x - b.x, zc.y - b.y]); v = v / np.hypot(*v) * 0.03
S = unary_union([S, Point(b.x + v[0], b.y + v[1]).buffer(0.035)]).convex_hull
S = Polygon(chaikin(S.buffer(0.012, join_style=1).buffer(-0.02, join_style=1).buffer(0.008, join_style=1).simplify(0.004).exterior.coords, 2))
largest = lambda g: max(g.geoms, key=lambda q: q.area) if hasattr(g, "geoms") else g
snap = lambda g, tol: orient(largest(largest(g.simplify(tol)).buffer(0.003, join_style=2, mitre_limit=1.5).difference(ZHAO).intersection(QIN)), -1.0)   # re-touch Zhao exactly after simplify
SH = [("zhao0232_1", snap(W, 0.003)), ("zhao0232_2", orient(S.simplify(0.002), -1.0))]
for nme, g in SH: print(nme, "%.0f km2" % km(g), "pts", len(g.exterior.coords) - 1, "touches Zhao", g.distance(ZHAO) < 1e-6, "overlap Zhao %.2f" % km(g.intersection(ZHAO)), "outside Qin %.2f" % km(g.difference(QIN)))
# ---- POL110: replace blocks 667/668
L = load(M + r"\pols\125\POL110.PRN"); i = next(k for k, l in enumerate(L) if re.fullmatch(rb"\s*1\s+667\s*", l))
body = L[:i]
for k, (nme, g) in enumerate(SH):
    pts = list(g.exterior.coords)[:-1]
    body += [(" 1             %d " % (667 + k)).encode(), b" 1 ", _fmt_pol_range(-9999.0, -9998.0), (" %d " % len(pts)).encode()] + [("%.4f , %.4f" % p).encode() for p in pts]
    open(EXP + "\\%s.txt" % nme, "w", newline="").write("%d\r\n" % len(pts) + "".join("%.4f , %.4f\r\n" % p for p in pts))
save(EXP + r"\POL110_125_zhao232c_draft.PRN", body)
# ---- PAR110: cut #462/#463 blocks, append at physical END
P = load(M + r"\polareas\125\PAR110.ASC"); blocks = []
for num in (462, 463):
    j = next(k for k, l in enumerate(P) if l.strip() == str(num).encode() and P[k+3].strip().startswith(b"-232.5") and P[k+4].strip() == b"Zhao - Army")
    blocks += P[j:j+8]; P = P[:j] + P[j+8:]
P = P + blocks
save(EXP + r"\PAR110_125_zhao232c_draft.ASC", P)
for f in ("POL110_125_zhao232c_draft.PRN", "PAR110_125_zhao232c_draft.ASC"):
    raw = open(EXP + "\\" + f, "rb").read(); print(f, len(raw), "bareLF", raw.count(b"\n") - raw.count(b"\r\n"), raw.endswith(b"\x1a"))
