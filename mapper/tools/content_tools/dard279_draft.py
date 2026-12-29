# Kingdom of Dardania draft: traced outline fitted to the neighbors' borders (look only: PNG + pkl)
import pickle
exec(open("dard279_neighbors.py", encoding="utf-8").read())
G = {i: g for key, i, at, g, rs in NB}
others = unary_union([G[i] for i in (160, 209, 246, 247, 294)])
dot37 = Polygon(pts("130/18", [e for e in TL[("130","018")]["par_entries"] if e["entryIndex"] == 37][0]["polyRefs"][0][0] - 1000)).buffer(0)
core = unary_union([KP, Polygon([(22.15,42.6),(22.5,42.74),(22.58,42.9),(22.5,43.05),(22.3,43.35),(22.15,43.3)])])   # take in Dardani dot #37
big = lambda g: max(getattr(g, "geoms", [g]), key=lambda p: p.area)
def close(a, b, r=0.12): return unary_union([a, b]).buffer(r, join_style=2).buffer(-r, join_style=2)
north = big(close(core, others).difference(others).intersection(core.buffer(0.15)).buffer(-0.01).buffer(0.01))
north = big(north.difference(Polygon([(19.5,42.3),(19.95,42.3),(19.95,42.4),(19.9,42.65),(19.5,42.65)])))
paeo = Polygon([(20.9,42.0),(21.25,41.48),(21.8,41.45),(22.24,41.41),(22.65,41.62),(22.4,42.1),(22.2,42.8),(20.9,42.8)])
south = big(unary_union([core, paeo]).intersection(G[247]))
strip = big(Polygon([(21.75,41.6),(22.24,41.55),(22.65,41.62),(22.62,41.2),(22.45,41.13),(22.0,41.2)]).intersection(G[247]).difference(south))
print("north %.3f south %.3f strip %.3f" % (north.area, south.area, strip.area))
pickle.dump((north, south, strip), open("dard279.pkl", "wb"))
fig, ax = plt.subplots(figsize=(11, 11.5))
def put(g, c, a=1, ec="#555544", lw=.6):
    for p in getattr(g, "geoms", [g]):
        x, y = zip(*p.exterior.coords); ax.fill(x, y, color=c, alpha=a, lw=0); ax.plot(x, y, color=ec, lw=lw)
for i, c in ((160, "#b0c8e8"), (209, "#c4d8ee"), (246, "#d8c0d8"), (247, "#e8e4a8"), (294, "#e0a0a0")): put(G[i], c)
put(north, (52/255,112/255,144/255), .85, "black", 1.2)
put(south, (52/255,112/255,144/255), .5, "black", 1.2)
put(strip, "#e08030", .8, "black", 1.0)
x, y = zip(*(K + [K[0]])); ax.plot(x, y, "r:", lw=1.2)
for n, ps in (("Celts", [(20.58,43.15),(21.96,43.24),(21.21,42.75),(21.87,42.78)]), ("Dardani", [(22.42,42.88),(20.69,42.54),(21.32,43.24)])):
    for p in ps: ax.plot(*p, "o", color="white", mec="black", ms=9); ax.text(p[0], p[1] - .09, n + " dot (ends)", fontsize=7, ha="center")
for n, (x, y) in {"Scupi": (21.43,42.0), "Naissus": (21.9,43.32), "Bylazora": (21.75,41.75), "Stobi": (21.97,41.55), "Demir Kapu": (22.24,41.41), "Scodra": (19.5,42.07), "Pella": (22.52,40.76)}.items():
    ax.plot(x, y, "k^", ms=4); ax.text(x, y + .03, n, fontsize=8)
for t, x, y in (("A: from -279.2", 21.3, 43.0), ("B: from -229.7", 21.45, 42.3), ("C: -229.7 to -229.3", 22.2, 41.27), ("Scordisci", 21.0, 43.85), ("Illyrian Kingdom", 20.2, 42.2), ("Macedonia", 21.3, 41.0), ("unknown", 22.75, 43.4)):
    ax.text(x, y, t, fontsize=10, ha="center", weight="bold")
ax.set_xlim(19.4, 23.2); ax.set_ylim(40.6, 44.1); ax.set_aspect(1.35)
ax.set_title("Kingdom of Dardania draft (red dots = Wiki trace)")
plt.tight_layout(); plt.savefig(EXP + r"\dard279_draft.png", dpi=110)
