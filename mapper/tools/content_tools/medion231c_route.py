r"""-231 Medeon (c): offshore fleet route past Leukos and Taphos -> landing on the Acarnanian coast; then a land snake landing -> Medion.  Drafts/PNGs only."""
import sys, math, heapq, pickle
sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper\tools\content_tools"); sys.stdout.reconfigure(encoding="utf-8")
import numpy as np
from medion231_shape import *
MED = (21.125024, 38.782497)
# real coast only: use boundary of land polygons within the window, ignore the artificial closing chord at lon ~21.17
win = box(19.9, 38.3, 21.17, 39.0)
bnd = land.boundary.intersection(win)
pts = []
for g in (bnd.geoms if hasattr(bnd, "geoms") else [bnd]):
    n = max(2, int(g.length * 111 / 0.6)); pts += [g.interpolate(i / (n - 1), normalized=True).coords[0] for i in range(n)]
B = np.array([(x * KX, y * KY) for x, y in pts])
step = 0.005; xs = np.arange(19.95, 21.15, step); ys = np.arange(38.35, 38.95, step)
GX, GY = np.meshgrid(xs, ys, indexing="ij"); P = np.stack([GX.ravel() * KX, GY.ravel() * KY], 1)
d = np.empty(len(P))
for i in range(0, len(P), 2000): d[i:i + 2000] = np.sqrt(((P[i:i + 2000, None, :] - B[None, :, :]) ** 2).sum(-1)).min(1)
D = d.reshape(GX.shape)
prepl = __import__("shapely.prepared", fromlist=["prep"]).prep(land)
island = np.array([[prepl.contains(Point(x, y)) for y in ys] for x in xs])
np.save(EXP + r"\medion231c_dist.npy", D); np.save(EXP + r"\medion231c_island.npy", island)
print("grid", D.shape, "sea cells", int((~island).sum()))
