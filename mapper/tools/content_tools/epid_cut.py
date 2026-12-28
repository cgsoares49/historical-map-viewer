r"""Corcyra -> Epidamnus fleet (125/015 POL 48 + 130/018 POL 72) with the head cut off short of the city."""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from agron232_layers import *
LAND = land_at(-229.3)
CITY = (19.445, 41.315)
P1 = X.parse_cst_pol_full(X.read_lines(r"C:\My stuff\mapper\pols\125\POL015.PRN"))[48]["points"]
P2 = X.parse_cst_pol_full(X.read_lines(r"C:\My stuff\mapper\pols\130\POL018.PRN"))[72]["points"]
for i, q in enumerate(P2):
    d = math.hypot((q[0]-CITY[0])*83.6, (q[1]-CITY[1])*111)
    print(i, tuple(round(v, 4) for v in q), round(d, 1))
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
fig, ax = plt.subplots(1, 2, figsize=(12, 8))
for a, bx in zip(ax, [(18.9, 20.2, 39.5, 41.5), (19.2, 19.65, 41.1, 41.45)]):
    for g in getattr(LAND, "geoms", [LAND]):
        x, y = zip(*g.exterior.coords); a.fill(x, y, color="#e8e4c8"); a.plot(x, y, color="#888866", lw=.5)
    for P in (P1, P2):
        x, y = zip(*(list(P)+[P[0]])); a.fill(x, y, color="tab:blue", alpha=.5); a.plot(x, y, color="navy", lw=.8)
    for i, q in enumerate(P2): a.annotate(str(i), q, fontsize=7, clip_on=True)
    a.plot(*CITY, "ro"); a.set_xlim(bx[0], bx[1]); a.set_ylim(bx[2], bx[3]); a.set_aspect(1.32)
plt.tight_layout(); plt.savefig(EXP + r"\epidamnus_cut_look.png", dpi=80)
