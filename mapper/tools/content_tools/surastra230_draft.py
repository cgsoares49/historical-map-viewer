r"""Surastra out of Maurya -230.5 (Linn Atlas). PNG only, reads canonical data."""
import sys, pickle, math
sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper"); sys.stdout.reconfigure(encoding="utf-8")
import export_polity_polygons as X
X.DATA_DIR = r"C:\My stuff\mapper"
import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image
from scipy import ndimage
import contourpy
from shapely.geometry import Polygon, Point
from shapely.ops import unary_union
E = r"C:\My stuff\ClaudeTest\mapper\exports"; DATE = -230.0
im = Image.open(r"C:\My stuff\HISTORY\downloaded maps\03C BC\India\Linn Atlas 230 BC.png").convert("RGB"); k = im.width / 2576
CP = {"Dwarka point": ((322, 418), (68.97, 22.24)), "Bharuch": ((872, 507), (72.99, 21.70)), "Ujjain": ((1278, 335), (75.78, 23.18)),
      "Sopara": ((893, 882), (72.80, 19.41)), "Vidisha": ((1590, 227), (77.81, 23.52)), "south coast (Diu)": ((585, 645), (70.98, 20.71))}
P = np.array([[550 * k + x / 2, 620 * k + y / 2, 1] for (x, y), _ in CP.values()]); G = np.array([g for _, g in CP.values()])
A = np.linalg.lstsq(P, G, rcond=None)[0]
print("georef residual km:", {n: int(r) for n, r in zip(CP, np.hypot(*((P @ A - G) * [103, 111]).T))})
a = np.array(im).astype(int); r_, g_, b_ = a[..., 0], a[..., 1], a[..., 2]
cream = (r_ > 225) & (g_ > 220) & (b_ > 185) & (b_ < 215) & (r_ - b_ > 22)
box_ = np.zeros_like(cream); box_[int(700 * k):int(860 * k), int(650 * k):int(880 * k)] = True
m = ndimage.binary_closing(cream & box_, iterations=15); m = ndimage.binary_fill_holes(m)
lab, n = ndimage.label(m); m = lab == 1 + np.argmax(ndimage.sum(m, lab, range(1, n + 1)))
c = max(contourpy.contour_generator(z=np.pad(m, 1).astype(float)).lines(0.5), key=len)
atlas = Polygon([tuple(np.array([x - 1, y - 1, 1]) @ A) for x, y in c]).buffer(0).simplify(0.03)
km = lambda s: s.area * 111.32 * 110.57 * math.cos(math.radians(22.5))

ents = []
for lo in ("065", "070", "075"):
    T = X.load_tile("110", lo)
    for e in T["par_entries"]:
        if e["areaType"] not in (1, 2): continue
        d = [d for d in e["dateRanges"] if d["from"] <= DATE < d["to"]]
        if not d or X.is_transient(e["polyRefs"], T["pol_by_index"]): continue
        try:
            ring, _ = X.build_combined_ring(e["polyRefs"], T["cst_by_index"], T["pol_by_index"]); s = X.ring_to_polygon(ring, [0]).buffer(0)
        except Exception: continue
        sau = sorted({(x["from"], x["to"], x["name"]) for x in e["dateRanges"] if "aurash" in x["name"] or "uras" in x["name"]})
        ents.append(("110/" + lo, e["entryIndex"], d[0]["name"], s, sau))
print("atlas Surastra %.0f km2" % km(atlas))
for t, i, n, s, sau in ents:
    if sau or km(s.intersection(atlas)) > 300:
        print("%s #%d %s area %.0f in-atlas %.0f | ever: %s" % (t, i, n, km(s), km(s.intersection(atlas)), sau[:3]))
pickle.dump(dict(atlas=atlas, ents=ents), open(E + r"\surastra230.pkl", "wb"))
def polys(g): return [p for p in getattr(g, "geoms", [g]) if p.geom_type == "Polygon"]
fig, ax = plt.subplots(figsize=(14, 10), dpi=110)
for t, i, n, s, sau in ents:
    fc = "#f4a460" if n.startswith("Maurya") else "#dddddd"
    for p in polys(s): ax.fill(*p.exterior.xy, fc=fc, ec="#666666", lw=0.6)
    if sau:
        for p in polys(s): ax.fill(*p.exterior.xy, fc="none", ec="#a06020", lw=1.4, hatch="//")
    q = s.representative_point()
    if 68 < q.x < 75 and 20 < q.y < 25: ax.text(q.x, q.y, "%s #%d\n%s" % (t, i, n[:26]), fontsize=7, ha="center", bbox=dict(fc="white", ec="none", alpha=.75))
for p in polys(atlas): ax.plot(*p.exterior.xy, c="#c00000", lw=2, label="Atlas 230 BC Surastra")
ax.set_xlim(68, 75.5); ax.set_ylim(20, 25); ax.set_aspect(1.08); ax.legend(loc="lower left")
ax.set_title("Surastra -230: MAPPER at -230 (hatched = areas once named Saurashtra), Atlas outline red")
fig.tight_layout(); fig.savefig(E + r"\surastra230_draft.png")
