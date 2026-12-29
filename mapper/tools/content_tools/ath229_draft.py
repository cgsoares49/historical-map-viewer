exec(open("agron232_layers.py", encoding="utf-8").read().split("def land_polys")[0])
import pickle, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from shapely.geometry import Point
from shapely.affinity import scale
T = TL[("125","020")]; P = T["pol_by_index"]; E = {e["entryIndex"]: e for e in T["par_entries"]}
def geo(i):
    r, _ = X.build_combined_ring(E[i]["polyRefs"], T["cst_by_index"], P); return X.ring_to_polygon(r, [0]).buffer(0)
G = {i: geo(i) for i in (157, 288, 80, 78, 911, 200, 1088, 88, 89, 82)}
pir = G[911]; bx = pir.bounds; rx, ry = (bx[2]-bx[0])/2, (bx[3]-bx[1])/2
circle = scale(Point(24.022, 37.662).buffer(1, 24), 0.041, 0.038)
sun = circle.intersection(G[157]); sun = max(getattr(sun, "geoms", [sun]), key=lambda g: g.area)
pickle.dump(list(sun.exterior.coords), open("ath229_sunium.pkl", "wb")); print("Piraeus r", rx, ry, "Sunium area", sun.area, "pts", len(sun.exterior.coords), "Piraeus area", pir.area)
for n, p in {"Munychia": (23.655, 37.937), "Sunium temple": (24.024, 37.650)}.items(): print(n, "in Piraeus" if pir.contains(Point(p)) else "in Sunium" if sun.buffer(0.004).contains(Point(p)) else "outside", pir.distance(Point(p)))
def draw(a, i, c):
    for q in getattr(G[i], "geoms", [G[i]]): a.fill(*q.exterior.xy, color=c, lw=0); a.plot(*q.exterior.xy, "k", lw=.5)
fig, ax = plt.subplots(1, 2, figsize=(15, 7.5))
for a, (title, after) in zip(ax, [("-229.5 to -228.5", False), ("from -228.5", True)]):
    for i in (157, 288): draw(a, i, "#8fd0e8")
    for i in (80, 78): draw(a, i, "#8fd0e8" if after else "#9a7fc0")
    for i in (88, 89, 82): draw(a, i, "#9a7fc0")
    draw(a, 200, "#e3d49c"); draw(a, 1088, "#c3dda5")
    if not after:
        draw(a, 911, "#5b2d8e"); a.fill(*sun.exterior.xy, color="#5b2d8e"); a.plot(*sun.exterior.xy, "k", lw=.5)
    for n, (u, v) in {"Athens": (23.726, 37.976), "Piraeus": (23.645, 37.945), "Sunium": (24.022, 37.655), "Salamis": (23.45, 37.93), "Helena": (24.13, 37.70)}.items(): a.annotate(n, (u, v), fontsize=9, color="black", weight="bold")
    a.set_xlim(23.25, 24.25); a.set_ylim(37.55, 38.35); a.set_aspect(1.27); a.set_title(title)
plt.tight_layout(); plt.savefig(r"C:\My stuff\ClaudeTest\mapper\exports\athens229_draft.png", dpi=90)
