r"""-228: trimmed copy of the Epidamnus-Apollonia march (POL 130/018 #303) starting inside the winter army (#302).  PNG only."""
import os, sys, pickle, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from par_pol_range_edit import X
from shapely.geometry import Polygon, box, Point
from shapely import affinity
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
M = r"C:\My stuff\mapper"; EXP = r"C:\My stuff\ClaudeTest\mapper\exports"
d = X.parse_cst_pol_full(X.read_lines(M + r"\pols\130\POL018.PRN"))
march, army, fleet = (Polygon(d[i]["points"]) for i in (303, 302, 379))
cut = army.centroid.y
south = march.intersection(box(19, 40, 21, cut))
s = march.intersection(box(19, cut - .001, 21, cut + .001)); w, _, e, _ = s.bounds
k = math.cos(math.radians(cut))
cap = affinity.scale(Point((w + e) / 2, cut).buffer((e - w) / 2, 4), 1, k, origin=((w + e) / 2, cut))
link = south.union(cap).simplify(.004)
assert link.geom_type == "Polygon"
pickle.dump(list(link.exterior.coords)[:-1], open(EXP + r"\rome228_link.pkl", "wb"))
plt.figure(figsize=(7, 8))
for v in X.parse_cst_pol_full(X.read_lines(M + r"\coasts\130\CST018.PRN") if os.path.exists(M + r"\coasts\130\CST018.PRN") else []).values():
    plt.plot(*zip(*v["points"]), color="gray", lw=.6)
for g, c, lab in ((army, "red", "winter army (to -228.7)"), (link, "blue", "NEW march -228.7..-228.6"), (fleet, "green", "fleet home -228.6..-228.5")):
    plt.fill(*g.exterior.xy, alpha=.45, color=c, label=lab)
for n, x, y in (("Epidamnus", 19.45, 41.32), ("Apollonia", 19.47, 40.72)):
    plt.plot(x, y, "ko"); plt.text(x, y, "  " + n)
plt.legend(loc="upper right"); plt.xlim(19.0, 20.2); plt.ylim(40.5, 41.45); plt.gca().set_aspect(1.32)
plt.savefig(EXP + r"\rome228_link.png", dpi=120, bbox_inches="tight")
