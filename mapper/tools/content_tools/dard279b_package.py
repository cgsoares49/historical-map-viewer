"""Close the gap at the Dardania / Macedonia / Odrysia corner (POL 381, 387, 388).  Package dard279b."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from par_pol_range_edit import X, locate_pol, pol_set_ranges
from event_package import package, EXP
M = r"C:\My stuff\mapper"; sp = M + r"\pols\130\POL018.PRN"
raw = open(sp, "rb").read(); end = b"\r\n\x1a" if raw.endswith(b"\x1a") else b"\r\n"
body = raw.rstrip(b"\x1a").rstrip(b"\r\n").split(b"\r\n"); Pa = X.parse_cst_pol_full(X.read_lines(sp))
R4 = lambda n: [(round(x, 4), round(y, 4)) for x, y in Pa[n]["points"]]
def set_points(pol, pts):
    global body
    at = locate_pol(body)[pol]["ranges"][-1][2] + 1; old = int(body[at])
    body = body[:at] + [b"%d" % len(pts)] + [("%.4f , %.4f" % q).encode() for q in pts] + body[at + 1 + old:]
a = R4(381); i = a.index((22.3445, 42.6304)); j = a.index((22.19, 42.4986)); assert j - i < 45
ring = a[:i] + [(22.3444, 42.6302), (22.34, 42.5623), (22.3334, 42.4703), (22.2924, 42.4766), (22.271, 42.4799), (22.1903, 42.4986)] + a[j+1:]
set_points(381, ring)
assert R4(387)[0] == (22.3323, 42.5115); set_points(387, [(22.3334, 42.4703), (22.2924, 42.4766)])
body = pol_set_ranges(body, 387, [(-9998.0, -9997.0), (-229.7, -1.0)])      # before -229.7 the old line #297 draws this
e = R4(388); assert e[0] == (22.2671, 42.4808) and e[1] == (22.2924, 42.4766); set_points(388, e[1:])
m = R4(384); assert (22.271, 42.4799) in m; set_points(384, [q for q in m if q != (22.271, 42.4799)])    # hairline tongue west of the corner
dp = EXP + r"\POL018_130_dard279b_draft.PRN"; open(dp, "wb").write(b"\r\n".join(body) + end)
Pb = X.parse_cst_pol_full(X.read_lines(dp)); changed = [k for k in Pa if Pa[k] != Pb[k]]
assert len(Pa) == len(Pb) and changed == [381, 384, 387, 388], changed
from shapely.geometry import Polygon; assert Polygon(ring).is_valid
d = EXP + r"\dardan0279_1.txt"; open(d, "w", newline="").write("%d\r\n" % len(ring) + "".join("%.4f , %.4f\r\n" % q for q in ring))
package("dard279b", [(dp, sp, "130/018: POL 381, 384, 387, 388 (corner gap)"), (d, M + r"\digin files\dardan0279_1.txt", "digin backup")])
