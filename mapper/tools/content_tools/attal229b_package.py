"""-229 Attalus v Hierax: heads of each pair of armies overlaid on the battle site (POL 679-682 redrawn).  Package attal229b."""
import os, sys, pickle
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from par_pol_range_edit import X
from shapely.geometry import Polygon
from shapely.geometry.polygon import orient
from event_package import package, EXP
M = r"C:\My stuff\mapper"; sp = M + r"\pols\125\POL025.PRN"
raw = open(sp, "rb").read(); end = b"\r\n\x1a" if raw.endswith(b"\x1a") else b"\r\n"
body = raw.rstrip(b"\x1a").rstrip(b"\r\n").split(b"\r\n"); Pa = X.parse_cst_pol_full(X.read_lines(sp)); assert len(Pa) == 682
cut = next(i for i, l in enumerate(body) if l.split() == [b"1", b"679"]); body = body[:cut]
shapes = pickle.load(open(os.path.join(HERE, "attal229.pkl"), "rb")); digin = []
for new, k, fn in ((679, "attalus_hp", "pergamon0229_1"), (680, "hierax_hp", "hierax0229_1"), (681, "attalus_koloe", "pergamon0229_2"), (682, "hierax_koloe", "hierax0229_2")):
    ring = [(round(x, 4), round(y, 4)) for x, y in orient(Polygon(shapes[k]), -1.0).exterior.coords][:-1]
    ring = [q for i, q in enumerate(ring) if q != ring[i-1]]; assert Polygon(ring).is_valid
    body += [b" 1             %d " % new, b" 1 ", b" -9999.0  ,   -9998.0", b"%d" % len(ring)] + [("%.4f , %.4f" % q).encode() for q in ring]
    dg = EXP + "\\" + fn + ".txt"; open(dg, "w", newline="").write("%d\r\n" % len(ring) + "".join("%.4f , %.4f\r\n" % q for q in ring)); digin.append((dg, M + r"\digin files\%s.txt" % fn, "digin backup"))
dp = EXP + r"\POL025_125_attal229b_draft.PRN"; open(dp, "wb").write(b"\r\n".join(body) + end)
Pb = X.parse_cst_pol_full(X.read_lines(dp)); assert len(Pb) == 682 and set(k for k in Pa if Pa[k] != Pb[k]) <= {679, 680, 681, 682}; print("changed", [k for k in Pa if Pa[k] != Pb[k]])
package("attal229b", [(dp, sp, "125/025: army shapes 679-682, heads on the battle sites")] + digin)
