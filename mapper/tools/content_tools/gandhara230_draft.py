r"""-230 Gandhara out of Maurya (Linn Atlas 230 frame). PNG draft only, reads canonical data, writes exports/gandhara230_draft.png."""
import sys, pickle
sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper"); sys.stdout.reconfigure(encoding='utf-8')
import export_polity_polygons as X
X.DATA_DIR = r"C:\My stuff\mapper"
import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image
from scipy import ndimage
from shapely.geometry import Polygon, Point
from shapely.ops import unary_union

DATE = -229.9
im = Image.open(r"C:\My stuff\HISTORY\downloaded maps\03C BC\India\Linn Atlas 230 BC.png").convert("RGB")
k = im.width / 2576
# control points: (x, y) in nw.png crop -> lon, lat (city dots, coordinates from memory)
CP = {"Kapisi": ((648, 170), (69.31, 34.97)), "Pushkalavati": ((903, 291), (71.75, 34.17)), "Taxila": ((1052, 295), (72.82, 33.75)),
      "Sagala": ((1265, 450), (74.53, 32.50)), "Kandahar": ((212, 567), (65.71, 31.61)), "Kalsi": ((1598, 676), (77.85, 30.53)),
      "Indraprastha": ((1552, 874), (77.25, 28.61)), "Ahichchhatra": ((1744, 901), (79.13, 28.37)), "Mathura": ((1611, 1022), (77.67, 27.49))}
full = lambda x, y: (400 * k + x / 1.6, 80 * k + y / 1.6)    # nw.png = original-pixel crop x1.6
P = np.array([[*full(*p), 1] for p, _ in CP.values()]); G = np.array([g for _, g in CP.values()])
A = np.linalg.lstsq(P, G, rcond=None)[0]
res = np.hypot(*((P @ A - G) * [93, 111]).T)
print("georef residual km:", {n: int(r) for n, r in zip(CP, res)}, "median %.0f" % np.median(res))
tr = lambda x, y: tuple(np.array([x, y, 1]) @ A)

# yellow block
a = np.array(im).astype(int)
r_, g_, b_ = a[..., 0], a[..., 1], a[..., 2]
m = (r_ > 140) & (g_ > 0.70 * r_) & (g_ < 0.86 * r_) & (b_ < 0.42 * r_)    # hue test: the title gradient darkens the top
box_ = np.zeros_like(m); box_[int(40 * k):int(480 * k), int(600 * k):int(1250 * k)] = True
m &= box_
# join the pieces split by the label text / title bar, then fill holes
pad = 60
m = ndimage.binary_closing(np.pad(m, pad), structure=np.ones((3, 3)), iterations=40)[pad:-pad, pad:-pad]
m = ndimage.binary_fill_holes(m)
lab, n = ndimage.label(m)
m = lab == 1 + np.argmax(ndimage.sum(m, lab, range(1, n + 1)))
import contourpy
c = max(contourpy.contour_generator(z=np.pad(m, 1).astype(float)).lines(0.5), key=len)
atlas = Polygon([tr(x - 1, y - 1) for x, y in c]).buffer(0).simplify(0.04)

# MAPPER at DATE
ents = []
for la in ("120", "125"):
    for lo in ("060", "065", "070", "075"):
        T = X.load_tile(la, lo)
        for e in T["par_entries"]:
            if e["areaType"] not in (1, 2): continue
            d = [d for d in e["dateRanges"] if d["from"] <= DATE < d["to"]]
            if not d or d[0]["name"].upper() == "UNKNOWN" or X.is_transient(e["polyRefs"], T["pol_by_index"]): continue
            try:
                ring, _ = X.build_combined_ring(e["polyRefs"], T["cst_by_index"], T["pol_by_index"])
                g = X.ring_to_polygon(ring, [0]).buffer(0)
            except Exception: continue
            ents.append((la + "/" + lo, e["entryIndex"], d[0]["name"], g))
M = unary_union([g for *_, n, g in ents if n.startswith("Maurya")])
km = lambda g: g.area * 111.32 * 110.57 * np.cos(np.radians(33.8))
print("atlas block %.0f km2 | inside Maurya %.0f" % (km(atlas), km(atlas.intersection(M))))
for t, i, n, g in ents:
    ov = km(g.intersection(atlas))
    if ov > 500: print("  %s #%d %s overlap %.0f of %.0f" % (t, i, n, ov, km(g)))
pickle.dump(dict(atlas=atlas, ents=ents), open(r"C:\My stuff\ClaudeTest\mapper\exports\gandhara230.pkl", "wb"))

take = [(t, i) for t, i, n, g in ents if n.startswith("Maurya") and km(g.intersection(atlas)) > 0.5 * km(g)]
G_ = unary_union([g for t, i, n, g in ents if (t, i) in take])
print("PROPOSAL whole entries:", take, "area %.0f | atlas-not-taken %.0f | taken-outside-atlas %.0f | pieces %d" % (km(G_), km(atlas.intersection(M).difference(G_)), km(G_.difference(atlas)), len(getattr(G_.buffer(0.002), "geoms", [0]))))
print("Kapisi/Pushkalavati/Taxila in:", [G_.contains(Point(*CP[n][1])) for n in ("Kapisi", "Pushkalavati", "Taxila")])
def polys(g): return [x for x in getattr(g, "geoms", [g]) if x.geom_type == "Polygon"]
COL = {"Maurya": "#f4a460", "Kasmira": "#f2c6cf", "Greco": "#9bc46a", "Seleucid": "#b58ae0"}
fig, ax = plt.subplots(figsize=(14, 11), dpi=110)
for t, i, n, g in ents:
    fc = next((v for kk, v in COL.items() if kk in n), "#dddddd")
    for p in polys(g):
        ax.fill(*p.exterior.xy, fc=fc, ec="#777777", lw=0.5)
    q = g.representative_point()
    if 66 < q.x < 77 and 30 < q.y < 37.5: ax.text(q.x, q.y, "%s\n%s #%d" % (n[:28], t, i), fontsize=6.5, ha="center")
for t, i, n, g in ents:
    if (t, i) in take:
        for p in polys(g): ax.fill(*p.exterior.xy, fc="#90e0d0", ec="#777777", lw=0.5)
for p in polys(G_.buffer(0.003).buffer(-0.003)): ax.plot(*p.exterior.xy, c="#006058", lw=2)
for p in polys(atlas): ax.plot(*p.exterior.xy, c="#c00000", lw=2.2, label="Atlas 230 BC Gandhara")
for n, (_, (x, y)) in CP.items():
    if 65 < x < 78 and 30 < y < 37.5: ax.plot(x, y, "k.", ms=5); ax.text(x + .1, y, n, fontsize=8)
ax.set_xlim(66, 77); ax.set_ylim(30, 37.5); ax.set_aspect(1.2); ax.legend(loc="lower left")
ax.set_title("Gandhara -230: proposed (teal, existing MAPPER areas only) vs Atlas 230 BC outline (red)")
fig.tight_layout(); fig.savefig(r"C:\My stuff\ClaudeTest\mapper\exports\gandhara230_draft.png")
