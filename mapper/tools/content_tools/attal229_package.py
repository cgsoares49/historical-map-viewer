"""-229 Attalus v Hierax: four armies; Hellespontine Phrygia (-229.5) and Lydia (-229.2) to Pergamon.  Package attal229."""
import os, sys, pickle
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from par_pol_range_edit import X, locate_par, par_set_ranges
from shapely.geometry import Polygon
from shapely.geometry.polygon import orient
from event_package import package, EXP
M = r"C:\My stuff\mapper"
pk = open(os.path.join(HERE, "rome229_package.py"), encoding="utf-8").read()
exec(pk[pk.index("def read_par(p):"):pk.index("files, info = [], {}")])
par = lambda a, b: M + r"\polareas\%s\PAR%s.ASC" % (a, b)
# POL 125/025: four transient army shapes
sp = M + r"\pols\125\POL025.PRN"
raw = open(sp, "rb").read(); end = b"\r\n\x1a" if raw.endswith(b"\x1a") else b"\r\n"
body = raw.rstrip(b"\x1a").rstrip(b"\r\n").split(b"\r\n"); Pa = X.parse_cst_pol_full(X.read_lines(sp)); n = int(body[0]); assert n == max(Pa) == len(Pa)
AT = ("Pergamon - Army of Attalus", 2); HX = ("Kingdom of Antiochus Hierax - Army of Antiochus Hierax", 6)
ARMIES = [("attalus_hp", "pergamon0229_1", -229.7, -229.4) + AT, ("hierax_hp", "hierax0229_1", -229.6, -229.5) + HX,
          ("attalus_koloe", "pergamon0229_2", -229.4, -229.1) + AT, ("hierax_koloe", "hierax0229_2", -229.3, -229.2) + HX]
shapes = pickle.load(open(os.path.join(HERE, "attal229.pkl"), "rb")); digin = []; pols = []
for k, fn, a, b, nm, col in ARMIES:
    ring = [(round(x, 4), round(y, 4)) for x, y in orient(Polygon(shapes[k]), -1.0).exterior.coords][:-1]
    ring = [q for i, q in enumerate(ring) if q != ring[i-1]]; assert Polygon(ring).is_valid
    new = int(body[0].split()[-1]) + 1
    body[0] = body[0].replace(b"%d" % (new - 1), b"%d" % new, 1)
    body += [b" 1             %d " % new, b" 1 ", b" -9999.0  ,   -9998.0", b"%d" % len(ring)] + [("%.4f , %.4f" % q).encode() for q in ring]
    pols.append(new)
    dg = EXP + "\\" + fn + ".txt"; open(dg, "w", newline="").write("%d\r\n" % len(ring) + "".join("%.4f , %.4f\r\n" % q for q in ring)); digin.append((dg, M + r"\digin files\%s.txt" % fn, "digin backup"))
dp = EXP + r"\POL025_125_attal229_draft.PRN"; open(dp, "wb").write(b"\r\n".join(body) + end)
Pb = X.parse_cst_pol_full(X.read_lines(dp)); assert len(Pb) == n + 4 and all(Pa[k] == Pb[k] for k in Pa)
files = [(dp, sp, "125/025: new POL %s (armies)" % pols)]
# PAR: handovers on three tiles; the armies at the physical end of 125/025
for tile, areas in ((("125", "025"), {10: -229.5, 11: -229.5, 750: -229.5, 752: -229.5, 753: -229.2, 21: -229.2, 22: -229.2, 30: -229.2}), (("125", "030"), {328: -229.5}), (("130", "024"), {10: -229.5, 395: -229.5, 401: -229.5})):
    sq = par(*tile); lines, tail = read_par(sq); Ea = X.parse_par_full(X.read_lines(sq)); c = len(Ea); assert c == max(e["entryIndex"] for e in Ea)
    for e, d in areas.items():
        cur = [r[:4] for r in locate_par(lines)[e]["ranges"]]
        want = "Kingdom of Antiochus Hierax" + ("" if e in (21, 22, 30) else " - Lydia" if d == -229.2 else " - Hellespontine")
        i = next(k for k, r in enumerate(cur) if r[0] == -237.5 and r[1] == -1.0 and r[2].startswith(want))
        a, b, nm, col = cur[i]
        lines = par_set_ranges(lines, e, cur[:i] + [(a, d, nm, col), (d, -1.0, "Pergamon", 0)] + cur[i+1:])
    added = []
    if tile == ("125", "025"):
        for i, ((k, fn, a, b, nm, col), p) in enumerate(zip(ARMIES, pols)):
            i0 = next(j for j, l in enumerate(lines) if l.strip()); lines[i0] = lines[i0].replace(b"%d" % (c + i), b"%d" % (c + i + 1), 1)
            lines += [b" %d " % (c + i + 1), b"   1", b" 1 ", ("%.1f   ,   %.1f" % (a, b)).encode(), nm.encode(), b"%d" % col, b" 1 ", b"   %d  ,  0" % (1000 + p)]
            added.append(c + i + 1)
    dq = EXP + r"\PAR%s_%s_attal229_draft.ASC" % (tile[1], tile[0]); open(dq, "wb").write(b"\r\n".join(lines) + b"\r\n" + tail)
    Eb = X.parse_par_full(X.read_lines(dq)); changed = sorted(a["entryIndex"] for a, b in zip(Ea, Eb) if a != b); assert all(a["entryIndex"] == b["entryIndex"] for a, b in zip(Ea, Eb))
    assert len(Eb) == c + len(added) and changed == sorted(areas), (tile, changed)
    for e in Eb:
        if e["entryIndex"] in areas or e["entryIndex"] > c: print(tile[0], tile[1], e["entryIndex"], [(r["from"], r["to"], r["name"][-32:], r["colorIndex"]) for r in e["dateRanges"] if r["from"] > -240 and r["from"] < -200])
    files.append((dq, sq, "%s/%s: PAR %s to Pergamon%s" % (tile[0], tile[1], sorted(areas), ", new %s" % added if added else "")))
print("POL", pols)
package("attal229", files + digin)
