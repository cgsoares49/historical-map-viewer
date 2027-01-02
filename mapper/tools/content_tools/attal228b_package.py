"""-228: Hierax's retreat (POL 125/025 685) starts east of the battle; 'the Harpasus' battle symbol (CIT025 entry 68, ID 1053).  Package attal228b."""
import os, sys, pickle
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from par_pol_range_edit import X
from shapely.geometry import Polygon, box
from shapely.geometry.polygon import orient
from event_package import package, EXP
M = r"C:\My stuff\mapper"; sp = M + r"\pols\125\POL025.PRN"; src = M + r"\cities\125\CIT025.TXT"
g = Polygon(pickle.load(open(os.path.join(HERE, "attal228.pkl"), "rb"))["retreat"]).intersection(box(20, 30, 30, 45))
r = [(round(x, 4), round(y, 4)) for x, y in orient(g, -1.0).exterior.coords][:-1]
r = [q for i, q in enumerate(r) if q != r[i-1]]; assert Polygon(r).is_valid and min(x for x, y in r) > 28.41
Pa = X.parse_cst_pol_full(X.read_lines(sp))
raw = open(sp, "rb").read(); end = b"\r\n\x1a" if raw.endswith(b"\x1a") else b"\r\n"
body = raw.rstrip(b"\x1a").rstrip(b"\r\n").split(b"\r\n")
h = max(i for i, l in enumerate(body) if l.split() == [b"1", b"685"]); assert body[h+2].split()[0] == b"-9999.0"
body = body[:h+3] + [b"%d" % len(r)] + [("%.4f , %.4f" % q).encode() for q in r] + body[h+4+int(body[h+3]):]
dp = EXP + r"\POL025_125_attal228b_draft.PRN"; open(dp, "wb").write(b"\r\n".join(body) + end)
Pb = X.parse_cst_pol_full(X.read_lines(dp)); assert len(Pa) == len(Pb) and [k for k in Pa if Pa[k] != Pb[k]] == [685]
dg = EXP + r"\hierax0228_2a.txt"; open(dg, "w", newline="").write("%d\r\n" % len(r) + "".join("%.4f , %.4f\r\n" % q for q in r))
c = open(src, "rb").read(); assert c.startswith(b" 67\r\n") and c.endswith(b"\r\n\x1a") and b"1053" not in c
new = b" 68\r\n 1\r\n  -228.6  ,    -208.6\r\nthe Harpasus\r\n1053\r\n -1 \r\n   7 \r\n1\r\n28.356151\t37.80069\r\n"
dc = EXP + r"\CIT025_attal228b_draft.TXT"; open(dc, "wb").write(b" 68\r\n" + c[5:-1] + new + b"\x1a")
A = X.parse_cit_full(X.read_lines(src)); B = X.parse_cit_full(X.read_lines(dc))
assert len(B) == 68 and B[:67] == A[:67]; print(B[-1])
package("attal228b", [(dp, sp, "125/025: POL 685 retreat starts east of the battle"), (dg, M + r"\digin files\hierax0228_2a.txt", "digin backup"), (dc, src, "125/025: CIT entry 68 the Harpasus, ID 1053")])
