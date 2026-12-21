r"""K13171 (-232.5): current state of the entries involved + maps.  Read-only."""
import sys, math
sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper"); sys.stdout.reconfigure(encoding='utf-8')
import export_polity_polygons as X
X.DATA_DIR = r"C:\My stuff\mapper"
from shapely.geometry import Polygon, Point
from shapely.ops import unary_union
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
EXP = r"C:\My stuff\ClaudeTest\mapper\exports"
Y = -232.5
TL = {k: X.load_tile(*k) for k in (("125", "020"), ("125", "015"), ("130", "018"))}
KM = lambda lat: (111.32 * math.cos(math.radians(lat)), 110.57)
def poly(tile, e):
    T = TL[tile]; ring, _ = X.build_combined_ring(e["polyRefs"], T["cst_by_index"], T["pol_by_index"]); return X.ring_to_polygon(ring, [0]).buffer(0)
def area(g): kx, ky = KM(g.centroid.y); return g.area * kx * ky
INT = {("125", "020"): (5, 445, 446, 447, 858, 774, 406, 1123, 1124, 238, 1056, 1057, 959, 234, 237, 236, 233),
       ("125", "015"): (4, 5, 6, 8), ("130", "018"): (133, 134)}
ents = {}
for tile, ids in INT.items():
    T = TL[tile]
    for e in T["par_entries"]:
        if e["entryIndex"] in ids and not X.is_transient(e["polyRefs"], T["pol_by_index"]):
            dr = X.match_date(e["dateRanges"], Y)
            if not dr: continue
            g = poly(tile, e); ents[(tile, e["entryIndex"])] = (e, dr, g)
            tail = [(d["from"], d["to"], d["name"], d["colorIndex"]) for d in e["dateRanges"]][-2:]
            print("%s/%s #%d %-34s col %d  %6.0f km2  refs %s  tail %s" % (tile[0], tile[1], e["entryIndex"], dr["name"], dr["colorIndex"], area(g), [r[0] for r in e["polyRefs"]][:14], tail))
# adjacency: shared POL ids between entries (both active at Y)
print("\nSHARED POL/CST refs between involved entries (same tile):")
for tile in TL:
    T = TL[tile]; items = [(k, v) for k, v in ents.items() if k[0] == tile]
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            (ka, (ea, da, ga)), (kb, (eb, db, gb)) = items[i], items[j]
            ra = {r[0] for r in ea["polyRefs"]}; rb = {r[0] for r in eb["polyRefs"]}
            sh = sorted(x for x in ra & rb if x > 1000 and x - 1000 in T["pol_by_index"] and not X.is_transient([(x, 0)], T["pol_by_index"]))
            if sh: print("  %s/%s #%d %s  x  #%d %s : POL %s" % (tile[0], tile[1], ka[1], da["name"], kb[1], db["name"], [s - 1000 for s in sh]))
# maps
PL = {"Ambracia (Arta)": (20.985, 39.16), "Phoinike": (20.0588, 39.9134), "Medeon": (21.125, 38.7825), "Argos Amphilochikon": (21.1, 38.93), "Anactorium": (20.76, 38.93), "Cassope": (20.73, 39.2), "Nikopolis": (20.73, 39.01), "Dodona": (20.79, 39.55), "Stratos": (21.3, 38.78), "Thermon": (21.67, 38.56), "Elateia": (22.77, 38.64), "Delphi": (22.5, 38.48), "Lilaia": (22.55, 38.6), "Amphissa": (22.38, 38.52), "Daulis": (22.72, 38.43), "Abae": (22.9, 38.55), "Hyampolis": (22.85, 38.62), "Tithorea": (22.62, 38.58), "Drymaia": (22.7, 38.58), "Lamia": (22.43, 38.9), "Thebes": (23.33, 38.32), "Kopai?": (23.0, 38.45)}
cols = ["#e41a1c", "#377eb8", "#4daf4a", "#984ea3", "#ff7f00", "#a65628", "#f781bf", "#999999", "#66c2a5", "#fc8d62", "#8da0cb", "#e78ac3", "#a6d854", "#ffd92f"]
def draw(box, ids, fn, title):
    fig, ax = plt.subplots(figsize=(11, 11)); k = 0
    for key, (e, dr, g) in sorted(ents.items(), key=lambda kv: kv[0][1]):
        if key[1] not in ids: continue
        b = g.bounds
        if b[2] < box[0] or b[0] > box[1] or b[3] < box[2] or b[1] > box[3]: continue
        for gg in getattr(g, "geoms", [g]):
            xs, ys = zip(*gg.exterior.coords); ax.fill(xs, ys, color=cols[k % len(cols)], alpha=.45); ax.plot(xs, ys, color=cols[k % len(cols)], lw=1)
        c = g.representative_point(); ax.annotate("#%d %s" % (key[1], dr["name"].replace("Kingdom of Epirus", "Epirus").replace("Aetolian League", "Aetol.")), (c.x, c.y), fontsize=7, ha="center", weight="bold"); k += 1
    for nm, p in PL.items():
        if box[0] < p[0] < box[1] and box[2] < p[1] < box[3]: ax.plot(*p, "ko", ms=3); ax.annotate(nm, p, fontsize=7, xytext=(3, 2), textcoords="offset points")
    ax.set_xlim(box[0], box[1]); ax.set_ylim(box[2], box[3]); ax.set_aspect(1 / math.cos(math.radians((box[2] + box[3]) / 2))); ax.grid(alpha=.3); ax.set_title(title)
    plt.savefig(EXP + "\\" + fn, dpi=70, bbox_inches="tight"); plt.close()
draw((19.9, 21.6, 38.3, 40.2), (445, 446, 447, 858, 774, 406, 1123, 1124, 238, 133, 134, 4, 5, 6), "k13171_epirus_state.png", "-232.5 Epirus / Acarnania / Aetolia (current)")
draw((22.2, 23.3, 38.2, 38.95), (1056, 1057, 959, 234, 237, 236, 233, 238), "k13171_phocis_state.png", "-232.5 Phocis (current)")
