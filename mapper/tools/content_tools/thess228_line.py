r"""-228: new Aetolian/Macedonian line in Thessaly, built from chosen CTR020 contour stretches, POL 777 to the POL 501 vertex 22.156,39.3638."""
import sys, os, math, pickle
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from shapely.geometry import LineString
M_ = r"C:\My stuff\mapper"
src = open(os.path.join(HERE, "hamilcar232_terrain.py"), encoding="utf-8").read()
exec(src[src.index("def contours(tile):"):src.index("W_, E_, S_, N_, C_")])
C = contours("020"); N, S = (21.9742, 39.6931), (22.156, 39.3638)
def near(el, q):
    return min((math.dist(p, q), k, i) for k, (e, pts) in enumerate(C) if e == el for i, p in enumerate(pts))
def arc(el, a, b):
    da, k, i = near(el, a); pts = C[k][1]; n = len(pts)
    j = min(range(n), key=lambda j: math.dist(pts[j], b))
    fwd = [pts[(i + s) % n] for s in range((j - i) % n + 1)]; back = [pts[(i - s) % n] for s in range((i - j) % n + 1)]
    out = min(fwd, back, key=len)
    print(el, "contour", k, "from", out[0], "to", out[-1], "pts", len(out), "miss", round(da, 3), round(math.dist(pts[j], b), 3))
    return out
upper = arc(305., (22.000, 39.672), (22.078, 39.628))
lower = arc(152., (22.090, 39.567), (22.135, 39.505))
line = [N] + upper + lower + [S]
line = [p for i, p in enumerate(line) if i == 0 or p != line[i-1]]
assert LineString(line).is_simple, "self-crossing"
pickle.dump(line, open(os.path.join(HERE, "thess228_line.pkl"), "wb"))
print(len(line), "points")
