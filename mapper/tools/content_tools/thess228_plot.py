r"""-228 Antigonus III into Thessaly: proposal PNG only (reuse of march POL 765 north half + new Aetolian/Macedonian line)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from par_pol_range_edit import X
from shapely.geometry import Polygon, LineString, box
from shapely.ops import split, unary_union
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
M = r"C:\My stuff\mapper"; EXP = r"C:\My stuff\ClaudeTest\mapper\exports"
es = {e['entryIndex']: e for e in X.parse_par_full(X.read_lines(M + r"\polareas\125\PAR020.ASC"))}
pol = X.parse_cst_pol_full(X.read_lines(M + r"\pols\125\POL020.PRN"))
cst = X.parse_cst_pol_full(X.read_lines(M + r"\coasts\125\CST020.PRN"))
def area(n):
    q = []
    for ref, fl in es[n]['polyRefs']:
        src, i = (pol, ref - 1000) if ref >= 1000 else (cst, ref)
        p = src[i]['points']; q += p[::-1] if fl else p
    return Polygon(q).buffer(0)
big, phars, phth = area(835), area(583), area(585)
import pickle
trace = pickle.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "thess228_line.pkl"), "rb"))
d0 = (trace[0][0]-trace[1][0], trace[0][1]-trace[1][1]); L = (d0[0]**2+d0[1]**2)**.5
e0 = (trace[-1][0]-trace[-2][0], trace[-1][1]-trace[-2][1]); E = (e0[0]**2+e0[1]**2)**.5
line = LineString([(trace[0][0]+d0[0]/L*.03, trace[0][1]+d0[1]/L*.03)] + trace + [(trace[-1][0]+e0[0]/E*.01, trace[-1][1]+e0[1]/E*.01)])
parts = list(split(big, line).geoms)
west = unary_union([g for g in parts if g.representative_point().x < 22.0 and g.centroid.x < 22.0])
east = big.difference(west)
march = Polygon(pol[765]['points']).intersection(box(20, 39.33, 24, 41))
plt.figure(figsize=(11, 10))
for v in cst.values(): plt.plot(*zip(*v['points']), color="gray", lw=.7)
def fill(g, c, lab=None, a=.4):
    for z in getattr(g, 'geoms', [g]):
        plt.fill(*z.exterior.xy, color=c, alpha=a, label=lab); lab = None
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "hamilcar232_terrain.py"), encoding="utf-8").read(); M_ = M
exec(src[src.index("def contours(tile):"):src.index("W_, E_, S_, N_, C_")])
for el, p in contours("020"): plt.plot(*zip(*p), color={152.: "#cbb", 305.: "#a87", 610.: "#754"}.get(el, "#532"), lw=.4)
fill(west, "purple", "stays Aetolian"); fill(phars, "purple"); fill(phth, "purple")
fill(east, "orange", "returns to Macedonia at -228.5")
fill(march, "red", "Antigonus' march -228.7..-228.5", .7)
plt.plot(*line.intersection(big).xy, "k--", lw=2, label="NEW border line")
for n, x, y in (("Tricca", 21.77, 39.555), ("Gomphi", 21.64, 39.45), ("Larissa", 22.42, 39.637), ("Pharsalus", 22.385, 39.295), ("Pherae", 22.754, 39.379), ("Phthiotic Thebes", 22.762, 39.273)):
    plt.plot(x, y, "ko", ms=4); plt.text(x + .02, y, n, fontsize=9)
plt.legend(loc="upper right"); plt.xlim(21.2, 23.2); plt.ylim(38.85, 40.15); plt.gca().set_aspect(1.3)
plt.savefig(EXP + r"\thess228_draft2.png", dpi=115, bbox_inches="tight")
print("march bounds", march.geom_type, [round(c, 2) for c in march.bounds])
