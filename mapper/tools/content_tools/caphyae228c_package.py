r"""-228: Cleomenes' legs A, B, C (POL 125/020 1116-1118) rerouted west of Megalopolis.  Package caphyae228c."""
import os, sys, pickle
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from par_pol_range_edit import X
from event_package import package, EXP
from shapely.geometry import Polygon
from shapely.geometry.polygon import orient
M = r"C:\My stuff\mapper"; sp = M + r"\pols\125\POL020.PRN"
rings = pickle.load(open(os.path.join(HERE, "cleomenes228.pkl"), "rb"))
Pa = X.parse_cst_pol_full(X.read_lines(sp))
raw = open(sp, "rb").read(); end = b"\r\n\x1a" if raw.endswith(b"\x1a") else b"\r\n"
body = raw.rstrip(b"\x1a").rstrip(b"\r\n").split(b"\r\n"); dig = []
for key, pol, name in (("A", 1116, "sparta0228_1"), ("B", 1117, "sparta0228_2"), ("C", 1118, "sparta0228_3")):
    r = [(round(x, 4), round(y, 4)) for x, y in orient(Polygon(rings[key]), -1.0).exterior.coords][:-1]
    r = [q for i, q in enumerate(r) if q != r[i-1]]; assert Polygon(r).is_valid
    h = max(i for i, l in enumerate(body) if l.split() == [b"1", b"%d" % pol])
    assert body[h+2].split()[0] == b"-9999.0"; cnt = int(body[h+3])
    body = body[:h+3] + [b"%d" % len(r)] + [("%.4f , %.4f" % q).encode() for q in r] + body[h+4+cnt:]
    dg = EXP + "\\" + name + ".txt"; open(dg, "w", newline="").write("%d\r\n" % len(r) + "".join("%.4f , %.4f\r\n" % q for q in r))
    dig.append((dg, M + r"\digin files\%s.txt" % name, "digin backup"))
dp = EXP + r"\POL020_125_caphyae228d_draft.PRN"; open(dp, "wb").write(b"\r\n".join(body) + end)
Pb = X.parse_cst_pol_full(X.read_lines(dp)); assert len(Pa) == len(Pb) and {k for k in Pa if Pa[k] != Pb[k]} == {1116, 1117}
package("caphyae228d", [(dp, sp, "125/020: POL 1116-1118 rerouted")] + dig)
