r"""-229 Roman expedition, steps 1-2: route plan PNG (reused shapes + proposed new legs).  Reads canonical."""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from agron232_layers import *
LAND = land_at(-229.2); M = r"C:\My stuff\mapper"
def pol(band, lon, k): return [tuple(q) for q in X.parse_cst_pol_full(X.read_lines(M + r"\pols\%s\POL%s.PRN" % (band, lon)))[k]["points"]]
cand = [("130","012",439), ("130","012",589), ("130","012",837), ("125","015",272), ("125","015",195), ("125","015",48), ("130","018",306)]
P = {c: pol(*c) for c in cand}
import pickle
KX = 111.32*math.cos(math.radians(39.5)); KY = 110.57
def snake(ctrl, R):
    pts = [((a-17)*KX, (b-39)*KY) for a, b in ctrl]; o=[pts[0]]
    for a, b in zip(pts, pts[1:]):
        n=max(1,int(math.dist(a,b)/1.0)); o+=[(a[0]+(b[0]-a[0])*k/n, a[1]+(b[1]-a[1])*k/n) for k in range(1,n+1)]
    for _ in range(60): o=[o[0]]+[((o[i-1][0]+2*o[i][0]+o[i+1][0])/4,(o[i-1][1]+2*o[i][1]+o[i+1][1])/4) for i in range(1,len(o)-1)]+[o[-1]]
    cum=[0]
    for a,b in zip(o,o[1:]): cum.append(cum[-1]+math.dist(a,b))
    rs=[R if c>8 else 2.0+(R-2.0)*c/8 for c in cum]
    G=unary_union([Point(q).buffer(r) for q,r in zip(o,rs)])
    ring=[(x/KX+17, y/KY+39) for x,y in Polygon(G.exterior).simplify(0.4).exterior.coords][:-1]
    q=Polygon(ring); print("len %.0f km, land %.1f%%"%(cum[-1], 100*q.intersection(LAND).area/q.area)); return ring
a195 = P[("125","015",195)]
start = max(a195, key=lambda p: p[0]); print("reused 195 east end", start)
ION = snake([(16.33,38.13),(16.75,38.12),(17.6,38.5),(18.7,39.0),(19.55,39.27),(19.95,39.31),(20.12,39.38),(20.11,39.50),(19.95,39.61)], 4.2)
BRU = snake([(18.03,40.65),(18.5,40.72),(19.0,40.72),(19.37,40.68)], 4.2)
pickle.dump({"ION": ION, "BRU": BRU}, open(EXP+r"\rome229_legs.pkl","wb"))
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
fig, ax = plt.subplots(1, 2, figsize=(17, 8), gridspec_kw={"width_ratios":[1.6,1]})
for a, bx in zip(ax, [(11.8,20.6,37.3,42.3), (17.6,20.5,39.1,41.1)]):
    for g in getattr(LAND, "geoms", [LAND]):
        x, y = zip(*g.exterior.coords); a.fill(x, y, color="#e8e4c8"); a.plot(x, y, color="#888866", lw=.4)
    for ring, col, lab in ((P[("130","012",439)],"tab:red","1 reused: Fulvius, Ostia down the coast"), (a195,"tab:red",None), (ION,"tab:blue","NEW: Ionian crossing to Corcyra"),
                           (P[("125","015",48)],"tab:orange","2 reused: Fulvius, Corcyra to Apollonia"), (P[("130","018",306)],"tab:orange",None), (BRU,"tab:green","NEW: Postumius, Brundisium to Apollonia")):
        x, y = zip(*(list(ring)+[ring[0]])); a.fill(x, y, color=col, alpha=.6, label=lab)
    for nm, p in (("Ostia",(12.28,41.74)),("Messana",(15.55,38.19)),("Corcyra",(19.92,39.62)),("Apollonia",(19.47,40.72)),("Brundisium",(17.94,40.64))):
        if bx[0]<p[0]<bx[1] and bx[2]<p[1]<bx[3]: a.plot(*p,"ko",ms=3); a.annotate(nm,p,fontsize=9)
    a.set_xlim(bx[0],bx[1]); a.set_ylim(bx[2],bx[3]); a.set_aspect(1.3)
ax[0].legend(loc="lower left", fontsize=9)
plt.tight_layout(); plt.savefig(EXP + r"\rome229_plan.png", dpi=85)
