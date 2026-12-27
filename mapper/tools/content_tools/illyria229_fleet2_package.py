r"""-229 flotilla narrowed through the Corfu channel (replaces the applied illy229a shapes).  Drafts + copy_illy229b.ps1."""
import sys, os, pickle, filecmp
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper")
import export_polity_polygons as X
X.DATA_DIR = r"C:\My stuff\mapper"
from shapely.geometry import Polygon, box
from shapely.geometry.polygon import orient
from event_package import package, EXP
M = r"C:\My stuff\mapper"
full = Polygon(pickle.load(open(EXP + r"\illyria229_fleet2.pkl", "rb"))); assert full.is_valid and full.bounds[2] < 20
for lon, band in (("018", "130"), ("015", "125"), ("020", "125")):     # canonical must be exactly what illy229a installed
    for k, ext, sub in (("POL", "PRN", "pols"), ("PAR", "ASC", "polareas")):
        assert filecmp.cmp(M + r"\%s\%s\%s%s.%s" % (sub, band, k, lon, ext), EXP + r"\%s%s_%s_illy229a_draft.%s" % (k, lon, band, ext), False), (k, band, lon)
def pol_cut_last(lon, band, pol):
    sp = M + r"\pols\%s\POL%s.PRN" % (band, lon); raw = open(sp, "rb").read(); assert raw.endswith(b"\r\n\x1a")
    body = raw[:-1].split(b"\r\n")[:-1]; Pa = X.parse_cst_pol_full(X.read_lines(sp)); assert max(Pa) == len(Pa) == pol
    i = max(i for i, l in enumerate(body) if l.startswith(b" 1 ") and l.split() == [b"1", b"%d" % pol])
    return sp, body[:i], Pa
files, got = [], 0.0
for suf, band, lon, pol, bx in (("a", "130", "018", 377, box(15, 40, 20, 45)), ("b", "125", "015", 293, box(15, 35, 20, 40))):
    g = full.intersection(bx); parts = [p for p in getattr(g, "geoms", [g]) if p.geom_type == "Polygon" and p.area > 1e-6]
    assert len(parts) == 1 and not parts[0].interiors; got += parts[0].area
    ring = [(round(x, 4), round(y, 4)) for x, y in orient(parts[0], -1.0).exterior.coords][:-1]
    ring = [q for i, q in enumerate(ring) if q != ring[i-1]]; assert Polygon(ring).is_valid
    sp, body, Pa = pol_cut_last(lon, band, pol)
    body += [b" 1             %d " % pol, b" 1 ", b" -9999.0  ,   -9998.0", b"%d" % len(ring)] + [("%.4f , %.4f" % q).encode() for q in ring]
    dp = EXP + r"\POL%s_%s_illy229b_draft.PRN" % (lon, band); open(dp, "wb").write(b"\r\n".join(body) + b"\r\n\x1a")
    Pb = X.parse_cst_pol_full(X.read_lines(dp)); assert sorted(Pb) == sorted(Pa) and all(Pa[k] == Pb[k] for k in Pa if k != pol)
    dn = EXP + r"\illyria0229_1%s.txt" % suf; open(dn, "w", newline="").write("%d\r\n" % len(ring) + "".join("%.4f , %.4f\r\n" % q for q in ring))
    files += [(dp, sp, "%s/%s: POL %d narrowed" % (band, lon, pol)), (dn, M + r"\digin files\illyria0229_1%s.txt" % suf, "digin backup")]
assert abs(got - full.area) < 1e-6
# 125/020: the little tip piece is no longer needed
sp, body, Pa = pol_cut_last("020", "125", 1104); body[0] = body[0].replace(b"1104", b"1103", 1)
dp = EXP + r"\POL020_125_illy229b_draft.PRN"; open(dp, "wb").write(b"\r\n".join(body) + b"\r\n\x1a")
Pb = X.parse_cst_pol_full(X.read_lines(dp)); assert len(Pb) == 1103 and all(Pa[k] == Pb[k] for k in Pb)
sq = M + r"\polareas\125\PAR020.ASC"; raw = open(sq, "rb").read(); tail = b"\x1a" if raw.endswith(b"\x1a") else b""
lines = (raw[:-1] if tail else raw).split(b"\r\n")
while not lines[-1].strip(): lines.pop()
Ea = X.parse_par_full(X.read_lines(sq)); assert Ea[-1]["entryIndex"] == 1149 and Ea[-1]["polyRefs"][0][0] == 2104
lines = lines[:max(i for i, l in enumerate(lines) if l.strip() == b"1149" and lines[i+1].strip() == b"1")]
i0 = next(i for i, l in enumerate(lines) if l.strip()); lines[i0] = lines[i0].replace(b"%d" % len(Ea), b"%d" % (len(Ea) - 1), 1)
dq = EXP + r"\PAR020_125_illy229b_draft.ASC"; open(dq, "wb").write(b"\r\n".join(lines) + b"\r\n" + tail)
assert X.parse_par_full(X.read_lines(dq)) == Ea[:-1] and int(X.read_lines(dq)[0]) == len(Ea) - 1
files += [(dp, sp, "125/020: POL 1104 removed"), (dq, M + r"\polareas\125\PAR020.ASC", "125/020: #1149 removed")]
package("illy229b", files)
