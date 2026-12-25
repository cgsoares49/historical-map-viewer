r"""Deccan -230.5: white rims ignored (neighbors share one line). Needs deccan230.pkl + deccan230_atlas.pkl. PNG only."""
import pickle, sys, math
sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper"); sys.stdout.reconfigure(encoding="utf-8")
import numpy as np, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
import export_polity_polygons as X
X.DATA_DIR = r"C:\My stuff\mapper"
E = r"C:\My stuff\ClaudeTest\mapper\exports"
ents = pickle.load(open(E + r"\deccan230.pkl", "rb")); at = pickle.load(open(E + r"\deccan230_atlas.pkl", "rb"))
# south edge of the Atlas Maurya block, west to east
xy = list(max(getattr(at["Maurya"], "geoms", [at["Maurya"]]), key=lambda g: g.area).exterior.coords)[:-1]
ok = [p[1] < 19.6 and p[0] > 72.9 and p[0] <= 81.3 for p in xy]
s0 = ok.index(False); xy, ok = xy[s0:] + xy[:s0], ok[s0:] + ok[:s0]
runs, cur = [], []
for p, o in zip(xy, ok):
    if o: cur.append(p)
    elif cur: runs.append(cur); cur = []
if cur: runs.append(cur)
chain = max(runs, key=len)
if chain[0][0] > chain[-1][0]: chain = chain[::-1]
C = []
for la in ("105",):
    for lo in ("070", "080"):
        for v in X.load_tile(la, lo)["cst_by_index"].values(): C += [tuple(q) for q in v["points"]]
coast = lambda p: min(C, key=lambda q: math.hypot(q[0] - p[0], q[1] - p[1]))
line = [coast(chain[0])] + chain + [coast(chain[-1])]
line = list(LineString(line).simplify(0.025).coords)
assert LineString(line).is_simple, "line crosses itself"
print("line points", len(line), "west", line[0], "east", line[-1])
north = Polygon(line + [(line[-1][0] + 3, line[-1][1]), (84.2, 23), (70, 23), (70, line[0][1])]).buffer(0)
south = Polygon(line + [(line[-1][0], 12), (line[0][0] - 1.5, 12)]).buffer(0)
from shapely.geometry import box
big = lambda g: max(getattr(g, "geoms", [g]), key=lambda p: p.area)
solid = lambda g: Polygon(big(g).exterior).simplify(0.025)
fill = lambda *b: south.intersection(box(*b))                 # everything between the line and the blob's body
rat = solid(unary_union([at["Rathikas"], fill(74.02, 18.45, 75.12, 20)]).buffer(0.04).buffer(-0.04).difference(north))
sat = solid(unary_union([at["Satavahanas"], fill(78.2, 16.75, 80.2, 18), fill(80.0, 16.15, 80.85, 17.2)]).buffer(0.04).buffer(-0.04).difference(north))
land = unary_union([g for t, i, n, g, a in ents if n != "UNKNOWN"]).buffer(0.002)
S0 = at["Sala"]
S0 = unary_union([S0, land.intersection(S0.buffer(0.5)).intersection(Polygon([(79.45, 15.7), (80.3, 15.55), (81.3, 15.65), (81.3, 16.12), (79.9, 16.12)]))])
sala = big(unary_union([S0, S0.buffer(0.16).intersection(sat.buffer(0.16)).intersection(land)]).buffer(0.05).buffer(-0.05).difference(sat).difference(north)).simplify(0.01)
km = lambda s: s.area * 111.32 * 110.57 * math.cos(math.radians(17))
for n, s in (("Satavahanas", sat), ("Rathikas", rat), ("Sala", sala)): print(n, round(km(s)), "touches Maurya line:", s.distance(LineString(line)) < 0.01)
pickle.dump(dict(line=line, Satavahanas=sat, Rathikas=rat, Sala=sala), open(E + r"\deccan230_v3.pkl", "wb"))
def polys(g): return [p for p in getattr(g, "geoms", [g]) if p.geom_type == "Polygon"]
other = {"Kalinga": "#c890c0", "Chola": "#b0a090", "Chera": "#b060a0", "Sattyaputas": "#60b0b0", "Pandya": "#e8d070"}
fig, ax = plt.subplots(figsize=(14, 10), dpi=110)
for t, i, n, s, a in ents:
    n = n.split(" - ")[0]
    if n == "Maurya Empire":
        for part, fc in ((s.intersection(north), "#f4a460"), (s.intersection(south), "#f2f2f2")):
            for p in polys(part): ax.fill(*p.exterior.xy, fc=fc, ec="none")
    elif n in other:
        for p in polys(s): ax.fill(*p.exterior.xy, fc=other[n], ec="none")
    for p in polys(s): ax.plot(*p.exterior.xy, c="#999999", lw=0.4)
for n, s, c in (("Satavahanas", sat, "#4070e0"), ("Rathikas", rat, "#c8c0bc"), ("Sala", sala, "#d8a0c0")):
    for p in polys(s): ax.fill(*p.exterior.xy, fc=c, ec="#222222", lw=0.8, zorder=3)
    q = s.representative_point(); ax.text(q.x, q.y, n, ha="center", fontsize=9, zorder=5)
ax.plot(*zip(*line), c="#c00000", lw=2.2, zorder=4, label="new Maurya south border")
ax.set_xlim(72, 84); ax.set_ylim(13, 21); ax.set_aspect(1.05); ax.legend(loc="lower left")
ax.set_title("Proposed -230.5: orange = Maurya, pale = unknown")
fig.tight_layout(); fig.savefig(E + r"\deccan230_v3.png")
