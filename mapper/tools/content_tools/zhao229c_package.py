"""-229.4 Qin siege of Handan, from the user's drawing qin0229_4 (open-ended).  Package zhao229c."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from par_pol_range_edit import X
from shapely.geometry import Polygon
from event_package import package, EXP
M = r"C:\My stuff\mapper"
pk = open(os.path.join(HERE, "rome229_package.py"), encoding="utf-8").read()
exec(pk[pk.index("def read_par(p):"):pk.index("files, info = [], {}")])
src = open(M + r"\digin files\qin0229_4.txt").read().split("\n")
pts = [tuple(float(v) for v in l.split(",")) for l in src[1:] if "," in l]; assert len(pts) == int(src[0]) == 36
g = Polygon(pts); assert g.is_valid and g.bounds[0] > 110 and g.bounds[2] < 115 and g.bounds[3] < 40
if g.exterior.is_ccw: pts = pts[::-1]
sp = M + r"\pols\125\POL110.PRN"; sq = M + r"\polareas\125\PAR110.ASC"
raw = open(sp, "rb").read(); end = b"\r\n\x1a" if raw.endswith(b"\x1a") else b"\r\n"
body = raw.rstrip(b"\x1a").rstrip(b"\r\n").split(b"\r\n"); Pa = X.parse_cst_pol_full(X.read_lines(sp)); n = int(body[0].split()[0]); assert n == max(Pa) == len(Pa) == 672
new = n + 1
body[0] = body[0].replace(b"%d" % n, b"%d" % new, 1)
body += [b" 1             %d " % new, b" 1 ", b" -9999.0  ,   -9998.0", b"%d" % len(pts)] + [("%.4f , %.4f" % q).encode() for q in pts]
lines, tail = read_par(sq); Ea = X.parse_par_full(X.read_lines(sq)); c = len(Ea); assert c == 467
i0 = next(j for j, l in enumerate(lines) if l.strip()); lines[i0] = lines[i0].replace(b"%d" % c, b"%d" % (c + 1), 1)
lines += [b" %d " % (c + 1), b"   1", b" 1 ", b"-229.4   ,   -1.0", b"Qin - Army", b"3", b" 1 ", b"   %d  ,  0" % (1000 + new)]
dp = EXP + r"\POL110_125_zhao229c_draft.PRN"; open(dp, "wb").write(b"\r\n".join(body) + end)
dq = EXP + r"\PAR110_125_zhao229c_draft.ASC"; open(dq, "wb").write(b"\r\n".join(lines) + b"\r\n" + tail)
Pb = X.parse_cst_pol_full(X.read_lines(dp)); assert len(Pb) == new and all(Pa[k] == Pb[k] for k in Pa)
Eb = X.parse_par_full(X.read_lines(dq)); assert len(Eb) == c + 1 and Eb[:c] == Ea
print(new, c + 1, Eb[-1]["polyRefs"], [(r["from"], r["to"], r["name"], r["colorIndex"]) for r in Eb[-1]["dateRanges"]])
package("zhao229c", [(dp, sp, "125/110: new POL %d (Handan siege)" % new), (dq, sq, "125/110: new entry %d, Qin - Army from -229.4" % (c + 1))])
