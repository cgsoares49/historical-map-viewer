r"""-228 Aratus/Cleomenes/Aristomachus: proposal PNG only (reused POL 125/020 194 trimmed, 447, 682, 815)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from par_pol_range_edit import X
from shapely.geometry import Polygon, Point, box
from shapely import affinity
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
M = r"C:\My stuff\mapper"; EXP = r"C:\My stuff\ClaudeTest\mapper\exports"
pol = X.parse_cst_pol_full(X.read_lines(M + r"\pols\125\POL020.PRN")); cst = X.parse_cst_pol_full(X.read_lines(M + r"\coasts\125\CST020.PRN"))
aratus = Polygon(pol[194]["points"]).buffer(0).intersection(box(21, 37.74, 24, 39))
aratus = aratus.union(affinity.scale(Point(22.275, 37.755).buffer(.036), 1.26, 1))
legs = [("1. Aratus takes Caphyae  -228.8..-228.7", [(aratus, "blue")], True),
        ("2. Cleomenes: Methydrium, Argolid  -228.6..-228.5", [(Polygon(pol[447]["points"]), "red")], False),
        ("3. Stand-off at Pallantium  -228.5..-228.4", [(Polygon(pol[815]["points"]), "blue"), (Polygon(pol[1093]["points"]), "red")], False)]
towns = (("Sicyon", 22.72, 37.98), ("Caphyae", 22.27, 37.76), ("Methydrium", 22.17, 37.65), ("Argos", 22.72, 37.63), ("Pallantium", 22.33, 37.47), ("Tegea", 22.42, 37.46), ("Megalopolis", 22.13, 37.40), ("Sparta", 22.43, 37.07))
fig, axs = plt.subplots(1, 3, figsize=(18, 7.5))
for ax, (title, shapes, garrison) in zip(axs, legs):
    for v in cst.values(): ax.plot(*zip(*v["points"]), color="gray", lw=.7)
    for g, c in shapes:
        for z in getattr(g, "geoms", [g]): ax.fill(*z.exterior.xy, alpha=.5, color=c)
    if garrison:
        ax.fill(*affinity.scale(Point(22.27, 37.76).buffer(.04), 1.26, 1).exterior.xy, fill=False, ec="blue", lw=2)
    for n, x, y in towns: ax.plot(x, y, "ko", ms=3); ax.text(x + .015, y, n, fontsize=8)
    ax.set_title(title, fontsize=11); ax.set_xlim(21.85, 23.05); ax.set_ylim(36.95, 38.1); ax.set_aspect(1.26)
plt.savefig(EXP + r"\caphyae228_draft.png", dpi=95, bbox_inches="tight")
