r"""-228: march POL 130/018 #396 extended west into the fleet's head.  Package rome228c."""
import os, sys, pickle
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from par_pol_range_edit import X
from event_package import package, EXP
from shapely.geometry import Polygon
from shapely.geometry.polygon import orient
M = r"C:\My stuff\mapper"; sp = M + r"\pols\130\POL018.PRN"
ring = [(round(x, 4), round(y, 4)) for x, y in orient(Polygon(pickle.load(open(EXP + r"\rome228_link.pkl", "rb"))), -1.0).exterior.coords][:-1]
ring = [q for j, q in enumerate(ring) if q != ring[j-1]]; assert Polygon(ring).is_valid
raw = open(sp, "rb").read(); end = b"\r\n\x1a" if raw.endswith(b"\x1a") else b"\r\n"
body = raw.rstrip(b"\x1a").rstrip(b"\r\n").split(b"\r\n"); Pa = X.parse_cst_pol_full(X.read_lines(sp))
k = max(i for i, l in enumerate(body) if l.split() == [b"1", b"396"]); assert max(Pa) == 396
body = body[:k+3] + [b"%d" % len(ring)] + [("%.4f , %.4f" % q).encode() for q in ring]
dp = EXP + r"\POL018_130_rome228c_draft.PRN"; open(dp, "wb").write(b"\r\n".join(body) + end)
Pb = X.parse_cst_pol_full(X.read_lines(dp)); assert len(Pb) == len(Pa) and [i for i in Pa if Pa[i] != Pb[i]] == [396]
assert Pb[396]["dateRanges"] == Pa[396]["dateRanges"] and len(Pb[396]["points"]) == len(ring)
dg = EXP + r"\rome0228_1.txt"; open(dg, "w", newline="").write("%d\r\n" % len(ring) + "".join("%.4f , %.4f\r\n" % q for q in ring))
package("rome228c", [(dp, sp, "130/018: POL #396 reshaped to join the fleet"), (dg, M + r"\digin files\rome0228_1.txt", "digin backup")])
