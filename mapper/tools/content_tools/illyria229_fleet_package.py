r"""-229 Illyrian flotilla Rhizon - Epidamnus - off Corcyra (tiles 130/018, 125/015, 125/020).  Drafts + copy_illy229a.ps1."""
import sys, os, pickle
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper")
import export_polity_polygons as X
X.DATA_DIR = r"C:\My stuff\mapper"
from shapely.geometry import Polygon, box
from shapely.geometry.polygon import orient
from event_package import package, EXP
M = r"C:\My stuff\mapper"
A, B, NAME, COL = -229.7, -229.6, "Illyrian Kingdom - Naval expedition", 12
full = Polygon(pickle.load(open(EXP + r"\illyria229_fleet.pkl", "rb"))); assert full.is_valid
tiles = [("a", "130", "018", box(15, 40, 20, 45)), ("b", "125", "015", box(15, 35, 20, 40)), ("c", "125", "020", box(20, 35, 25, 40))]
files, got = [], 0.0
for suf, band, lon, bx in tiles:
    g = full.intersection(bx); parts = [p for p in getattr(g, "geoms", [g]) if p.geom_type == "Polygon" and p.area > 1e-6]
    assert len(parts) == 1 and not parts[0].interiors, (lon, [p.area for p in parts]); got += parts[0].area
    ring = [(round(x, 4), round(y, 4)) for x, y in orient(parts[0], -1.0).exterior.coords][:-1]
    ring = [q for i, q in enumerate(ring) if q != ring[i-1]]; assert Polygon(ring).is_valid
    sp = M + r"\pols\%s\POL%s.PRN" % (band, lon); raw = open(sp, "rb").read(); assert raw.endswith(b"\r\n\x1a")
    body = raw[:-1].split(b"\r\n"); 
    while not body[-1].strip(): body.pop()
    Pa = X.parse_cst_pol_full(X.read_lines(sp)); cnt = int(body[0]); assert cnt == max(Pa) == len(Pa), (lon, cnt, max(Pa), len(Pa))
    pol = cnt + 1; body[0] = body[0].replace(b"%d" % cnt, b"%d" % pol, 1)
    body += [b" 1             %d " % pol, b" 1 ", b" -9999.0  ,   -9998.0", b"%d" % len(ring)] + [("%.4f , %.4f" % q).encode() for q in ring]
    dp = EXP + r"\POL%s_%s_illy229a_draft.PRN" % (lon, band); open(dp, "wb").write(b"\r\n".join(body) + b"\r\n\x1a")
    sq = M + r"\polareas\%s\PAR%s.ASC" % (band, lon); raw = open(sq, "rb").read(); tail = b"\x1a" if raw.endswith(b"\x1a") else b""
    lines = (raw[:-1] if tail else raw).split(b"\r\n")
    while not lines[-1].strip(): lines.pop()
    Ea = X.parse_par_full(X.read_lines(sq)); assert int(X.read_lines(sq)[0]) == len(Ea), lon; lab = max(e["entryIndex"] for e in Ea) + 1
    i0 = next(i for i, l in enumerate(lines) if l.strip()); lines[i0] = lines[i0].replace(b"%d" % len(Ea), b"%d" % (len(Ea) + 1), 1)
    lines += [b" %d " % lab, b"   1", b" 1 ", b"%.1f   ,   %.1f" % (A, B), NAME.encode(), b"%d" % COL, b" 1 ", b"   %d  ,  0" % (1000 + pol)]
    dq = EXP + r"\PAR%s_%s_illy229a_draft.ASC" % (lon, band); open(dq, "wb").write(b"\r\n".join(lines) + b"\r\n" + tail)
    Eb = X.parse_par_full(X.read_lines(dq)); Pb = X.parse_cst_pol_full(X.read_lines(dp))
    assert Eb[:len(Ea)] == Ea and len(Eb) == len(Ea) + 1 and Eb[-1]["polyRefs"][0][0] == 1000 + pol and len(Pb) == len(Pa) + 1 and all(Pa[k] == Pb[k] for k in Pa)
    dn = EXP + r"\illyria0229_1%s.txt" % suf; open(dn, "w", newline="").write("%d\r\n" % len(ring) + "".join("%.4f , %.4f\r\n" % q for q in ring))
    files += [(dp, sp, "%s/%s: NEW POL %d" % (band, lon, pol)), (dq, sq, "%s/%s: NEW #%d naval expedition" % (band, lon, lab)),
              (dn, M + r"\digin files\illyria0229_1%s.txt" % suf, "digin backup")]
    print(band, lon, "POL", pol, "PAR", lab, "pts", len(ring))
assert abs(got - full.area) < 1e-6
package("illy229a", files)
