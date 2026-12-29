"""User's retimed -229 Dardanian sequence, plus the march of Antigonus III into occupied Paeonia.  Package dard229r."""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from par_pol_range_edit import X, locate_par, par_set_ranges, locate_pol, pol_set_ranges
from event_package import package, EXP
M = r"C:\My stuff\mapper"; sq = M + r"\polareas\130\PAR018.ASC"; sp = M + r"\pols\130\POL018.PRN"
pk = open(os.path.join(HERE, "rome229_package.py"), encoding="utf-8").read()
exec(pk[pk.index("def read_par(p):"):pk.index("files, info = [], {}")])
lines, tail = read_par(sq); Ea = X.parse_par_full(X.read_lines(sq)); c = len(Ea); assert c == max(e["entryIndex"] for e in Ea)
def ranges(e): return [r[:4] for r in locate_par(lines)[e]["ranges"]]
def retime(e, old, new, name):
    global lines
    cur = ranges(e); k = [i for i, r in enumerate(cur) if (r[0], r[1]) == old and name in r[2]]; assert len(k) == 1, (e, cur)
    cur[k[0]] = (new[0], new[1], cur[k[0]][2], cur[k[0]][3]); lines = par_set_ranges(lines, e, cur)
retime(333, (-229.9, -229.8), (-229.9, -229.5), "Dardani")
retime(334, (-229.9, -229.8), (-229.8, -229.7), "Demetrius II")
retime(284, (-229.8, -229.6), (-229.7, -229.5), "Dardani")
for e in (337, 338, 339):      # Paeonia passes at -229.6 instead of -229.7
    cur = ranges(e); n = 0
    for i, (a, b, nm, col) in enumerate(cur):
        if b == -229.7: cur[i] = (a, -229.6, nm, col); n += 1
        elif a == -229.7: cur[i] = (-229.6, b, nm, col); n += 1
    assert n == 2, (e, cur); lines = par_set_ranges(lines, e, cur)
i0 = next(i for i, l in enumerate(lines) if l.strip()); lines[i0] = lines[i0].replace(b"%d" % c, b"%d" % (c + 1), 1)
lines += [b" %d " % (c + 1), b"   1", b" 1 ", b"-229.5   ,   -229.3", b"Kingdom of Macedonia - Army of Antigonus III", b"37", b" 1 ", b"   1323  ,  0"]
dq = EXP + r"\PAR018_130_dard229r_draft.ASC"; open(dq, "wb").write(b"\r\n".join(lines) + b"\r\n" + tail)
Eb = X.parse_par_full(X.read_lines(dq)); changed = sorted(a["entryIndex"] for a, b in zip(Ea, Eb) if a != b)
assert len(Eb) == c + 1 and changed == [284, 333, 334, 337, 338, 339], changed
for e in Eb:
    if e["entryIndex"] in changed or e["entryIndex"] > c: print(e["entryIndex"], [(r["from"], r["to"], r["name"][:45]) for r in e["dateRanges"][-2:]])

raw = open(sp, "rb").read(); end = b"\r\n\x1a" if raw.endswith(b"\x1a") else b"\r\n"
body = raw.rstrip(b"\x1a").rstrip(b"\r\n").split(b"\r\n"); Pa = X.parse_cst_pol_full(X.read_lines(sp))
for p in (297, 388, 389, 391, 392):
    cur = [(a, b) for a, b, _ in locate_pol(body)[p]["ranges"]]
    new = [(a if a != -229.7 else -229.6, b if b != -229.7 else -229.6) for a, b in cur]; assert new != cur, (p, cur)
    body = pol_set_ranges(body, p, new); print("POL", p, cur[1:], "->", new[1:])
dp = EXP + r"\POL018_130_dard229r_draft.PRN"; open(dp, "wb").write(b"\r\n".join(body) + end)
Pb = X.parse_cst_pol_full(X.read_lines(dp)); assert len(Pb) == len(Pa) and sorted(k for k in Pa if Pa[k] != Pb[k]) == [297, 388, 389, 391, 392]
assert all(Pa[k]["points"] == Pb[k]["points"] for k in Pa)
package("dard229r", [(dq, sq, "130/018: retimed %s, new #%d Antigonus III" % (changed, c + 1)), (dp, sp, "130/018: border dates -229.7 -> -229.6")])

plan = []
def cell(book, sheet, a, row, col, old, new): plan.append(dict(book=book, sheet=sheet, a=a, row=row, cell=col, old=old, new=new, when=dict(col="A", value=str(a))))
T = ("ancient index.xlsx", "transients"); A = ("animation actions.xlsx", "data")
for a, col, old, new in ((6225, "D", "-229.9", "-229.8"), (6225, "E", "-229.8", "-229.7"), (6226, "E", "-229.8", "-229.5"), (6227, "D", "-229.8", "-229.7"), (6227, "E", "-229.6", "-229.5")):
    cell(*T, a, a + 1, col, old, new)
desc = "exp of Antigonus III into occupied Paeonia"
for col, v in [("A", "6228"), ("B", "12/29/2026"), ("C", "lysimakhos0284_1"), ("D", "-229.5"), ("E", "-229.3"), ("F", desc), ("G", "130/18"), ("H", "323"), ("I", str(c + 1))]:
    plan.append(dict(book=T[0], sheet=T[1], a=6228, row=6229, cell=col, old="", new=v, when=dict(col=col, value="")))
for col, v in [("B", "12/29/2026"), ("C", "-229.5"), ("D", "lysimakhos0284_1"), ("F", "-229.3"), ("G", "130/18")]:
    cell(*A, 13229, 13230, col, "", v)
json.dump(plan, open(EXP + r"\sheets_dard229r.json", "w"), indent=1)
