# Dardanian east border run to the Macedonia / Thrace / Odrysia meeting point (look only)
exec(open("horn_find.py", encoding="utf-8").read().split("for key, i, n, g in AR:")[0])
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from shapely.ops import unary_union
from shapely.geometry import Polygon
G = {i: g for key, i, n, g in AR if key[1] == "018"}
# meeting point: vertices of Thrace that lie on both Odrysia and Macedonia
mac = unary_union([G[248], G[247]])
tp = [(round(x,4), round(y,4)) for x, y in G[249].exterior.coords if G[246].distance(Point(x,y)) < 0.01 and mac.distance(Point(x,y)) < 0.01]
print("meeting", tp); T = min(tp)
wedge = Polygon([(22.2924,42.4766),(22.3334,42.4703),(22.40,42.60),(23.0,42.3),T,(22.65,41.62)]).intersection(mac).difference(G[246])
wedge = Polygon([(22.2924,42.4766),(22.3334,42.4703),(22.45,42.55),(T[0]+.05,T[1]+.1),T,(22.65,41.62),(22.4,42.1)]).intersection(mac)
print("added km2 %.0f: from #247 %.0f, from #248 %.0f" % (wedge.area*111*82.5, wedge.intersection(G[247]).area*111*82.5, wedge.intersection(G[248]).area*111*82.5))
fig, ax = plt.subplots(figsize=(11, 10))
def put(g, c, a=1, lw=.5):
    for q in getattr(g, "geoms", [g]):
        x, y = zip(*q.exterior.coords); ax.fill(x, y, color=c, alpha=a, lw=0); ax.plot(x, y, color="#555544", lw=lw)
for key, i, n, g in AR:
    put(g, "#d8c0d8" if "Odrys" in n else "#b8a080" if "Thrace" in n else "#34708f" if "Dardan" in n else "#e8e4a8")
    if "Dardan" not in n and i in (246,247,248,249,216):
        p = g.intersection(box(22.0,41.2,23.8,42.7)).representative_point(); ax.text(p.x, p.y, "%s %d" % (n, i), fontsize=8, ha="center")
put(wedge, "#34708f", .55, 2)
ax.plot(*T, "ro", ms=8); ax.annotate("meeting point", T, fontsize=9, color="red", xytext=(5,5), textcoords="offset points")
ax.plot([22.3334,22.69,22.65],[42.4703,42.13,41.62], "r--", lw=1.5); ax.annotate("shorter option: stop at 22.69, 42.13", (22.69,42.13), fontsize=8, color="red")
ax.text(22.05, 42.0, "Dardania now", color="white", ha="center"); ax.text(22.3, 41.3, "southern piece\n(returns -229.3)", color="white", ha="center", fontsize=8)
ax.set_xlim(21.6, 23.8); ax.set_ylim(41.0, 42.8); ax.set_aspect(1.34)
plt.tight_layout(); plt.savefig(EXP + r"\dard279_horn.png", dpi=110)
