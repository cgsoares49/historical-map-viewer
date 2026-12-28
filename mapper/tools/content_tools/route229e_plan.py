exec(open("route229e_find.py",encoding="utf-8").read().split("rows = [")[0])
from shapely.geometry import Polygon
from shapely.ops import unary_union
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
J = lambda a, b: print(a, b, "join gap km: %.1f" % (Polygon(pts(*a)).distance(Polygon(pts(*b)))*95))
J(("130/18",71), ("130/12",377))
legs = [("A  -229.4 to -229.3  Postumius's army, Apollonia to Epidamnus (by land)", [("130/18",303)], "tab:red"),
        ("B  -229.3 to -229.2  consuls' fleet, Epidamnus to Issa and Pharos", [("130/18",71),("130/12",377)], "tab:blue"),
        ("C  -229.3 to -229.2  Teuta flees, Issa to Rhizon", [("130/12",871),("130/18",376)], "tab:green"),
        ("D  -229.2 to -229.1  Romans, Issa to Pharos", [("130/12",383)], "tab:purple"),
        ("E  -229.1 to -229.0  Postumius home, Apollonia to Brundisium", [("130/18",379)], "tab:orange")]
fig, ax = plt.subplots(figsize=(11, 10))
for g in LAND.geoms:
    x, y = zip(*g.exterior.coords); ax.fill(x, y, color="#e8e4c8"); ax.plot(x, y, color="#888866", lw=.4)
for nm, parts, c in legs:
    for i, (t, n) in enumerate(parts):
        q = pts(t, n); x, y = zip(*(q+[q[0]])); ax.fill(x, y, color=c, alpha=.6, label=nm if i == 0 else None)
for k, p in PL.items():
    ax.plot(*p, "ko", ms=3); ax.annotate(k, p, fontsize=9)
ax.set_xlim(15.6, 20.3); ax.set_ylim(40.2, 43.6); ax.set_aspect(1.34); ax.legend(loc="lower left", fontsize=9)
plt.tight_layout(); plt.savefig(EXP+r"\route229e_plan.png", dpi=90)
