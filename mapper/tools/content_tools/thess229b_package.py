"""-229 Aetolians march into Thessaly; Thessaly, Perrhaebia and Achaea Phthiotis to the Aetolian League.  Package thess229b."""
import os, sys, json, pickle
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from par_pol_range_edit import X, locate_par, par_set_ranges, locate_pol, pol_set_ranges
from shapely.geometry import Polygon
from shapely.geometry.polygon import orient
from event_package import package, EXP
M = r"C:\My stuff\mapper"; sq = M + r"\polareas\125\PAR020.ASC"; sp = M + r"\pols\125\POL020.PRN"
pk = open(os.path.join(HERE, "rome229_package.py"), encoding="utf-8").read()
exec(pk[pk.index("def read_par(p):"):pk.index("files, info = [], {}")])
# POL: the march, and light the frontier with Macedonia / Magnesia
raw = open(sp, "rb").read(); end = b"\r\n\x1a" if raw.endswith(b"\x1a") else b"\r\n"
body = raw.rstrip(b"\x1a").rstrip(b"\r\n").split(b"\r\n"); Pa = X.parse_cst_pol_full(X.read_lines(sp)); n = int(body[0]); assert n == max(Pa) == len(Pa)
march = Polygon(pickle.load(open(os.path.join(HERE, "thess229b.pkl"), "rb")))
ring = [(round(x, 4), round(y, 4)) for x, y in orient(march, -1.0).exterior.coords][:-1]
ring = [q for i, q in enumerate(ring) if q != ring[i-1]]; assert Polygon(ring).is_valid
new = n + 1
body[0] = body[0].replace(b"%d" % n, b"%d" % new, 1)
body += [b" 1             %d " % new, b" 1 ", b" -9999.0  ,   -9998.0", b"%d" % len(ring)] + [("%.4f , %.4f" % q).encode() for q in ring]
LIT = [778, 775, 912, 783, 911, 780]
for p in LIT:
    cur = [(a, b) for a, b, _ in locate_pol(body)[p]["ranges"]]; assert cur[0] == (-9998.0, -9997.0) and all(b != -1.0 and b < -229.4 for a, b in cur), (p, cur)
    body = pol_set_ranges(body, p, cur + [(-229.4, -1.0)])
dp = EXP + r"\POL020_125_thess229b_draft.PRN"; open(dp, "wb").write(b"\r\n".join(body) + end)
Pb = X.parse_cst_pol_full(X.read_lines(dp)); assert len(Pb) == new and sorted(k for k in Pa if Pa[k] != Pb[k]) == sorted(LIT) and all(Pa[k]["points"] == Pb[k]["points"] for k in Pa)
# PAR: the four pieces, then the army at the physical end
lines, tail = read_par(sq); Ea = X.parse_par_full(X.read_lines(sq)); c = len(Ea); assert c == max(e["entryIndex"] for e in Ea)
FLIP = [583, 585, 833, 835]
for e in FLIP:
    cur = [r[:4] for r in locate_par(lines)[e]["ranges"]]; a, b, nm, col = cur[-1]
    assert b == -1.0 and a < -229.4 and nm.startswith("Kingdom of Macedonia"), (e, cur[-1])
    lines = par_set_ranges(lines, e, cur[:-1] + [(a, -229.4, nm, col), (-229.4, -1.0, "Aetolian League - Thessaly", 17)])
i0 = next(i for i, l in enumerate(lines) if l.strip()); lines[i0] = lines[i0].replace(b"%d" % c, b"%d" % (c + 1), 1)
lines += [b" %d " % (c + 1), b"   1", b" 1 ", b"-229.6   ,   -229.4", b"Aetolian League - Army", b"4", b" 1 ", b"   %d  ,  0" % (1000 + new)]
dq = EXP + r"\PAR020_125_thess229b_draft.ASC"; open(dq, "wb").write(b"\r\n".join(lines) + b"\r\n" + tail)
Eb = X.parse_par_full(X.read_lines(dq)); changed = sorted(a["entryIndex"] for a, b in zip(Ea, Eb) if a != b)
assert len(Eb) == c + 1 and changed == FLIP, changed
for e in Eb:
    if e["entryIndex"] in FLIP or e["entryIndex"] > c: print(e["entryIndex"], [(r["from"], r["to"], r["name"], r["colorIndex"]) for r in e["dateRanges"][-2:]])
dg = EXP + r"\aetolia0229_1.txt"; open(dg, "w", newline="").write("%d\r\n" % len(ring) + "".join("%.4f , %.4f\r\n" % q for q in ring))
package("thess229b", [(dp, sp, "125/020: new POL %d; lines %s lit from -229.4" % (new, LIT)), (dq, sq, "125/020: PAR changed %s, new %d" % (FLIP, c + 1)), (dg, M + r"\digin files\aetolia0229_1.txt", "digin backup")])
plan = []
def row(book, sheet, a, cells):
    for col, v in [("A", str(a))] + cells: plan.append(dict(book=book, sheet=sheet, a=a, row=a + 1, cell=col, old="", new=v, when=dict(col=col, value="")))
T = ("ancient index.xlsx", "transients"); A = ("animation actions.xlsx", "data"); today = "12/29/2026"
d1 = "Aetolians march from Lamia into Thessaly in revolt from Macedonia (route and date a guess)"
d2 = "Thessaly, Perrhaebia and Achaea Phthiotis pass from Macedonia to the Aetolian League; Magnesia and Demetrias stay Macedonian (a guess)"
row(*T, 6229, [("B", today), ("C", "aetolia0229_1"), ("D", "-229.6"), ("E", "-229.4"), ("F", d1), ("G", "125/20"), ("H", str(new)), ("I", str(c + 1))])
row(*A, 13231, [("B", today), ("C", "-229.6"), ("D", "aetolia0229_1"), ("E", d1), ("F", "-229.4"), ("G", "125/20")])
row(*A, 13232, [("B", today), ("C", "-229.4"), ("E", d2), ("G", "125/20")])
json.dump(plan, open(EXP + r"\sheets_thess229b.json", "w"), indent=1)
