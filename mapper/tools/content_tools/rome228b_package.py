r"""-228: march from the winter army to Apollonia (new shape); fleet home moves to -228.6..-228.5.  Package rome228b."""
import os, sys, pickle
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from par_pol_range_edit import X, locate_par, par_set_ranges
from event_package import package, EXP
from shapely.geometry import Polygon
from shapely.geometry.polygon import orient
pk = open(os.path.join(HERE, "rome229_package.py"), encoding="utf-8").read()
exec(pk[pk.index("def read_par(p):"):pk.index("files, info = [], {}")])
M = r"C:\My stuff\mapper"; sp = M + r"\pols\130\POL018.PRN"; sq = M + r"\polareas\130\PAR018.ASC"
ring = [(round(x, 4), round(y, 4)) for x, y in orient(Polygon(pickle.load(open(EXP + r"\rome228_link.pkl", "rb"))), -1.0).exterior.coords][:-1]
ring = [q for j, q in enumerate(ring) if q != ring[j-1]]; assert Polygon(ring).is_valid
raw = open(sp, "rb").read(); end = b"\r\n\x1a" if raw.endswith(b"\x1a") else b"\r\n"
body = raw.rstrip(b"\x1a").rstrip(b"\r\n").split(b"\r\n"); Pa = X.parse_cst_pol_full(X.read_lines(sp)); n = int(body[0].split()[0]); assert n == max(Pa) == len(Pa)
new = n + 1; body[0] = body[0].replace(b"%d" % n, b"%d" % new, 1)
body += [b" 1             %d " % new, b" 1 ", b" -9999.0  ,   -9998.0", b"%d" % len(ring)] + [("%.4f , %.4f" % q).encode() for q in ring]
lines, tail = read_par(sq); Ea = X.parse_par_full(X.read_lines(sq)); c = len(Ea); assert c == max(e["entryIndex"] for e in Ea)
cur = [r[:4] for r in locate_par(lines)[330]["ranges"]]; assert cur[-1][:2] == (-228.7, -228.6), cur
lines = par_set_ranges(lines, 330, cur[:-1] + [(-228.6, -228.5, cur[-1][2], cur[-1][3])])
i0 = next(j for j, l in enumerate(lines) if l.strip()); lines[i0] = lines[i0].replace(b"%d" % c, b"%d" % (c + 1), 1)
lines += [b" %d " % (c + 1), b"   1", b" 1 ", b"-228.7   ,   -228.6", b"Roman Republic - Consular army", b"15", b" 1 ", b"   %d  ,  0" % (1000 + new)]
dp = EXP + r"\POL018_130_rome228b_draft.PRN"; open(dp, "wb").write(b"\r\n".join(body) + end)
dq = EXP + r"\PAR018_130_rome228b_draft.ASC"; open(dq, "wb").write(b"\r\n".join(lines) + b"\r\n" + tail)
Pb = X.parse_cst_pol_full(X.read_lines(dp)); assert len(Pb) == n + 1 and all(Pa[k] == Pb[k] for k in Pa)
Eb = X.parse_par_full(X.read_lines(dq)); assert len(Eb) == c + 1
old = {e["entryIndex"]: e for e in Ea}; B = {e["entryIndex"]: e for e in Eb}
assert [i for i in old if old[i] != B[i]] == [330]
for i in (330, c + 1): print(i, B[i]["polyRefs"], [(r["from"], r["to"], r["name"], r["colorIndex"]) for r in B[i]["dateRanges"]])
print("POL", new)
dg = EXP + r"\rome0228_1.txt"; open(dg, "w", newline="").write("%d\r\n" % len(ring) + "".join("%.4f , %.4f\r\n" % q for q in ring))
package("rome228b", [(dp, sp, "130/018: new march shape POL #%d" % new), (dq, sq, "130/018: new PAR #%d; #330 fleet now -228.6..-228.5" % (c + 1)), (dg, M + r"\digin files\rome0228_1.txt", "digin backup")])
