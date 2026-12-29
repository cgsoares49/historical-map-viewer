"""-229.5 Athens independent, Macedonian garrisons (Piraeus, Sunium, Salamis) until -228.5.  Package ath229."""
import os, sys, pickle
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from par_pol_range_edit import X, locate_par, par_set_ranges, locate_pol, pol_set_ranges
from shapely.geometry import Polygon
from shapely.geometry.polygon import orient
from event_package import package, EXP
M = r"C:\My stuff\mapper"; sq = M + r"\polareas\125\PAR020.ASC"; sp = M + r"\pols\125\POL020.PRN"
pk = open(os.path.join(HERE, "rome229_package.py"), encoding="utf-8").read()
exec(pk[pk.index("def read_par(p):"):pk.index("files, info = [], {}")])
# POL: Sunium closed shape (coast vertices as copied by the clip); Piraeus arc lit again
raw = open(sp, "rb").read(); end = b"\r\n\x1a" if raw.endswith(b"\x1a") else b"\r\n"
body = raw.rstrip(b"\x1a").rstrip(b"\r\n").split(b"\r\n"); Pa = X.parse_cst_pol_full(X.read_lines(sp)); n = int(body[0]); assert n == max(Pa) == len(Pa)
ring = [(round(x, 5), round(y, 5)) for x, y in orient(Polygon(pickle.load(open(os.path.join(HERE, "ath229_sunium.pkl"), "rb"))), -1.0).exterior.coords][:-1]
ring = [q for i, q in enumerate(ring) if q != ring[i-1]]; assert Polygon(ring).is_valid
num = lambda v: ("%.5f" % v).rstrip("0").rstrip(".")
new = n + 1
body[0] = body[0].replace(b"%d" % n, b"%d" % new, 1)
body += [b"1             %d" % new, b"2", b"-9998.0  ,   -9997.0", b"-229.5  ,    -228.5", b"%d" % len(ring)] + [("%s , %s" % (num(x), num(y))).encode() for x, y in ring]
cur = [(a, b) for a, b, _ in locate_pol(body)[846]["ranges"]]; assert cur[-1] == (-271.5, -266.6), cur
body = pol_set_ranges(body, 846, cur + [(-229.5, -228.5)])
dp = EXP + r"\POL020_125_ath229_draft.PRN"; open(dp, "wb").write(b"\r\n".join(body) + end)
Pb = X.parse_cst_pol_full(X.read_lines(dp)); assert len(Pb) == new and [k for k in Pa if Pa[k] != Pb[k]] == [846] and len(Pb[new]["points"]) == len(ring)
# PAR
lines, tail = read_par(sq); Ea = X.parse_par_full(X.read_lines(sq)); c = len(Ea); assert c == max(e["entryIndex"] for e in Ea)
def split(e, oldname, mid):
    global lines
    cur = [r[:4] for r in locate_par(lines)[e]["ranges"]]
    i = next(k for k, r in enumerate(cur) if r[2] == oldname and r[1] == -1.0 and r[0] < -229.5)
    a, b, nm, col = cur[i]
    lines = par_set_ranges(lines, e, cur[:i] + [(a, mid[0][0], nm, col)] + mid + cur[i+1:])
for e in (157, 288): split(e, "Kingdom of Macedonia - Athens", [(-229.5, -1.0, "Athens", 0)])
split(80, "Kingdom of Macedonia - Salamis", [(-228.5, -1.0, "Athens - Salamis", 4)])
split(78, "Kingdom of Macedonia", [(-228.5, -1.0, "Athens", 0)])
cur = [r[:4] for r in locate_par(lines)[911]["ranges"]]; assert all(r[0] < -229.5 for r in cur), cur
lines = par_set_ranges(lines, 911, cur + [(-229.5, -228.5, "Kingdom of Macedonia - Garrison", 14)])
i0 = next(i for i, l in enumerate(lines) if l.strip()); lines[i0] = lines[i0].replace(b"%d" % c, b"%d" % (c + 1), 1)
lines += [b" %d " % (c + 1), b"   2", b" 1 ", b"-229.5   ,   -228.5", b"Kingdom of Macedonia - Garrison", b"14", b" 1 ", b"   %d  ,  0" % (1000 + new)]
dq = EXP + r"\PAR020_125_ath229_draft.ASC"; open(dq, "wb").write(b"\r\n".join(lines) + b"\r\n" + tail)
Eb = X.parse_par_full(X.read_lines(dq)); changed = sorted(a["entryIndex"] for a, b in zip(Ea, Eb) if a != b)
assert len(Eb) == c + 1 and changed == [78, 80, 157, 288, 911] and Eb[-1]["areaType"] == 2, changed
for e in Eb:
    if e["entryIndex"] in changed or e["entryIndex"] > c: print(e["entryIndex"], e["areaType"], [(r["from"], r["to"], r["name"], r["colorIndex"]) for r in e["dateRanges"] if r["from"] < 0 and (r["to"] == -1 or r["to"] > -240)])
dg = EXP + r"\sunium.txt"; open(dg, "w", newline="").write("%d\r\n" % len(ring) + "".join("%s , %s\r\n" % (num(x), num(y)) for x, y in ring))
print("POL", new, "PAR", c + 1, "pts", len(ring))
package("ath229", [(dp, sp, "125/020: new POL %d (Sunium), POL 846 lit -229.5..-228.5" % new), (dq, sq, "125/020: #157, 288, 80, 78, 911; new Type 2 #%d" % (c + 1)), (dg, M + r"\digin files\sunium.txt", "digin backup")])
