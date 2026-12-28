r"""Paxos redraw (Acarnanians on the Illyrian side): replace POL 125/020 1104-1106 + 125/015 295, Acarnanian dates, battle point, digins.  Package paxos229b."""
import sys, os, pickle
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper")
import export_polity_polygons as X
X.DATA_DIR = r"C:\My stuff\mapper"
from shapely.geometry import Polygon, box
from shapely.geometry.polygon import orient
from event_package import package, EXP
M = r"C:\My stuff\mapper"
D = pickle.load(open(EXP + r"\paxos229_v4.pkl", "rb")); R = {k: [tuple(p) for p in v] for k, v in D["rings"].items()}
def piece(ring, bx):
    g = Polygon(ring).intersection(bx); assert g.geom_type == "Polygon", g.geom_type
    r = [(round(x, 4), round(y, 4)) for x, y in orient(g, -1.0).exterior.coords][:-1]
    return [q for i, q in enumerate(r) if q != r[i-1]]
ia, ib = piece(R["Illyrian"], box(15, 35, 20, 40)), piece(R["Illyrian"], box(20, 35, 25, 40))
chord = lambda r: sorted(q for q in r if q[0] == 20.0); assert chord(ia) == chord(ib) and len(chord(ia)) == 2, (chord(ia), chord(ib))
assert min(q[0] for k in ("Achaean", "Acarnanian") for q in R[k]) > 20
files = []
def block(pol, ring): return [b" 1             %d " % pol, b" 1 ", b" -9999.0  ,   -9998.0", b"%d" % len(ring)] + [("%.4f , %.4f" % q).encode() for q in ring]
def digin(nm, ring):
    f = EXP + "\\" + nm + ".txt"; open(f, "w", newline="").write("%d\r\n" % len(ring) + "".join("%.4f , %.4f\r\n" % q for q in ring))
    files.append((f, M + r"\digin files\%s.txt" % nm, "digin (replaced)"))
for lon, items in (("020", [(1104, "achaea0229_1", R["Achaean"]), (1105, "acarnania0229_1", R["Acarnanian"]), (1106, "illyria0229_3b", ib)]), ("015", [(295, "illyria0229_3a", ia)])):
    sp = M + r"\pols\125\POL%s.PRN" % lon; raw = open(sp, "rb").read(); end = b"\r\n\x1a" if raw.endswith(b"\x1a") else b"\r\n"
    body = raw.rstrip(b"\x1a").rstrip(b"\r\n").split(b"\r\n"); Pa = X.parse_cst_pol_full(X.read_lines(sp)); first = items[0][0]; assert max(Pa) == len(Pa) == items[-1][0]
    i = max(i for i, l in enumerate(body) if l.startswith(b" 1 ") and l.split() == [b"1", b"%d" % first]); body = body[:i]
    for pol, nm, ring in items: assert Polygon(ring).is_valid; body += block(pol, ring); digin(nm, ring)
    dp = EXP + r"\POL%s_125_paxos229b_draft.PRN" % lon; open(dp, "wb").write(b"\r\n".join(body) + end)
    Pb = X.parse_cst_pol_full(X.read_lines(dp)); assert sorted(Pa) == sorted(Pb) and all(Pa[k] == Pb[k] for k in Pa if k < first)
    assert all(len(Pb[p]["points"]) == len(r) for p, _, r in items)
    files.append((dp, sp, "125/%s: POL %s redrawn" % (lon, [p for p, _, _ in items])))
sq = M + r"\polareas\125\PAR020.ASC"; raw = open(sq, "rb").read(); lines = raw.split(b"\r\n"); Ea = X.parse_par_full(X.read_lines(sq))
i = max(i for i, l in enumerate(lines) if l.strip() == b"Acarnania - Naval expedition"); assert lines[i-1] == b"-229.6   ,   -229.4", lines[i-1]
lines[i-1] = b"-229.5   ,   -229.3"
dq = EXP + r"\PAR020_125_paxos229b_draft.ASC"; open(dq, "wb").write(b"\r\n".join(lines))
Eb = X.parse_par_full(X.read_lines(dq)); diff = [a["entryIndex"] for a, b in zip(Ea, Eb) if a != b]; assert len(Ea) == len(Eb) and diff == [1150], diff
files.append((dq, sq, "125/020: PAR 1150 dates -> -229.5..-229.3"))
sc = M + r"\cities\125\CIT020.TXT"; raw = open(sc, "rb").read(); old = b"20.1400\t39.3150\r\n\x1a"; assert raw.endswith(old) and b"Paxos (battle)" in raw[-150:]
bx, by = D["battle"]; dc = EXP + r"\CIT020_paxos229b_draft.TXT"; open(dc, "wb").write(raw[:-len(old)] + ("%.4f\t%.4f\r\n\x1a" % (bx, by)).encode())
files.append((dc, sc, "CIT020: Paxos battle point -> %.4f %.4f" % (bx, by)))
package("paxos229b", files); print("battle", bx, by)
