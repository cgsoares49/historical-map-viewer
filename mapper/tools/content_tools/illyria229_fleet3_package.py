r"""-229 flotilla: end shifted west, clear of the mainland (125/015 POL 293 only).  Drafts + copy_illy229c.ps1."""
import sys, os, pickle, filecmp
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper")
import export_polity_polygons as X
X.DATA_DIR = r"C:\My stuff\mapper"
from shapely.geometry import Polygon, box
from shapely.geometry.polygon import orient
from event_package import package, EXP
M = r"C:\My stuff\mapper"
full = Polygon(pickle.load(open(EXP + r"\illyria229_fleet2.pkl", "rb"))); assert full.is_valid
def piece(bx):
    g = full.intersection(bx); parts = [p for p in getattr(g, "geoms", [g]) if p.geom_type == "Polygon" and p.area > 1e-6]; assert len(parts) == 1
    ring = [(round(x, 4), round(y, 4)) for x, y in orient(parts[0], -1.0).exterior.coords][:-1]
    return [q for i, q in enumerate(ring) if q != ring[i-1]]
files = []
for suf, band, lon, pol, bx in (("a", "130", "018", 377, box(15, 40, 20, 45)), ("b", "125", "015", 293, box(15, 35, 20, 40))):
    sp = M + r"\pols\%s\POL%s.PRN" % (band, lon); assert filecmp.cmp(sp, EXP + r"\POL%s_%s_illy229b_draft.PRN" % (lon, band), False), lon
    ring = piece(bx); assert Polygon(ring).is_valid
    raw = open(sp, "rb").read(); body = raw[:-1].split(b"\r\n")[:-1]; Pa = X.parse_cst_pol_full(X.read_lines(sp)); assert max(Pa) == len(Pa) == pol
    i = max(i for i, l in enumerate(body) if l.startswith(b" 1 ") and l.split() == [b"1", b"%d" % pol])
    body = body[:i] + [b" 1             %d " % pol, b" 1 ", b" -9999.0  ,   -9998.0", b"%d" % len(ring)] + [("%.4f , %.4f" % q).encode() for q in ring]
    dp = EXP + r"\POL%s_%s_illy229c_draft.PRN" % (lon, band); open(dp, "wb").write(b"\r\n".join(body) + b"\r\n\x1a")
    Pb = X.parse_cst_pol_full(X.read_lines(dp)); assert sorted(Pb) == sorted(Pa) and all(Pa[k] == Pb[k] for k in Pa if k != pol)
    dn = EXP + r"\illyria0229_1%s.txt" % suf; open(dn, "w", newline="").write("%d\r\n" % len(ring) + "".join("%.4f , %.4f\r\n" % q for q in ring))
    files += [(dp, sp, "%s/%s: POL %d end off the mainland" % (band, lon, pol)), (dn, M + r"\digin files\illyria0229_1%s.txt" % suf, "digin backup")]
    print(lon, "points", len(ring))
package("illy229c", files)
