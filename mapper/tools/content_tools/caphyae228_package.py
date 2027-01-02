r"""-228 Aratus takes Caphyae (march + garrison), Cleomenes III to Methydrium/Argolid, stand-off at Pallantium.  Package caphyae228."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from par_pol_range_edit import X, locate_par, par_set_ranges
from event_package import package, EXP
from shapely.geometry import Polygon, Point, box
from shapely.geometry.polygon import orient
from shapely import affinity
pk = open(os.path.join(HERE, "rome229_package.py"), encoding="utf-8").read()
exec(pk[pk.index("def read_par(p):"):pk.index("files, info = [], {}")])
M = r"C:\My stuff\mapper"; sp = M + r"\pols\125\POL020.PRN"; sq = M + r"\polareas\125\PAR020.ASC"
Pa = X.parse_cst_pol_full(X.read_lines(sp)); n = max(Pa); MARCH, GAR = n + 1, n + 2
LAT, LON = 37.7644, 22.2579
march = Polygon(Pa[194]["points"]).buffer(0).intersection(box(21, LAT - .022, 24, 39))
march = march.union(affinity.scale(Point(LON, LAT - .005).buffer(.036, 4), 1.26, 1))
march = march.union(Polygon([(LON, LAT + .02), (22.36, LAT + .03), (22.40, LAT - .02), (LON, LAT - .038)])).simplify(.004)
circle = affinity.scale(Point(LON, LAT).buffer(1, 24), 0.041, 0.038)
num = lambda v: ("%.5f" % v).rstrip("0").rstrip(".")
def ring(g):
    assert g.geom_type == "Polygon" and not g.interiors
    r = [(round(x, 5), round(y, 5)) for x, y in orient(g, -1.0).exterior.coords][:-1]
    r = [q for i, q in enumerate(r) if q != r[i-1]]; assert Polygon(r).is_valid; return r
R1, R2 = ring(march), ring(circle)
raw = open(sp, "rb").read(); end = b"\r\n\x1a" if raw.endswith(b"\x1a") else b"\r\n"
body = raw.rstrip(b"\x1a").rstrip(b"\r\n").split(b"\r\n"); assert int(body[0]) == n
body[0] = body[0].replace(b"%d" % n, b"%d" % GAR, 1)
body += [b" 1             %d " % MARCH, b" 1 ", b" -9999.0  ,   -9998.0", b"%d" % len(R1)] + [("%.4f , %.4f" % q).encode() for q in R1]
body += [b"1             %d" % GAR, b"2", b"-9998.0  ,   -9997.0", b"-228.7  ,    -225.5", b"%d" % len(R2)] + [("%s , %s" % (num(x), num(y))).encode() for x, y in R2]
dp = EXP + r"\POL020_125_caphyae228_draft.PRN"; open(dp, "wb").write(b"\r\n".join(body) + end)
Pb = X.parse_cst_pol_full(X.read_lines(dp)); assert len(Pb) == GAR and all(Pa[k] == Pb[k] for k in Pa)

lines, tail = read_par(sq); Ea = X.parse_par_full(X.read_lines(sq)); c = len(Ea); assert c == max(e["entryIndex"] for e in Ea)
CLEO = ("Kingdom of Sparta - Army of Cleomenes III", 29)
for e, a, b, (nm, col) in ((533, -228.6, -228.5, CLEO), (877, -228.5, -228.4, ("Achaean League - Army of Aristomachus", 28)), (1138, -228.5, -228.4, CLEO)):
    cur = [r[:4] for r in locate_par(lines)[e]["ranges"]]; assert cur[-1][1] < a, (e, cur)
    lines = par_set_ranges(lines, e, cur + [(a, b, nm, col)])
i0 = next(i for i, l in enumerate(lines) if l.strip()); lines[i0] = lines[i0].replace(b"%d" % c, b"%d" % (c + 2), 1)
lines += [b" %d " % (c + 1), b"   1", b" 1 ", b"-228.8   ,   -228.7", b"Achaean League - Army of Aratus", b"3", b" 1 ", b"   %d  ,  0" % (1000 + MARCH)]
lines += [b" %d " % (c + 2), b"   2", b" 1 ", b"-228.7   ,   -225.5", b"Achaean League - Garrison", b"27", b" 1 ", b"   %d  ,  0" % (1000 + GAR)]
dq = EXP + r"\PAR020_125_caphyae228_draft.ASC"; open(dq, "wb").write(b"\r\n".join(lines) + b"\r\n" + tail)
Eb = X.parse_par_full(X.read_lines(dq)); A = {e["entryIndex"]: e for e in Ea}; B = {e["entryIndex"]: e for e in Eb}
assert len(Eb) == c + 2 and sorted(i for i in A if A[i] != B[i]) == [533, 877, 1138] and B[c + 2]["areaType"] == 2
for i in (533, 877, 1138, c + 1, c + 2): print(i, B[i]["polyRefs"], [(r["from"], r["to"], r["name"], r["colorIndex"]) for r in B[i]["dateRanges"][-1:]])
print("POL", MARCH, GAR, "march bounds", [round(v, 3) for v in march.bounds])
files = [(dp, sp, "125/020: new POL %d march, %d garrison circle" % (MARCH, GAR)), (dq, sq, "125/020: #533, 877, 1138 reruns; new #%d, #%d" % (c + 1, c + 2))]
for name, r, fmt in (("achaea0228_1", R1, lambda q: "%.4f , %.4f" % q), ("caphyae", R2, lambda q: "%s , %s" % (num(q[0]), num(q[1])))):
    dg = EXP + "\\" + name + ".txt"; open(dg, "w", newline="").write("%d\r\n" % len(r) + "".join(fmt(q) + "\r\n" for q in r)); files.append((dg, M + r"\digin files\%s.txt" % name, "digin backup"))
package("caphyae228", files)
