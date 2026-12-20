import sys; sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper\tools\content_tools")
from agron232_layers import *
import pickle
LAND = land_at(-232.5); pickle.dump(LAND, open(HERE + r"\agron232_land.pkl", "wb"))
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
fig, ax = plt.subplots(figsize=(10, 15))
for g in getattr(LAND, "geoms", [LAND]):
    xs, ys = zip(*g.exterior.coords); ax.fill(xs, ys, color="#e8e4c8"); ax.plot(xs, ys, color="#888866", lw=.5)
for nm, p in (("Rhizon", (18.693, 42.517)), ("Corcyra", (19.92, 39.62)), ("Leucas", (20.7, 38.83)), ("Zakynthos", (20.9, 37.78)), ("Cyllene", (21.15, 37.93)), ("Pylos", (21.7, 36.91)), ("Methone", (21.7, 36.82)), ("Cyparissia", (21.67, 37.25)), ("Cape Araxos", (21.38, 38.17))):
    ax.plot(*p, "ro", ms=3); ax.annotate(nm, p, fontsize=8)
ax.axhline(40.0, color="k", lw=.5, ls="--"); ax.axvline(20.0, color="k", lw=.5, ls="--")
ax.set_xlim(18.0, 22.6); ax.set_ylim(36.4, 42.8); ax.set_aspect(1 / math.cos(math.radians(39.5))); ax.grid(alpha=.3)
plt.savefig(EXP + r"\agron232_map.png", dpi=75, bbox_inches="tight")
print("land polys", len(getattr(LAND, "geoms", [LAND])))
