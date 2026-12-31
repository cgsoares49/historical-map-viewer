"""-228 Hasdrubal (tile 125/355): Oretani -> Carthage from -228.5 (new border POL39), march Castulo -> upper Guadiana
(POL40, -228.7..-228.5), Iberians dot #18 ends -228.5, Mastia -> Carthago Nova -228.5, new cities Castulo + Corduba.
Outline traced from 'Tartessos_500_BCE.jpg' (oret.json = traced lon/lat, kept beside this script).  Package hasdrubal228."""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import par_pol_range_edit as E
from par_pol_range_edit import X, locate_par, par_set_ranges, par_insert_after, _fmt_pol_range
from event_package import package, EXP
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
M = r"C:\My stuff\mapper"
pol_src = M + r"\pols\125\POL355.PRN"; par_src = M + r"\polareas\125\PAR355.ASC"; cit_src = M + r"\cities\125\CIT355.TXT"

def read(p):
    raw = open(p, "rb").read(); tail = b"\x1a" if raw.endswith(b"\x1a") else b""
    lines = (raw[:-1] if tail else raw).split(b"\r\n")
    while not lines[-1].strip(): lines.pop()
    return lines, tail
def bump(lines, d):
    i = next(i for i, l in enumerate(lines) if l.strip()); n = int(lines[i]); lines[i] = lines[i].replace(b"%d" % n, b"%d" % (n + d), 1)
    return n

# ---------------- POL
pl, ptail = read(pol_src); Pa = X.parse_cst_pol_full(X.read_lines(pol_src)); assert max(Pa) == len(Pa) == 38
start = tuple(Pa[16]["points"][0]); end = tuple(Pa[29]["points"][-1])
assert [round(v, 4) for v in start] == [-4.3051, 38.614] and [round(v, 4) for v in end] == [-3.5108, 37.7709], (start, end)
O = json.load(open(os.path.join(HERE, "hasdrubal228_oretani.json")))
border = [start, tuple(O[63])] + [tuple(p) for p in O[0:47]] + [end]
border = [(round(x, 4), round(y, 4)) for x, y in border]
# march: Castulo -> Despenaperros -> Oreto -> Guadiana, ~10 km wide, wider round head
route = [(-3.62, 38.045), (-3.585, 38.13), (-3.55, 38.22), (-3.505, 38.31), (-3.50, 38.40), (-3.525, 38.50), (-3.54, 38.60),
         (-3.565, 38.69), (-3.61, 38.765), (-3.69, 38.835), (-3.755, 38.905), (-3.765, 38.97), (-3.74, 39.02)]
KX, KY = 87.3, 111.0
km = lambda p: (p[0] * KX, p[1] * KY)
army = unary_union([LineString([km(p) for p in route]).buffer(4.8, 12), Point(km(route[-1])).buffer(7.0, 12)]).simplify(0.25)
ring = [(round(x / KX, 4), round(y / KY, 4)) for x, y in army.exterior.coords][:-1]
assert army.geom_type == "Polygon" and Polygon(ring).is_valid
bump(pl, 2)
pl += [b" 1             39 ", b" 2 ", _fmt_pol_range(-9998.0, -9997.0), _fmt_pol_range(-228.5, -1.0), b"%d" % len(border)]
pl += [("%.4f , %.4f" % p).encode() for p in border]
pl += [b" 1             40 ", b" 1 ", b" -9999.0  ,   -9998.0", b"%d" % len(ring)] + [("%.4f , %.4f" % p).encode() for p in ring]
dp = EXP + r"\POL355_125_hasdrubal228_draft.PRN"; open(dp, "wb").write(b"\r\n".join(pl) + b"\r\n" + ptail)
Pb = X.parse_cst_pol_full(X.read_lines(dp)); assert len(Pb) == 40 and all(Pa[k] == Pb[k] for k in Pa) and len(Pb[39]["points"]) == len(border)

# ---------------- PAR
pr, rtail = read(par_src); Ea = X.parse_par_full(X.read_lines(par_src))
top = max(e["entryIndex"] for e in Ea); assert len(Ea) == top == 49
r18 = [r[:4] for r in locate_par(pr)[18]["ranges"]]; assert r18[-1][:3] == (-1500.1, -1.0, "Iberians")
pr = par_set_ranges(pr, 18, r18[:-1] + [(-1500.1, -228.5, "Iberians", r18[-1][3])])
pr = par_insert_after(pr, 42, 50, [(-228.5, -1.0, "Carthage", 0)], [(1039, 0), (1029, 1), (1016, 1)])
bump(pr, 1)
pr += [b" 51 ", b"   1", b" 1 ", b"-228.7   ,   -228.5", b"Carthage - Army of Hasdrubal", b"60", b" 1 ", b"   1040  ,  0"]
dq = EXP + r"\PAR355_125_hasdrubal228_draft.ASC"; open(dq, "wb").write(b"\r\n".join(pr) + b"\r\n" + rtail)
Eb = X.parse_par_full(X.read_lines(dq)); a = {e["entryIndex"]: e for e in Ea}; b = {e["entryIndex"]: e for e in Eb}
assert len(Eb) == 51 and sorted(k for k in a if a[k] != b[k]) == [18] and sorted(set(b) - set(a)) == [50, 51]

# ---------------- geometry checks, read back from the drafts
C = X.parse_cst_pol_full(X.read_lines(M + r"\coasts\125\CST355.PRN"))
def geo(i, E_=b):
    r, _ = X.build_combined_ring(E_[i]["polyRefs"], C, Pb); return Polygon(r)
G = geo(50); assert G.is_valid, "new Carthage ring invalid"
for k in (42, 43, 44):
    ov = G.intersection(geo(k).buffer(0)).area; print("overlap with #%d: %.5f" % (k, ov)); assert ov < 0.002
assert geo(51).difference(G).area < 0.01 and G.contains(Point(-3.6235, 38.0359)) and G.contains(Point(-2.95, 38.3))

# ---------------- CIT
cl, ctail = read(cit_src); Ta = X.parse_cit_full(X.read_lines(cit_src))
i = next(k for k, l in enumerate(cl) if l.strip() == b"Mastia"); assert cl[i - 1].split() == [b"-800.0", b",", b"-227.0"] and cl[i + 1].strip() == b"1024" and cl[i - 2].strip() == b"1"
style = cl[i + 1:i + 4]
cl[i - 2] = cl[i - 2].replace(b"1", b"3")
cl[i - 1:i + 4] = [b" -800.0  ,  -228.5", b"Mastia"] + style + [b" -228.5  ,  713.0", b"Carthago Nova"] + style + [b" 713.0  ,  9999.0", b"Cartagena"] + style
def city(num, ranges, cid, xy):
    out = [b" %d " % num, b" %d " % len(ranges)]
    for a_, b_, name in ranges: out += [(" %.1f  ,  %.1f" % (a_, b_)).encode(), name.encode("latin-1"), b"%d" % cid, b" 1 ", b"  7 "]
    return out + [b"1", ("%.4f\t%.4f" % xy).encode()]
n = bump(cl, 2)
cl += city(n + 1, [(-550.5, 1227.5, "Castulo")], 1051, (-3.6235, 38.0359))
cl += city(n + 2, [(-750.5, 713.0, "Corduba"), (713.0, 1236.0, "Qurtuba"), (1236.0, 9999.0, "Cordoba")], 1052, (-4.779, 37.885))
dc = EXP + r"\CIT355_hasdrubal228_draft.TXT"; open(dc, "wb").write(b"\r\n".join(cl) + b"\r\n" + ctail)
Tb = X.parse_cit_full(X.read_lines(dc)); assert len(Tb) == n + 2 and sum(x != y for x, y in zip(Ta, Tb)) == 1
for t in [x for x, y in zip(Tb, Ta) if x != y] + Tb[n:]: print(t)

# ---------------- digin backups
def digin(name, pts):
    p = EXP + "\\" + name; assert not os.path.exists(M + r"\digin files" + "\\" + name)
    open(p, "w", newline="").write("%d\r\n" % len(pts) + "".join("%.4f , %.4f\r\n" % q for q in pts)); return p
d1 = digin("exp carthage_oretani.txt", border); d2 = digin("carthage0228_1.txt", ring)

package("hasdrubal228", [
    (dp, pol_src, "125/355: new POL39 (Oretani border, from -228.5), POL40 (march)"),
    (dq, par_src, "125/355: new #50 Carthage, #51 Army of Hasdrubal; Iberians dot #18 ends -228.5"),
    (dc, cit_src, "125/355: Mastia -> Carthago Nova -228.5; new Castulo (1051), Corduba (1052)"),
    (d1, M + r"\digin files\exp carthage_oretani.txt", "digin backup: border"),
    (d2, M + r"\digin files\carthage0228_1.txt", "digin backup: march")])
print("border", len(border), "army", len(ring))
