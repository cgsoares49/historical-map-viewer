r"""Kingdom of Dardania from -279.2; takes Paeonia from Macedonia at -229.7 (Axius valley below Demir Kapu -229.7..-229.3).  Package dard279."""
import os, sys, json, pickle
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from par_pol_range_edit import X, locate_par, par_set_ranges, pol_set_ranges, par_insert_after
from shapely.geometry import Polygon, LineString
from shapely.geometry.polygon import orient
from shapely.ops import unary_union, linemerge
from event_package import package, EXP
M = r"C:\My stuff\mapper"
exec(open(os.path.join(HERE, "dard279_neighbors.py"), encoding="utf-8").read().split("for key, T in TL.items():\n    for e")[0]) if False else None
exec(open(os.path.join(HERE, "agron232_layers.py"), encoding="utf-8").read().split("def land_polys")[0])
sq = M + r"\polareas\130\PAR018.ASC"; sp = M + r"\pols\130\POL018.PRN"
Ea = X.parse_par_full(X.read_lines(sq)); Pa = X.parse_cst_pol_full(X.read_lines(sp))
CST = TL[("130", "018")]["cst_by_index"]
def area_of(i):
    e = next(e for e in Ea if e["entryIndex"] == i)
    r, _ = X.build_combined_ring(e["polyRefs"], CST, Pa); return X.ring_to_polygon(r, [0]).buffer(0)
G247 = area_of(247)
north, south, strip = pickle.load(open(os.path.join(HERE, "dard279.pkl"), "rb"))
parts = lambda g: sorted(getattr(g, "geoms", [g]), key=lambda p: -p.area)
R = parts(G247.difference(unary_union([south, strip])))
east, west = sorted(R[:2], key=lambda p: -p.centroid.x)
strip = parts(unary_union([strip] + R[2:]).buffer(1e-6).buffer(-1e-6))[0]
def ringpts(g):
    assert not g.interiors
    r = [(round(x, 4), round(y, 4)) for x, y in orient(g, -1.0).exterior.coords][:-1]
    r = [q for i, q in enumerate(r) if q != r[i-1]]; assert Polygon(r).is_valid; return r
rings = {"A": ringpts(north), "B": ringpts(south), "C": ringpts(strip), "E": ringpts(east), "W": ringpts(west)}
pieces = unary_union([Polygon(rings[k]) for k in "BCEW"])
print("Macedonia split: old %.4f new %.4f mismatch %.5f" % (G247.area, pieces.area, G247.symmetric_difference(pieces).area))
for i in (160, 209, 246, 247, 294): print("A overlap with #%d: %.5f" % (i, Polygon(rings["A"]).intersection(area_of(i)).area))

# border lines = the parts of the new outlines that have no existing lit line
def lines_of(g, mask, minlen=0.04):
    s = g.intersection(mask) if mask is not None else g
    s = linemerge(s) if s.geom_type == "MultiLineString" else s
    out = [l for l in getattr(s, "geoms", [s]) if l.geom_type == "LineString" and l.length > minlen]
    return [[(round(x, 4), round(y, 4)) for x, y in l.simplify(0.001).coords] for l in out]
poly = {k: Polygon(v) for k, v in rings.items()}
near = lambda *g: unary_union([p.boundary for p in g]).buffer(0.004)
a_out = poly["A"].exterior.difference(near(area_of(160), area_of(209), area_of(246), area_of(247)))
borders = [("A", l, [(-279.2, -1.0)]) for l in lines_of(a_out, None)]
borders += [("Beast", l, [(-229.7, -1.0)]) for l in lines_of(poly["B"].exterior, near(poly["E"]))]
borders += [("Bwest", l, [(-229.7, -1.0)]) for l in lines_of(poly["B"].exterior, near(poly["W"]))]
borders += [("Bsouth", l, [(-229.3, -1.0)]) for l in lines_of(poly["B"].exterior, near(poly["C"]))]
borders += [("C", l, [(-229.7, -229.3)]) for l in lines_of(poly["C"].exterior, near(poly["E"], poly["W"]))]

raw = open(sp, "rb").read(); end = b"\r\n\x1a" if raw.endswith(b"\x1a") else b"\r\n"
body = raw.rstrip(b"\x1a").rstrip(b"\r\n").split(b"\r\n"); n = int(body[0]); assert n == max(Pa) == len(Pa)
num = n; newpol = {}
def add(pts, ranges):
    global num, body
    num += 1
    body += [b" 1             %d " % num, b" %d " % len(ranges)] + [("%8s  ,%8s" % ("%.1f" % a, "%.1f" % b)).encode() for a, b in ranges] + [b"%d" % len(pts)] + [("%.4f , %.4f" % q).encode() for q in pts]
    return num
for k in "ABCEW": newpol[k] = add(rings[k], [(-9998.0, -9997.0), (-279.2, -279.2)])    # permanent outline, unlit (as Scordisci #336)
for tag, pts, rg in borders:
    i = add(pts, [(-9998.0, -9997.0)] + rg); print("border POL %d %s %d pts (%.2f,%.2f)->(%.2f,%.2f) lit %s" % (i, tag, len(pts), *pts[0], *pts[-1], rg))
body[0] = body[0].replace(b"%d" % n, b"%d" % num, 1)
body = pol_set_ranges(body, 297, [(-9998.0, -9997.0), (-356.5, -229.7)])     # old Paeonia north line: inside the kingdom afterwards
dp = EXP + r"\POL018_130_dard279_draft.PRN"; open(dp, "wb").write(b"\r\n".join(body) + end)
Pb = X.parse_cst_pol_full(X.read_lines(dp)); assert len(Pb) == num and [k for k in Pa if Pa[k] != Pb[k]] == [297], "POL check"

pk = open(os.path.join(HERE, "rome229_package.py"), encoding="utf-8").read()
exec(pk[pk.index("def read_par(p):"):pk.index("files, info = [], {}")])
lines, tail = read_par(sq); c = len(Ea); assert c == max(e["entryIndex"] for e in Ea)
hist = [r[:4] for r in locate_par(lines)[247]["ranges"]]; last = hist[-1]; assert last[1] == -1.0 and last[2] == "Kingdom of Macedonia", last
DK = "Kingdom of Dardania"
hb = hist[:-1] + [(last[0], -229.7, last[2], last[3]), (-229.7, -1.0, DK, 0)]
hc = hist[:-1] + [(last[0], -229.7, last[2], last[3]), (-229.7, -229.3, DK, 0), (-229.3, -1.0, last[2], last[3])]
loc = locate_par(lines)[247]; nref = len(next(e for e in Ea if e["entryIndex"] == 247)["polyRefs"]); at = loc["end"] - nref
assert int(float(lines[at - 0].decode().strip())) == nref, lines[at]
lines = lines[:at] + [b" 1 ", b"   %d  ,  0" % (1000 + newpol["E"])] + lines[loc["end"] + 1:]
def ins(after, label, ranges, pol): return par_insert_after(lines, after, label, ranges, [(1000 + pol, 0)])
lines = ins(294, c + 1, [(-279.2, -1.0, DK, 0)], newpol["A"])
lines = ins(247, c + 2, hist, newpol["W"])
lines = ins(c + 2, c + 3, hb, newpol["B"])
lines = ins(c + 3, c + 4, hc, newpol["C"])
DOTS = (37, 45, 48, 280, 281, 282, 283)
for d in DOTS:
    cur = [r[:4] for r in locate_par(lines)[d]["ranges"]]; a, b, nm, col = cur[-1]; assert b == -1.0 and a < -279.2 and nm in ("Dardani", "Celts"), (d, cur[-1])
    lines = par_set_ranges(lines, d, cur[:-1] + [(a, -279.2, nm, col)])
dq = EXP + r"\PAR018_130_dard279_draft.ASC"; open(dq, "wb").write(b"\r\n".join(lines) + b"\r\n" + tail)
Eb = X.parse_par_full(X.read_lines(dq)); A = {e["entryIndex"]: e for e in Ea}; B = {e["entryIndex"]: e for e in Eb}
changed = sorted(i for i in A if A[i] != B[i])
assert len(Eb) == c + 4 and changed == sorted(DOTS + (247,)), changed
for i in (247, c + 1, c + 2, c + 3, c + 4, 37, 280):
    print(i, [(r["from"], r["to"], r["name"], r["colorIndex"]) for r in B[i]["dateRanges"][-3:]], B[i]["polyRefs"])
files = [(dp, sp, "130/018: new POL %d-%d; #297 line ends -229.7" % (n + 1, num)),
         (dq, sq, "130/018: PAR changed %s, new %d-%d" % (changed, c + 1, c + 4))]
for k, nm in (("A", "dardan0279_1"), ("B", "dardan0229_1"), ("C", "dardan0229_2")):
    d = EXP + "\\" + nm + ".txt"; open(d, "w", newline="").write("%d\r\n" % len(rings[k]) + "".join("%.4f , %.4f\r\n" % q for q in rings[k]))
    files.append((d, M + "\\digin files\\" + nm + ".txt", "digin backup"))
package("dard279", files)

plan = []
def row(a, cells):
    for col, v in [("A", str(a))] + cells: plan.append(dict(book="animation actions.xlsx", sheet="data", a=a, row=a + 1, cell=col, old="", new=v, when=dict(col=col, value="")))
today = "12/29/2026"
row(13227, [("B", today), ("C", "-279.2"), ("E", "Kingdom of Dardania shown N of Paeonia (start date a guess, matched to the Scordisci; extent after Wiki late 3rd century map); Celtic and Dardani tribal dots there end"), ("G", "130/18")])
row(13228, [("B", today), ("C", "-229.7"), ("E", "the Dardanians occupy Paeonia and the Axius valley; Paeonia passes from Macedonia to the Kingdom of Dardania"), ("G", "130/18")])
row(13229, [("B", today), ("C", "-229.3"), ("E", "Antigonus III recovers the Axius valley as far N as the Demir Kapu pass; N Paeonia stays Dardanian"), ("G", "130/18")])
json.dump(plan, open(EXP + r"\sheets_dard279.json", "w"), indent=1)
