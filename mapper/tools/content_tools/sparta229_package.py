"""-229.5 Tegea, Mantineia, Orchomenus pass from Aetolia to Sparta; Athenaeum garrison -229.4..-224.3.  Package sparta229."""
import os, sys, pickle
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from par_pol_range_edit import X, locate_par, par_set_ranges, locate_pol, pol_set_ranges
from shapely.geometry import Polygon
from shapely.geometry.polygon import orient
from event_package import package, EXP
M = r"C:\My stuff\mapper"; sq = M + r"\polareas\125\PAR020.ASC"; sp = M + r"\pols\125\POL020.PRN"
pk = open(os.path.join(HERE, "rome229_package.py"), encoding="utf-8").read()
exec(pk[pk.index("def read_par(p):"):pk.index("files, info = [], {}")])

from shapely.geometry import Point
from shapely.affinity import scale
exec(open("agron232_layers.py", encoding="utf-8").read().split("def land_polys")[0])
T = TL[("125","020")]
def geo(i):
    r, _ = X.build_combined_ring(next(e for e in T["par_entries"] if e["entryIndex"] == i)["polyRefs"], T["cst_by_index"], T["pol_by_index"]); return X.ring_to_polygon(r, [0]).buffer(0)
circle = scale(Point(22.22, 37.27).buffer(1, 24), 0.041, 0.038)
circle = circle.intersection(geo(1121)); assert circle.geom_type == "Polygon" and circle.area > 0.99 * 3.14159 * 0.041 * 0.038
# POL: Athenaeum closed shape
raw = open(sp, "rb").read(); end = b"\r\n\x1a" if raw.endswith(b"\x1a") else b"\r\n"
body = raw.rstrip(b"\x1a").rstrip(b"\r\n").split(b"\r\n"); Pa = X.parse_cst_pol_full(X.read_lines(sp)); n = int(body[0]); assert n == max(Pa) == len(Pa)
ring = [(round(x, 5), round(y, 5)) for x, y in orient(circle, -1.0).exterior.coords][:-1]
ring = [q for i, q in enumerate(ring) if q != ring[i-1]]; assert Polygon(ring).is_valid
num = lambda v: ("%.5f" % v).rstrip("0").rstrip(".")
new = n + 1
body[0] = body[0].replace(b"%d" % n, b"%d" % new, 1)
body += [b"1             %d" % new, b"2", b"-9998.0  ,   -9997.0", b"-229.4  ,    -224.3", b"%d" % len(ring)] + [("%s , %s" % (num(x), num(y))).encode() for x, y in ring]
dp = EXP + r"\POL020_125_sparta229_draft.PRN"; open(dp, "wb").write(b"\r\n".join(body) + end)
Pb = X.parse_cst_pol_full(X.read_lines(dp)); assert len(Pb) == new and [k for k in Pa if Pa[k] != Pb[k]] == [] and len(Pb[new]["points"]) == len(ring)
# PAR
lines, tail = read_par(sq); Ea = X.parse_par_full(X.read_lines(sq)); c = len(Ea); assert c == max(e["entryIndex"] for e in Ea)
for e, oldname, name, col in ((517, "Aetolian League - Tegea", "Kingdom of Sparta - Tegea", 27),
                              (953, "Aetolian League - Mantineia", "Kingdom of Sparta - Mantineia", 28),
                              (1129, "Aetolian League - Orchomenus", "Kingdom of Sparta - Orchomenus", 18)):
    cur = [r[:4] for r in locate_par(lines)[e]["ranges"]]
    i = next(k for k, r in enumerate(cur) if r[2] == oldname and r[1] == -1.0 and r[0] < -229.5)
    a, b, nm, old = cur[i]
    lines = par_set_ranges(lines, e, cur[:i] + [(a, -229.5, nm, old), (-229.5, -1.0, name, col)] + cur[i+1:])
i0 = next(i for i, l in enumerate(lines) if l.strip()); lines[i0] = lines[i0].replace(b"%d" % c, b"%d" % (c + 1), 1)
lines += [b" %d " % (c + 1), b"   2", b" 1 ", b"-229.4   ,   -224.3", b"Kingdom of Sparta - Garrison", b"25", b" 1 ", b"   %d  ,  0" % (1000 + new)]
dq = EXP + r"\PAR020_125_sparta229_draft.ASC"; open(dq, "wb").write(b"\r\n".join(lines) + b"\r\n" + tail)
Eb = X.parse_par_full(X.read_lines(dq)); changed = sorted(a["entryIndex"] for a, b in zip(Ea, Eb) if a != b)
assert len(Eb) == c + 1 and changed == [517, 953, 1129] and Eb[-1]["areaType"] == 2, changed
for e in Eb:
    if e["entryIndex"] in changed or e["entryIndex"] > c: print(e["entryIndex"], e["areaType"], [(r["from"], r["to"], r["name"], r["colorIndex"]) for r in e["dateRanges"] if r["from"] < 0 and (r["to"] == -1 or r["to"] > -240)])
dg = EXP + r"\athenaeum.txt"; open(dg, "w", newline="").write("%d\r\n" % len(ring) + "".join("%s , %s\r\n" % (num(x), num(y)) for x, y in ring))
print("POL", new, "PAR", c + 1, "pts", len(ring))
# picture
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
G = {e: geo(e) for e in (517, 953, 1129, 1121, 771, 870, 185, 176, 1134, 663, 224, 763, 1095, 1130, 160)}
fig, ax = plt.subplots(figsize=(10, 10))
for e, g in G.items():
    col = "#e8a060" if e in (517, 953, 1129, 870, 185) else "#e3d49c" if e == 160 else "#c3dda5"
    for q in getattr(g, "geoms", [g]): ax.fill(*q.exterior.xy, color=col); ax.plot(*q.exterior.xy, "k", lw=.6)
ax.fill(*circle.exterior.xy, color="#b5521b"); ax.plot(*circle.exterior.xy, "k", lw=.8)
for nm, (u, v) in {"Tegea": (22.42, 37.455), "Mantinea": (22.39, 37.617), "Orchomenus": (22.31, 37.72), "Caphyae": (22.26, 37.78), "Megalopolis": (22.13, 37.40), "Athenaeum": (22.265, 37.265), "Sparta": (22.43, 37.075)}.items():
    ax.annotate(nm, (u, v), fontsize=10, weight="bold")
ax.set_xlim(21.85, 22.85); ax.set_ylim(36.95, 37.95); ax.set_aspect(1.26); ax.set_title("-229.4 to -224.3 (orange = Sparta, dark = garrison)")
plt.tight_layout(); plt.savefig(EXP + r"\sparta229_draft.png", dpi=100)
package("sparta229", [(dp, sp, "125/020: new POL %d (Athenaeum)" % new), (dq, sq, "125/020: #517, 953, 1129; new Type 2 #%d" % (c + 1)), (dg, M + r"\digin files\athenaeum.txt", "digin backup")])
