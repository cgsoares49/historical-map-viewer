# find the gap at the Dardania / Macedonia / Odrysia corner (look only)
exec(open("agron232_layers.py", encoding="utf-8").read().split("def land_polys")[0])
from shapely.geometry import box
from shapely.ops import unary_union
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
M = r"C:\My stuff\mapper"; EXP = r"C:\My stuff\ClaudeTest\mapper\exports"
E = X.parse_par_full(X.read_lines(M + r"\polareas\130\PAR018.ASC")); P = X.parse_cst_pol_full(X.read_lines(EXP + r"\POL018_130_dard279b_draft.PRN"))
CST = TL[("130","018")]["cst_by_index"]
W = box(22.15, 42.35, 22.5, 42.65); G = {}
for i in (335, 337, 247, 246):
    e = next(e for e in E if e["entryIndex"] == i)
    r, _ = X.build_combined_ring(e["polyRefs"], CST, P); G[i] = X.ring_to_polygon(r, [0]).buffer(0)
    print(i, e["polyRefs"] if i != 246 else "", [ (round(x,4), round(y,4)) for x, y in G[i].exterior.coords if W.covers(box(x, y, x, y))])
for g in getattr(W.difference(unary_union(list(G.values()))), "geoms", []):
    if g.area < 0.01: print("hole", g.area, [(round(x,4), round(y,4)) for x, y in g.exterior.coords])
fig, ax = plt.subplots(figsize=(8, 7))
for (i, g), c in zip(G.items(), ("#34708f", "#5a96b0", "#e8e4a8", "#d8c0d8")):
    for q in getattr(g, "geoms", [g]): ax.fill(*zip(*q.exterior.coords), color=c)
from par_pol_range_edit import locate_pol
L = X.read_lines(EXP + r"\POL018_130_dard279b_draft.PRN"); LP = locate_pol([l.encode("latin-1") for l in L])
for n, v in LP.items():
    if any(f > -9000 and f != -9998.0 and f < -229.5 and (t == -1 or -229.5 <= t) for f, t, _ in v["ranges"]): ax.plot(*zip(*P[n]["points"]), color="black", lw=1)
ax.set_xlim(22.2, 22.45); ax.set_ylim(42.38, 42.58); ax.set_aspect(1.35)
plt.savefig(EXP + r"\dard279b_gap.png", dpi=110)
