"""-230 Teuta war: base map of what MAPPER draws around Epirus / Aoos valley at -230.5 (read-only). PNG -> MAIN exports."""
import sys, os, math, hashlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from agron232_layers import *
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
YEAR = -230.5
W = (19.0, 21.7, 39.4, 41.1)
ents = []
for key, T in TL.items():
    for e in T["par_entries"]:
        if e["areaType"] not in (1, 2) or e["dotPoint"] or not e["polyRefs"]: continue
        dr = X.match_date(e["dateRanges"], YEAR)
        if not dr or dr["name"] == "UNKNOWN": continue
        try:
            ring, _ = X.build_combined_ring(e["polyRefs"], T["cst_by_index"], T["pol_by_index"]); g = X.ring_to_polygon(ring, [0]).buffer(0)
        except Exception: continue
        if g.is_empty or not g.intersects(box(W[0], W[2], W[1], W[3])): continue
        ents.append((key, e["entryIndex"], dr["name"], X.is_transient(e["polyRefs"], T["pol_by_index"]), g))
fig, ax = plt.subplots(figsize=(12, 13))
cols = {}
for key, idx, nm, tr, g in ents:
    c = cols.setdefault(nm, "#" + hashlib.md5(nm.encode()).hexdigest()[:6])
    for gg in getattr(g, "geoms", [g]):
        xs, ys = zip(*gg.exterior.coords); ax.fill(xs, ys, color=c, alpha=.30 if not tr else .15, lw=0); ax.plot(xs, ys, color=c, lw=.8 if not tr else .4, ls="-" if not tr else ":")
seen = set()
for key, idx, nm, tr, g in ents:
    if tr: continue
    gi = g.intersection(box(*W[:2], *W[2:]))
    if gi.is_empty or nm in seen: continue
    seen.add(nm); c = gi.representative_point(); ax.annotate("%s #%d (%s/%s)" % (nm, idx, key[0], key[1]), (c.x, c.y), fontsize=7, ha="center")
REF = {"Phoenice": (20.0588, 39.9134), "Antigoneia/Jerme ~": (20.15, 40.02), "Tepelene (Aoos+Drino) ~": (20.02, 40.30), "Kelcyre ~": (20.19, 40.31), "Permet ~": (20.35, 40.23),
       "Konitsa ~": (20.74, 40.04), "Byllis ~": (19.73, 40.54), "Apollonia": (19.4629, 40.7339), "Orikos ~": (19.43, 40.34), "Butrint ~": (20.02, 39.75), "Corcyra ~": (19.92, 39.62)}
for nm, p in REF.items(): ax.plot(*p, "ko", ms=3); ax.annotate(nm, p, fontsize=7, xytext=(3, 3), textcoords="offset points")
ax.set_xlim(W[0], W[1]); ax.set_ylim(W[2], W[3]); ax.set_aspect(1 / math.cos(math.radians(40.2))); ax.grid(alpha=.25)
ax.set_title("MAPPER at %.1f (solid = base polities, dotted = transients); black dots = my approximate reference points" % YEAR, fontsize=9)
out = r"C:\My stuff\ClaudeTest\mapper\exports\teuta230_base.png"; plt.savefig(out, dpi=70, bbox_inches="tight"); print(out)
for key, idx, nm, tr, g in sorted(ents, key=lambda t: t[2]):
    if not tr: print(key, idx, nm, "area_deg2=%.3f" % g.intersection(box(W[0], W[2], W[1], W[3])).area)
