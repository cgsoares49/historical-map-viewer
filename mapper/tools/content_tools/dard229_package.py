r"""-229 Demetrius II marches north and is beaten by the Dardanians (no battle symbol: site unnamed).  Package dard229."""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from par_pol_range_edit import X, locate_par, par_set_ranges
from shapely.geometry import Polygon, box
from shapely.geometry.polygon import orient
from event_package import package, EXP
M = r"C:\My stuff\mapper"
def read_par(p):
    raw = open(p, "rb").read(); tail = b"\x1a" if raw.endswith(b"\x1a") else b""
    lines = (raw[:-1] if tail else raw).split(b"\r\n")
    while not lines[-1].strip(): lines.pop()
    return lines, tail
files = []
# shortened first stage of the Dardanian column (celts0280_1 = POL 326, cut at 41.52 N and rounded)
sp = M + r"\pols\130\POL018.PRN"; raw = open(sp, "rb").read(); end = b"\r\n\x1a" if raw.endswith(b"\x1a") else b"\r\n"
body = raw.rstrip(b"\x1a").rstrip(b"\r\n").split(b"\r\n"); Pa = X.parse_cst_pol_full(X.read_lines(sp)); n = int(body[0]); assert n == max(Pa) == len(Pa)
stub = Polygon(Pa[326]["points"]).buffer(0).difference(box(20, 40, 24, 41.52)).buffer(-0.07).buffer(0.07)
stub = max(getattr(stub, "geoms", [stub]), key=lambda g: g.area).simplify(0.004)
ring = [(round(x, 4), round(y, 4)) for x, y in orient(stub, -1.0).exterior.coords][:-1]
ring = [q for i, q in enumerate(ring) if q != ring[i-1]]; assert Polygon(ring).is_valid
new = n + 1
body[0] = body[0].replace(b"%d" % n, b"%d" % new, 1)
body += [b" 1             %d " % new, b" 1 ", b" -9999.0  ,   -9998.0", b"%d" % len(ring)] + [("%.4f , %.4f" % q).encode() for q in ring]
dp = EXP + r"\POL018_130_dard229_draft.PRN"; open(dp, "wb").write(b"\r\n".join(body) + end)
Pb = X.parse_cst_pol_full(X.read_lines(dp)); assert len(Pb) == new and all(Pa[k] == Pb[k] for k in Pa)
files.append((dp, sp, "130/018: NEW POL %d" % new))
dig = EXP + r"\dardani0229_1.txt"; open(dig, "w", newline="").write("%d\r\n" % len(ring) + "".join("%.4f , %.4f\r\n" % q for q in ring))
files.append((dig, M + r"\digin files\dardani0229_1.txt", "digin backup"))

sq = M + r"\polareas\130\PAR018.ASC"; lines, tail = read_par(sq); Ea = X.parse_par_full(X.read_lines(sq))
c = len(Ea); assert c == max(e["entryIndex"] for e in Ea)
refs = {e["entryIndex"]: [i for i, _ in e["polyRefs"]] for e in Ea}; assert refs[284] == [1326] and refs[277] == [1323]
cur = [r[:4] for r in locate_par(lines)[284]["ranges"]]; assert all(r[0] < -229.8 for r in cur), cur
lines = par_set_ranges(lines, 284, cur + [(-229.8, -229.6, "Dardani", 0)])
i0 = next(i for i, l in enumerate(lines) if l.strip()); lines[i0] = lines[i0].replace(b"%d" % c, b"%d" % (c + 2), 1)
# order matters: Demetrius after the Dardanian head so that he draws on top of it
for k, (pol, a, b, nm, col) in enumerate([(new, -229.9, -229.8, "Dardani", 0), (323, -229.9, -229.8, "Kingdom of Macedonia - Army of Demetrius II", 35)]):
    lines += [b" %d " % (c + 1 + k), b"   1", b" 1 ", b"%.1f   ,   %.1f" % (a, b), nm.encode(), b"%d" % col, b" 1 ", b"   %d  ,  0" % (1000 + pol)]
dq = EXP + r"\PAR018_130_dard229_draft.ASC"; open(dq, "wb").write(b"\r\n".join(lines) + b"\r\n" + tail)
Eb = X.parse_par_full(X.read_lines(dq)); changed = [a["entryIndex"] for a, b in zip(Ea, Eb) if a != b]
assert len(Eb) == c + 2 and changed == [284], changed
for e in Eb:
    if e["entryIndex"] == 284 or e["entryIndex"] > c: print(e["entryIndex"], [(r["from"], r["to"], r["name"], r["colorIndex"]) for r in e["dateRanges"]], e["polyRefs"])
files.append((dq, sq, "130/018: PAR changed [284], new %d, %d" % (c + 1, c + 2)))
package("dard229", files)

plan = []
T = ("ancient index.xlsx", "transients"); A = ("animation actions.xlsx", "data")
def row(book, sheet, a, cells):
    for col, v in [("A", str(a))] + cells: plan.append(dict(book=book, sheet=sheet, a=a, row=a + 1, cell=col, old="", new=v, when=dict(col=col, value="")))
today = "12/29/2026"
moves = [("lysimakhos0284_1", "-229.9", "-229.8", "rerun march of Demetrius II north against the Dardanians to near Stobi, where he is severely defeated (route, site and date a guess)", "323", c + 2),
         ("dardani0229_1", "-229.9", "-229.8", "Dardanian column comes down the Axius and meets Demetrius II near Stobi (guess; cut from the Brennus route)", str(new), c + 1),
         ("celts0280_1", "-229.8", "-229.6", "rerun Dardanians push on down the Axius past Demir Kapu after the defeat of Demetrius II (guess; reuses the Brennus route)", "326", 284)]
for k, (nm, a, b, d, pol, par) in enumerate(moves):
    row(*T, 6225 + k, [("B", today), ("C", nm), ("D", a), ("E", b), ("F", d), ("G", "130/18"), ("H", pol), ("I", str(par))])
    row(*A, 13224 + k, [("B", today), ("C", a), ("D", nm), ("E", d), ("F", b), ("G", "130/18")])
json.dump(plan, open(EXP + r"\sheets_dard229.json", "w"), indent=1)
