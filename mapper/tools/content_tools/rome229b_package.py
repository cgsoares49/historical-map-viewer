r"""-229 Romans: close gap off Locri, stay off south Corcyra, all Roman dates +0.1.  Package rome229b (on top of applied rome229)."""
import os, re
HERE = os.path.dirname(os.path.abspath(__file__))
# helpers (snake, land, reused shapes) from the plan script; helpers (read_par, clean, pieces) from the first package
exec(open(os.path.join(HERE, "rome229_plan.py"), encoding="utf-8").read().split("import pickle")[0])
import pickle, math
from shapely.geometry import box, Point
from shapely.geometry.polygon import orient
from par_pol_range_edit import locate_par, par_set_ranges
from event_package import package
src = open(os.path.join(HERE, "rome229_plan.py"), encoding="utf-8").read()
exec(src[src.index("KX = 111.32"):src.index("a195 = P")])
pk = open(os.path.join(HERE, "rome229_package.py"), encoding="utf-8").read()
exec(pk[pk.index("def clean(g):"):pk.index("west, east =")])
exec(pk[pk.index("def read_par(p):"):pk.index("files, info = [], {}")])
M = r"C:\My stuff\mapper"
ION = snake([(16.25,38.12),(16.75,38.12),(17.6,38.5),(18.7,39.0),(19.55,39.22),(19.98,39.27),(20.175,39.33),(20.20,39.42),(20.15,39.52),(19.95,39.61)], 4.2)
corfu = [g for g in LAND.geoms if g.contains(Point(19.82, 39.6))][0]
harbor = Point(19.93, 39.62).buffer(0.05)
print("overlap with Corfu away from harbor: %.6f" % Polygon(ION).intersection(corfu).difference(harbor).area,
      "gap to reused 195: %s" % (not Polygon(ION).intersects(Polygon(P[("125","015",195)]))))
west, east = pieces(ION, box(15, 35, 20, 40)), pieces(ION, box(20, 35, 25, 40))
assert len(west) == 2 and len(east) == 1, (len(west), len(east))
(ia, ic), ib = west, east[0]
files = []
def pol_replace(band, lon, repl, names):
    sp = M + r"\pols\%s\POL%s.PRN" % (band, lon); raw = open(sp, "rb").read(); L = raw.split(b"\r\n")
    Pa = X.parse_cst_pol_full(X.read_lines(sp))
    for num, ring in repl.items():
        old = Pa[num]["points"]; txt = [("%.4f , %.4f" % tuple(q)).encode() for q in old]
        hits = [i for i in range(len(L)) if L[i:i+len(txt)] == txt and L[i-1].strip() == b"%d" % len(txt)]
        assert len(hits) == 1, (num, hits); i = hits[0]
        L[i-1:i+len(txt)] = [b"%d" % len(ring)] + [("%.4f , %.4f" % q).encode() for q in ring]
    dp = EXP + r"\POL%s_%s_rome229b_draft.PRN" % (lon, band); open(dp, "wb").write(b"\r\n".join(L))
    Pb = X.parse_cst_pol_full(X.read_lines(dp)); assert len(Pb) == len(Pa) and all(Pa[k] == Pb[k] for k in Pa if k not in repl)
    assert all(len(Pb[k]["points"]) == len(repl[k]) for k in repl)
    files.append((dp, sp, "%s/%s: reshaped POL %s" % (band, lon, sorted(repl))))
    for num, ring in repl.items():
        f = EXP + "\\" + names[num] + ".txt"; open(f, "w", newline="").write("%d\r\n" % len(ring) + "".join("%.4f , %.4f\r\n" % q for q in ring))
        files.append((f, M + r"\digin files\%s.txt" % names[num], "digin backup"))
pol_replace("125", "015", {296: ia, 297: ic}, {296: "rome0229_1a", 297: "rome0229_1c"})
pol_replace("125", "020", {1107: ib}, {1107: "rome0229_1b"})
def move(old, new):
    def fn(cur):
        assert sum(1 for r in cur if (r[0], r[1]) == old) == 1, cur
        return [(new[0], new[1], r[2], r[3]) if (r[0], r[1]) == old else r for r in cur]
    return fn
def corcyra(cur):
    assert any(r[2] == "Greek City State - Corcyra" and r[0] == -229.3 for r in cur), cur
    return [(a, -229.2, n, c) if (a, b) == (-229.4, -229.3) else (-229.2, b, n, c) if n == "Greek City State - Corcyra" else (a, b, n, c) for a, b, n, c in cur]
leg1 = move((-229.4, -229.3), (-229.3, -229.2)); leg2 = move((-229.3, -229.2), (-229.2, -229.1)); siege = move((-229.4, -229.2), (-229.4, -229.1))
def do(band, lon, ranges):
    sq = M + r"\polareas\%s\PAR%s.ASC" % (band, lon); lines, tail = read_par(sq); Ea = X.parse_par_full(X.read_lines(sq))
    for ent, fn in ranges.items():
        lines = par_set_ranges(lines, ent, fn([r[:4] for r in locate_par(lines)[ent]["ranges"]]))
    dq = EXP + r"\PAR%s_%s_rome229b_draft.ASC" % (lon, band); open(dq, "wb").write(b"\r\n".join(lines) + b"\r\n" + tail)
    Eb = X.parse_par_full(X.read_lines(dq)); changed = sorted(a["entryIndex"] for a, b in zip(Ea, Eb) if a != b)
    assert len(Eb) == len(Ea) and changed == sorted(ranges), (band, lon, changed)
    files.append((dq, sq, "%s/%s: dates on %s" % (band, lon, changed)))
do("130", "012", {510: leg1})
do("125", "015", {222: leg1, 331: leg1, 332: leg1, 333: leg2, 69: siege, 8: corcyra})
do("125", "020", {1152: leg1, 5: corcyra})
do("130", "018", {329: leg2, 330: leg2, 328: siege})
package("rome229b", files)
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
fig, ax = plt.subplots(1, 2, figsize=(14, 7))
for a, bx in zip(ax, [(16.0, 16.7, 37.9, 38.45), (19.5, 20.5, 39.1, 39.75)]):
    for g in LAND.geoms:
        x, y = zip(*g.exterior.coords); a.fill(x, y, color="#e8e4c8"); a.plot(x, y, color="#888866", lw=.6)
    for ring, c in ((P[("125","015",195)], "tab:red"), (ION, "tab:blue")):
        x, y = zip(*(list(ring)+[ring[0]])); a.fill(x, y, color=c, alpha=.55)
    a.set_xlim(*bx[:2]); a.set_ylim(*bx[2:]); a.set_aspect(1.28)
plt.tight_layout(); plt.savefig(EXP + r"\rome229b_look.png", dpi=80)
