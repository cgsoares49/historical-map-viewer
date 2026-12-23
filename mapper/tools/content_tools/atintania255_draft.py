"""-255.5: Atintania (N. Ceka band, Wikipedia map) part inside 130/018 #256 'Kingdom of Macedonia' becomes Epirus. PNG DRAFT only -> MAIN exports."""
import sys, os, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from agron232_layers import *
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
KX = 111.32 * math.cos(math.radians(40.4)); KY = 110.57
ar = lambda g: g.area * KX * KY
reg = json.load(open(os.path.join(HERE, "teuta230_artmap_regions.json")))["Ceka (pink)"]
raw = unary_union([Polygon(r).buffer(0) for r in reg if Polygon(r).buffer(0).area * KX * KY > 25])
def smooth_geo(g, rkm=2.5, tol=0.9):                      # round the raster jaggies: open/close with a km-scale buffer, then simplify
    d = rkm / KY; h = g.buffer(d, join_style=1).buffer(-2 * d, join_style=1).buffer(d, join_style=1); return h.simplify(tol / KY)
ATIN = smooth_geo(raw)
T = TL[("130", "018")]
def ent(i):
    e = [x for x in T["par_entries"] if x["entryIndex"] == i][0]; r, _ = X.build_combined_ring(e["polyRefs"], T["cst_by_index"], T["pol_by_index"]); return X.ring_to_polygon(r, [0]).buffer(0)
E256, E134 = ent(256), ent(134)
CARVE = ATIN.intersection(E256)
parts = sorted([g for g in getattr(CARVE, "geoms", [CARVE]) if g.geom_type == "Polygon"], key=lambda g: -g.area)
print("Atintania smoothed %.0f km2 (raw %.0f) | in #256 %.0f km2 in %d part(s): %s | in #134 %.0f" % (ar(ATIN), ar(raw), ar(CARVE), len(parts), [round(ar(p)) for p in parts], ar(ATIN.intersection(E134))))
print("carve vertices:", [len(p.exterior.coords) for p in parts])
json.dump({"atin": [list(map(list, g.exterior.coords)) for g in getattr(ATIN, "geoms", [ATIN])], "carve": [list(map(list, p.exterior.coords)) for p in parts]}, open(os.path.join(HERE, "atintania255_draft.json"), "w"))
fig, ax = plt.subplots(figsize=(12, 11))
for g, col in ((E256, "#78d6b8"), (E134, "#e58aa6")):
    for gg in getattr(g, "geoms", [g]): xs, ys = zip(*gg.exterior.coords); ax.fill(xs, ys, color=col, alpha=.30); ax.plot(xs, ys, color=col, lw=1)
for gg in getattr(ATIN, "geoms", [ATIN]): xs, ys = zip(*gg.exterior.coords); ax.plot(xs, ys, color="#c0007a", lw=1.6, ls="--")
for p in parts: xs, ys = zip(*p.exterior.coords); ax.fill(xs, ys, color="#e0a800", alpha=.55); ax.plot(xs, ys, color="#704000", lw=2)
for nm, (lo, la) in {"Apollonia": (19.4733, 40.7189), "Byllis": (19.7311, 40.5456), "Orikos": (19.4317, 40.3361), "Himare": (19.7436, 40.1013), "Antigonea ~": (20.16, 40.01), "Phoenice": (20.0588, 39.9134), "Berat": (19.9522, 40.7058), "Tepelene ~": (20.02, 40.30)}.items():
    ax.plot(lo, la, "ko", ms=3); ax.annotate(nm, (lo, la), fontsize=7, xytext=(3, 3), textcoords="offset points")
ax.annotate("Macedonia #256 (to Epirus at -255.5 inside the band)", (19.6, 40.9), fontsize=8); ax.annotate("Epirus #134", (20.35, 40.15), fontsize=8)
ax.set_xlim(19.3, 20.6); ax.set_ylim(39.85, 41.0); ax.set_aspect(1 / math.cos(math.radians(40.4))); ax.grid(alpha=.25)
ax.set_title("Atintania (N. Ceka band, dashed) -> gold = part inside Macedonia #256 that becomes Epirus from -255.5; whole band -> Illyrian Kingdom -230.4", fontsize=9)
p = r"C:\My stuff\ClaudeTest\mapper\exports\atintania255_draft.png"; plt.savefig(p, dpi=72, bbox_inches="tight"); print(p)
