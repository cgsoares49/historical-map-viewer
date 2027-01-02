r"""-228 Cleomenes III: four continuous legs (new snakes), PNG + ring pickle only."""
import sys, os, math, pickle
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from par_pol_range_edit import X
from shapely.geometry import LineString, Polygon
from shapely import affinity
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
M = r"C:\My stuff\mapper"; EXP = r"C:\My stuff\ClaudeTest\mapper\exports"; HERE = os.path.dirname(os.path.abspath(__file__))
cst = X.parse_cst_pol_full(X.read_lines(M + r"\coasts\125\CST020.PRN")); pol = X.parse_cst_pol_full(X.read_lines(M + r"\pols\125\POL020.PRN"))
k = math.cos(math.radians(37.5))
def snake(pts, r=.043):
    g = LineString([(x * k, y) for x, y in pts]).buffer(r, 4)
    return affinity.scale(g, 1 / k, 1, origin=(0, 0)).simplify(.004)
sparta, methyd, argolid, pallan = (22.43, 37.08), (22.17, 37.65), (22.69, 37.65), (22.380, 37.448)
common = [sparta, (22.31, 37.185), (22.17, 37.292), (22.020, 37.395), (21.975, 37.50)]
turn = (21.975, 37.64)
legs = {"A": common,
        "B": common + [turn],
        "C": [turn, methyd, (22.28, 37.66), (22.40, 37.68), (22.52, 37.70), (22.62, 37.70), argolid],
        "D": [argolid, (22.62, 37.57), (22.52, 37.50), pallan],
        "ACH": [(22.70, 37.96), (22.53, 37.87), (22.41, 37.76), (22.35, 37.64), (22.285, 37.507)]}
rings = {n: snake(p) for n, p in legs.items()}
pickle.dump({n: list(g.exterior.coords)[:-1] for n, g in rings.items()}, open(os.path.join(HERE, "cleomenes228.pkl"), "wb"))
towns = (("Sicyon", 22.72, 37.98), ("Caphyae", 22.258, 37.764), ("Methydrium", 22.17, 37.65), ("Argos", 22.72, 37.63), ("Pallantium", 22.33, 37.47), ("Tegea", 22.42, 37.46), ("Megalopolis", 22.13, 37.40), ("Sparta", 22.43, 37.07))
titles = {"A": "A. into Arcadia, recalled  -228.9..-228.8", "B": "B. further, to the east turn  -228.7..-228.6", "C": "C. E via Methydrium to the Argolid  -228.6..-228.5", "D": "D. to Pallantium  -228.5..-228.4"}
P = X.parse_par_full(X.read_lines(M + r"\polareas\125\PAR020.ASC"))
def shp(e):
    q = []
    for r, f in e["polyRefs"]:
        src, i = (pol, r - 1000) if r >= 1000 else (cst, r)
        if i not in src: return None
        p = src[i]["points"]; q += p[::-1] if f else p
    return Polygon(q).buffer(0) if len(q) > 2 else None
BG = []
for e in P:
    nm = [r["name"] for r in e["dateRanges"] if r["from"] <= -228.65 and (r["to"] > -228.65 or r["to"] == -1.0)]
    if e["areaType"] == 1 and nm and nm[-1].startswith(("Achaean League", "Kingdom of Sparta")) and "rmy" not in nm[-1] and "arrison" not in nm[-1]:
        g = shp(e)
        if g is not None: BG.append((g, "#9c9" if nm[-1].startswith("Achaean") else "#eb9"))
fig, axs = plt.subplots(2, 2, figsize=(12.5, 14))
for ax, n in zip(axs.flat, "ABCD"):
    for g, col in BG:
        for z in getattr(g, "geoms", [g]): ax.fill(*z.exterior.xy, color=col, alpha=.45); ax.plot(*z.exterior.xy, color="k", lw=.3)
    for v in cst.values(): ax.plot(*zip(*v["points"]), color="gray", lw=.7)
    ax.fill(*affinity.scale(LineString([(22.258, 37.764), (22.2581, 37.764)]).buffer(.038), 1.08, 1).exterior.xy, fill=False, ec="blue", lw=1.5)
    for m in "ABCD"[1:"ABCD".index(n)]: ax.fill(*rings[m].exterior.xy, alpha=.12, color="red")
    ax.fill(*rings[n].exterior.xy, alpha=.55, color="red")
    if n == "D": ax.fill(*rings["ACH"].exterior.xy, alpha=.5, color="blue"); print("gap km", round(111 * rings["ACH"].distance(rings["D"]) * .9, 1))
    for t, x, y in towns: ax.plot(x, y, "ko", ms=3); ax.text(x + .015, y, t, fontsize=8)
    ax.set_title(titles[n] + "   (green Achaean, tan Spartan)", fontsize=9); ax.set_xlim(21.9, 22.95); ax.set_ylim(36.97, 38.05); ax.set_aspect(1.26)
plt.tight_layout(); plt.savefig(EXP + r"\cleomenes228_draft6.png", dpi=90, bbox_inches="tight")

orch = shp(next(e for e in P if e["entryIndex"] == 1129))
for n in "AB": print(n, "overlap with Spartan Orchomenus km2", round(rings[n].intersection(orch).area * 111 * 111 * k, 1))

mess = []
for e in P:
    nm = [r["name"] for r in e["dateRanges"] if r["from"] <= -228.65 and (r["to"] > -228.65 or r["to"] == -1.0)]
    if e["areaType"] == 1 and nm and "rmy" not in nm[-1] and shp(e) is not None and shp(e).intersects(Polygon([(21.7, 36.9), (22.25, 36.9), (22.25, 37.75), (21.7, 37.75)])):
        g = shp(e); print(e["entryIndex"], nm[-1], [round(v, 2) for v in g.bounds], "A", round(rings["A"].intersection(g).area * 9800), "B", round(rings["B"].intersection(g).area * 9800))
        if "Messen" in nm[-1] or "Messin" in nm[-1]:
            print("outline", [(round(x, 2), round(y, 2)) for x, y in g.simplify(.02).exterior.coords if 37.05 < y < 37.5])

m160 = shp(next(e for e in P if e["entryIndex"] == 160))
for n in "ABCD":
    print("FINAL", n, "Messenia km2", round(rings[n].intersection(m160).area * 9800, 1), "Orchomenus", round(rings[n].intersection(orch).area * 9800), "Megalopolis clear km", round(111 * rings[n].distance(__import__("shapely").geometry.Point(22.13, 37.40)) * .9, 1))
