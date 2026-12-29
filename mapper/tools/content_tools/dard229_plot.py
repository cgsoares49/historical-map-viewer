# -229 Demetrius II vs Dardanians: three map states (look only, writes one PNG)
exec(open("thess229_plot.py", encoding="utf-8").read().split("fig, ax")[0])
from shapely.geometry import Polygon, box
dard = Polygon(pts("130/18", 326)).buffer(0); dem = Polygon(pts("130/18", 323)).buffer(0)
stub = dard.difference(box(20, 40, 24, 41.52)).buffer(-0.07).buffer(0.07)
stub = max(getattr(stub, "geoms", [stub]), key=lambda g: g.area)
def put(a, g, c):
    x, y = zip(*g.exterior.coords); a.fill(x, y, color=c, alpha=.95); a.plot(x, y, color="black", lw=.5)
DC, MC = (192/255, 192/255, 112/255), "#d0402a"
fig, ax = plt.subplots(1, 3, figsize=(16, 6.5))
for a, (title, layers) in zip(ax, [("shows -229.8: the clash", [(stub, DC), (dem, MC)]),
                                   ("shows -229.7 and -229.6: Dardanians come on", [(dard, DC)]),
                                   ("after -229.6: gone (Paeonia turns Dardani)", [])]):
    base(a, 20.8, 23.6, 40.2, 42.4, N)
    for g, c in layers: put(a, g, c)
    a.set_title(title, fontsize=10)
plt.tight_layout(); plt.savefig(EXP + r"\dard229_draft.png", dpi=90)
