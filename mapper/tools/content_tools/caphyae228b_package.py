r"""-228 Cleomenes III's four legs and the Achaean march to Pallantium (new shapes); the three stand-in reruns removed.  Package caphyae228b."""
import os, sys, pickle
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from par_pol_range_edit import X, locate_par, par_set_ranges
from event_package import package, EXP
from shapely.geometry import Polygon
from shapely.geometry.polygon import orient
pk = open(os.path.join(HERE, "rome229_package.py"), encoding="utf-8").read()
exec(pk[pk.index("def read_par(p):"):pk.index("files, info = [], {}")])
M = r"C:\My stuff\mapper"; sp = M + r"\pols\125\POL020.PRN"; sq = M + r"\polareas\125\PAR020.ASC"
rings = pickle.load(open(os.path.join(HERE, "cleomenes228.pkl"), "rb"))
CLEO = ("Kingdom of Sparta - Army of Cleomenes III", 29); ACH = ("Achaean League - Army of Aristomachus", 28)
LEGS = (("A", "sparta0228_1", -228.9, -228.8, CLEO), ("B", "sparta0228_2", -228.7, -228.6, CLEO), ("C", "sparta0228_3", -228.6, -228.5, CLEO),
        ("D", "sparta0228_4", -228.5, -228.4, CLEO), ("ACH", "achaea0228_2", -228.5, -228.4, ACH))
Pa = X.parse_cst_pol_full(X.read_lines(sp)); n = max(Pa)
raw = open(sp, "rb").read(); end = b"\r\n\x1a" if raw.endswith(b"\x1a") else b"\r\n"
body = raw.rstrip(b"\x1a").rstrip(b"\r\n").split(b"\r\n"); assert int(body[0]) == n
body[0] = body[0].replace(b"%d" % n, b"%d" % (n + len(LEGS)), 1)
lines, tail = read_par(sq); Ea = X.parse_par_full(X.read_lines(sq)); c = len(Ea); assert c == max(e["entryIndex"] for e in Ea)
for e in (533, 877, 1138):
    cur = [r[:4] for r in locate_par(lines)[e]["ranges"]]; assert -228.7 < cur[-1][0] < -228.4, (e, cur[-1])
    lines = par_set_ranges(lines, e, cur[:-1])
i0 = next(i for i, l in enumerate(lines) if l.strip()); lines[i0] = lines[i0].replace(b"%d" % c, b"%d" % (c + len(LEGS)), 1)
dig = []
for j, (key, name, a, b, (nm, col)) in enumerate(LEGS):
    r = [(round(x, 4), round(y, 4)) for x, y in orient(Polygon(rings[key]), -1.0).exterior.coords][:-1]
    r = [q for i, q in enumerate(r) if q != r[i-1]]; assert Polygon(r).is_valid
    body += [b" 1             %d " % (n + 1 + j), b" 1 ", b" -9999.0  ,   -9998.0", b"%d" % len(r)] + [("%.4f , %.4f" % q).encode() for q in r]
    lines += [b" %d " % (c + 1 + j), b"   1", b" 1 ", ("%.1f   ,   %.1f" % (a, b)).encode(), nm.encode(), b"%d" % col, b" 1 ", b"   %d  ,  0" % (1000 + n + 1 + j)]
    dg = EXP + "\\" + name + ".txt"; open(dg, "w", newline="").write("%d\r\n" % len(r) + "".join("%.4f , %.4f\r\n" % q for q in r))
    dig.append((dg, M + r"\digin files\%s.txt" % name, "digin backup")); print(key, name, "POL", n + 1 + j, "PAR", c + 1 + j)
dp = EXP + r"\POL020_125_caphyae228b_draft.PRN"; open(dp, "wb").write(b"\r\n".join(body) + end)
dq = EXP + r"\PAR020_125_caphyae228b_draft.ASC"; open(dq, "wb").write(b"\r\n".join(lines) + b"\r\n" + tail)
Pb = X.parse_cst_pol_full(X.read_lines(dp)); assert len(Pb) == n + 5 and all(Pa[k] == Pb[k] for k in Pa)
Eb = X.parse_par_full(X.read_lines(dq)); A = {e["entryIndex"]: e for e in Ea}; B = {e["entryIndex"]: e for e in Eb}
assert len(Eb) == c + 5 and sorted(i for i in A if A[i] != B[i]) == [533, 877, 1138]
old = {e["entryIndex"]: e for e in X.parse_par_full(X.read_lines(EXP + r"\backup_ref_par.ASC"))} if os.path.exists(EXP + r"\backup_ref_par.ASC") else None
for i in (533, 877, 1138): print(i, [(r["from"], r["name"][-25:]) for r in B[i]["dateRanges"][-1:]])
package("caphyae228b", [(dp, sp, "125/020: 5 new march shapes"), (dq, sq, "125/020: 5 new entries; stand-in ranges on #533, 877, 1138 removed")] + dig)
