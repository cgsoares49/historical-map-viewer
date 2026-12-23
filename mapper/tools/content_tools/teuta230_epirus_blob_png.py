"""-230.6/-230.5 epirus0230_1: Epirote army massed near Phoenice (blob), PNG only (MAIN exports)."""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from agron232_layers import *
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
KX = 111.32 * math.cos(math.radians(39.9)); KY = 110.57
C = (20.195, 39.912)                                              # on the plain just E/SE of the Phoenice hill (guess)
n = 28; pts = []
for i in range(n):
    t = 2 * math.pi * i / n; r = 1.0 + .16 * math.sin(3 * t + .6) + .09 * math.sin(5 * t + 1.9)       # hand-drawn wobble
    pts.append((C[0] + 4.6 / KX * r * math.cos(t), C[1] + 3.0 / KY * r * math.sin(t)))
blob = Polygon(pts).buffer(0); land = land_polys()
fleet = LineString([(19.82, 39.85), (19.95, 39.86), (20.02, 39.88), (20.0588, 39.9134)]).buffer(0.035, cap_style=1)
fig, ax = plt.subplots(figsize=(8, 7.5))
for g in getattr(land, "geoms", [land]): xs, ys = zip(*g.exterior.coords); ax.fill(xs, ys, color="#e4e0d4", lw=0); ax.plot(xs, ys, color="#8a8574", lw=.5)
for gg in getattr(fleet, "geoms", [fleet]): xs, ys = zip(*gg.exterior.coords); ax.fill(xs, ys, color="#1f5fbf", alpha=.4, lw=0)
xs, ys = zip(*blob.exterior.coords); ax.fill(xs, ys, color="#2e8b57", alpha=.5, lw=0); ax.plot(xs, ys, color="#2e8b57", lw=1.2)
march = LineString([(20.10, 40.20), (20.13, 40.08), (20.15, 40.02), (20.17, 39.97), (20.19, 39.935), C]).buffer(0.032, cap_style=1)
army = unary_union([march, blob.buffer(0.012)])
for gg in getattr(army, "geoms", [army]): xs, ys = zip(*gg.exterior.coords); ax.fill(xs, ys, color="#c0392b", alpha=.45, lw=0); ax.plot(xs, ys, color="#c0392b", lw=1)
for nm, p in {"Phoenice": (20.0588, 39.9134), "Antigoneia/Jerme ~": (20.15, 40.02), "Butrint ~": (20.02, 39.75), "Sarande ~": (20.0, 39.87)}.items(): ax.plot(*p, "ko", ms=4); ax.annotate(nm, p, fontsize=8, xytext=(4, 3), textcoords="offset points")
ax.set_xlim(19.8, 20.4); ax.set_ylim(39.7, 40.25); ax.set_aspect(1 / math.cos(math.radians(39.9))); ax.grid(alpha=.25)
gap = blob.distance(fleet) * 111; ax.set_title("DRAFT v2: green = epirus0230_1 blob (%.0f km2, %.1f km clear of fleet head); blue = fleet head over Phoenice; red = Illyrian army (last stretch) covering the blob" % (blob.area * KX * KY, gap), fontsize=6.5)
out = r"C:\My stuff\ClaudeTest\mapper\exports\teuta230_epirus_blob_draft.png"; plt.savefig(out, dpi=80, bbox_inches="tight"); print(out, "%.0f km2" % (blob.area * KX * KY))
