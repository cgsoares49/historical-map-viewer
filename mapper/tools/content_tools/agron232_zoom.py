import sys; sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper\tools\content_tools")
from agron232_layers import *
LAND = land_at(-232.5)
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
fig, ax = plt.subplots(figsize=(9, 13))
for g in getattr(LAND, "geoms", [LAND]):
    xs, ys = zip(*g.exterior.coords); ax.fill(xs, ys, color="#e8e4c8"); ax.plot(xs, ys, color="#888866", lw=.6)
for nm, p in (("Katakolo", (21.32, 37.65)), ("Pyrgos", (21.47, 37.675)), ("Cyllene", (21.15, 37.93)), ("Pheia", (21.32, 37.63)), ("Cyparissia", (21.67, 37.25)), ("Pylos", (21.7, 36.91)), ("Methone", (21.7, 36.82)), ("Olympia", (21.63, 37.64)), ("Zakynthos", (20.9, 37.78))):
    ax.plot(*p, "ro", ms=3); ax.annotate(nm, p, fontsize=9)
ax.set_xlim(20.9, 22.1); ax.set_ylim(36.7, 38.0); ax.set_xticks([20.9+0.1*i for i in range(13)]); ax.set_yticks([36.7+0.1*i for i in range(14)]); ax.set_aspect(1/math.cos(math.radians(37.3))); ax.grid(alpha=.4)
plt.savefig(EXP + r"\agron232_zoom.png", dpi=70, bbox_inches="tight")
