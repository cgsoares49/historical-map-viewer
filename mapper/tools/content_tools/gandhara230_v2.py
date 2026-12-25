r"""Gandhara -230, user's border (2026-12-25). PNG only. Needs exports/gandhara230.pkl from gandhara230_draft.py."""
import pickle, math, sys
import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
E = r"C:\My stuff\ClaudeTest\mapper\exports"
d = pickle.load(open(E + r"\gandhara230.pkl", "rb")); atlas, ents = d["atlas"], d["ents"]
G = {(t, i): g for t, i, n, g in ents}; N = {(t, i): n for t, i, n, g in ents}
km = lambda g: g.area * 111.32 * 110.57 * math.cos(math.radians(33.5))
def verts(g): return [c for p in getattr(g, "geoms", [g]) for c in p.exterior.coords]
def near(a, b, tol=2e-3): return [c for c in verts(G[a]) if G[b].distance(Point(c)) < tol]

# T: Seleucid / Greco-Bactrian / Maurya meeting point
M = unary_union([g for k, g in G.items() if N[k].startswith("Maurya")])
S = unary_union([g for k, g in G.items() if N[k].startswith("Seleucid")])
B = unary_union([g for k, g in G.items() if N[k].startswith("Greco")])
cand = [c for c in verts(G[("120/065", 64)]) if S.distance(Point(c)) < 3e-3 and B.distance(Point(c)) < 3e-3]
T = tuple(np.mean(cand, axis=0)); print("triple point", np.round(T, 4), len(cand))
# C: where the digitized (Atlas) outline crosses 70E, southern side
x = atlas.exterior.intersection(LineString([(70.0001, 30), (70.0001, 33)]))
C = (70.0, max(p.y for p in getattr(x, "geoms", [x]))); print("70E crossing", np.round(C, 4))
# J: river confluence where 120/070 #87, #82 and #102 meet
j = [c for c in verts(G[("120/070", 87)]) if G[("120/070", 82)].distance(Point(c)) < 3e-3 and G[("120/070", 102)].distance(Point(c)) < 3e-3]
J = min(j, key=lambda c: c[1]); print("confluence", np.round(J, 4))
# slant T->C, mildly irregular like a freehand border
t = np.linspace(0, 1, 15); v = np.subtract(C, T); nrm = np.array([-v[1], v[0]]) / np.hypot(*v)
wob = 0.07 * np.sin(t * 9.5) * np.sin(t * math.pi) + 0.035 * np.sin(t * 23) * np.sin(t * math.pi)
slant = [tuple(np.array(T) + v * a + nrm * w) for a, w in zip(t, wob)]
# Atlas outline from C east to the confluence
xy = list(atlas.exterior.coords)[:-1]
south = sorted([p for p in xy if 70.0 < p[0] < J[0] - 0.1 and p[1] < 32.0])
line = slant + south + [J]
north = Polygon(line + [(74.5, 33.6), (74, 37.5), (66, 37.5), (66, T[1])]).buffer(0)

whole = [("120/065", 63), ("125/065", 52), ("125/070", 40), ("120/075", 47)] + [("120/070", i) for i in (41, 44, 85, 87, 97, 98, 99, 100, 106)]
carve = [("120/065", 64), ("120/070", 107), ("120/070", 82)]
parts = [G[k] for k in whole]
for k in carve:
    p = G[k].intersection(north); parts.append(p)
    print("carve", k, "to Gandhara %.0f km2, stays %.0f" % (km(p), km(G[k].difference(north))))
for k, g in G.items():      # anything else north of the line that was not listed
    if N[k].startswith("Maurya") and k not in whole + carve and km(g.intersection(north)) > 300: print("check", k, "%.0f of %.0f km2 north of line" % (km(g.intersection(north)), km(g)))
R = unary_union(parts).buffer(0.003).buffer(-0.003)
print("Gandhara %.0f km2, pieces %d; inside Atlas %.0f%%" % (km(R), len(getattr(R, "geoms", [R])), 100 * km(R.intersection(atlas)) / km(R)))

def polys(g): return [p for p in getattr(g, "geoms", [g]) if p.geom_type == "Polygon"]
COL = {"Maurya": "#f4a460", "Kasmira": "#f2c6cf", "Greco": "#9bc46a", "Seleucid": "#b58ae0"}
fig, ax = plt.subplots(figsize=(14, 11), dpi=110)
for tl, i, n, g in ents:
    fc = next((c for kk, c in COL.items() if kk in n), "#dddddd")
    for p in polys(g): ax.fill(*p.exterior.xy, fc=fc, ec="#777777", lw=0.5)
for p in polys(R): ax.fill(*p.exterior.xy, fc="#90e0d0", ec="#006058", lw=2)
for k in whole + carve:
    q = G[k].representative_point(); ax.text(q.x, q.y, "%s #%d%s" % (k[0], k[1], " (carve)" if k in carve else ""), fontsize=7, ha="center")
for p in polys(atlas): ax.plot(*p.exterior.xy, c="#c00000", lw=1, ls="--", label="Atlas 230 BC outline")
ax.plot(*zip(*line), c="#0000c0", lw=2.5, label="new border")
for nm, p in (("T", T), ("70E crossing", C), ("confluence", J)): ax.plot(*p, "ko", ms=5); ax.text(p[0] + .08, p[1] - .15, nm, fontsize=8)
for gx in (70, 75): ax.axvline(gx, c="#555555", lw=0.6, ls=":")
ax.axhline(35, c="#555555", lw=0.6, ls=":")
ax.set_xlim(65.5, 76.5); ax.set_ylim(30, 37.5); ax.set_aspect(1.2); ax.legend(loc="lower left")
ax.set_title("Gandhara -230, your border (blue = new line to digitize)")
fig.tight_layout(); fig.savefig(E + r"\gandhara230_v2.png")
pickle.dump(dict(line=line, T=T, C=C, J=J, whole=whole, carve=carve, R=R), open(E + r"\gandhara230_v2.pkl", "wb"))
