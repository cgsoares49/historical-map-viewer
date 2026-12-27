r"""-229 Helike fix (after helike229 was applied): new Oretani snake (Iberians dot -> battle dot), rout piece removed.  Drafts + copy_helike229b.ps1."""
import sys, os, pickle, filecmp
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper")
import export_polity_polygons as X
X.DATA_DIR = r"C:\My stuff\mapper"
from shapely.geometry import Polygon, Point
from event_package import package, EXP
M = r"C:\My stuff\mapper"
sp = M + r"\pols\125\POL355.PRN"; sq = M + r"\polareas\125\PAR355.ASC"
# canonical must still be exactly what helike229 installed
assert filecmp.cmp(sp, EXP + r"\POL355_125_helike229_draft.PRN", False) and filecmp.cmp(sq, EXP + r"\PAR355_125_helike229_draft.ASC", False), "canonical edited since helike229"
ring = [(round(a, 4), round(b, 4)) for a, b in pickle.load(open(EXP + r"\helike229_v2.pkl", "rb"))["oretani"]]
ring = [q for i, q in enumerate(ring) if i == 0 or q != ring[i-1]]
P = Polygon(ring); assert P.is_valid and P.contains(Point(-2.95, 38.3)) and P.contains(Point(-0.735, 38.095))
raw = open(sp, "rb").read(); body = raw[:-1].split(b"\r\n")[:-1]; Pa = X.parse_cst_pol_full(X.read_lines(sp)); assert max(Pa) == len(Pa) == 39
i38 = next(i for i, l in enumerate(body) if l.split() == [b"1", b"38"] and l.startswith(b" 1 "))
body = body[:i38] + [b" 1             38 ", b" 1 ", b" -9999.0  ,   -9998.0", b"%d" % len(ring)] + [("%.4f , %.4f" % q).encode() for q in ring]
body[0] = body[0].replace(b"39", b"38", 1)
dp = EXP + r"\POL355_125_helike229b_draft.PRN"; open(dp, "wb").write(b"\r\n".join(body) + b"\r\n\x1a")
raw = open(sq, "rb").read(); tail = b"\x1a" if raw.endswith(b"\x1a") else b""
lines = (raw[:-1] if tail else raw).split(b"\r\n")
while not lines[-1].strip(): lines.pop()
Ea = X.parse_par_full(X.read_lines(sq)); assert Ea[-1]["entryIndex"] == 50 and Ea[-1]["polyRefs"][0][0] == 1039
i50 = max(i for i, l in enumerate(lines) if l.strip() == b"50" and lines[i+1].strip() == b"1"); lines = lines[:i50]
i0 = next(i for i, l in enumerate(lines) if l.strip()); lines[i0] = lines[i0].replace(b"%d" % len(Ea), b"%d" % (len(Ea) - 1), 1)
dq = EXP + r"\PAR355_125_helike229b_draft.ASC"; open(dq, "wb").write(b"\r\n".join(lines) + b"\r\n" + tail)
Eb = X.parse_par_full(X.read_lines(dq)); Pb = X.parse_cst_pol_full(X.read_lines(dp))
assert Eb == Ea[:-1] and int(X.read_lines(dq)[0]) == len(Eb) and sorted(Pb) == list(range(1, 39)) and all(Pa[k] == Pb[k] for k in range(1, 38)) and len(Pb[38]["points"] if "points" in Pb[38] else ring) == len(ring)
dn = EXP + r"\oretani0229_1.txt"; open(dn, "w", newline="").write("%d\r\n" % len(ring) + "".join("%.4f , %.4f\r\n" % q for q in ring))
package("helike229b", [(dp, sp, "125/355: POL 38 = new Oretani shape, POL 39 (rout) removed"),
                       (dq, sq, "125/355: rout entry #50 removed"),
                       (dn, M + r"\digin files\oretani0229_1.txt", "digin backup: new Oretani shape")])
print("points", len(ring))
