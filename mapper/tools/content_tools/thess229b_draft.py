# Aetolians into Thessaly: draft march and territory change (look only: PNG + pkl)
exec(open("thess229b_look.py", encoding="utf-8").read().split("for e in T[")[0])
import pickle, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from shapely.geometry import LineString, Point
from shapely.ops import unary_union
line = LineString([(22.43,38.905),(22.465,39.0),(22.505,39.12),(22.51,39.30),(22.50,39.43),(22.46,39.50),(22.425,39.55)])
march = unary_union([line.buffer(0.035, cap_style=2, join_style=1), Point(line.coords[-1]).buffer(0.035)])
march = march.simplify(0.004); pickle.dump(list(march.exterior.coords), open("thess229b.pkl", "wb"))
AR = []
for key, t in TL.items():
    for e in t["par_entries"]:
        if e["areaType"] != 1 or e["dotPoint"] or not e["polyRefs"] or X.is_transient(e["polyRefs"], t["pol_by_index"]): continue
        d = [r for r in e["dateRanges"] if r["from"] < -229.7 and (r["to"] == -1 or -229.7 <= r["to"])]
        if not d or "UNKNOWN" in d[0]["name"]: continue
        r, _ = X.build_combined_ring(e["polyRefs"], t["cst_by_index"], t["pol_by_index"]); g = X.ring_to_polygon(r, [0])
        if g is not None and not g.is_empty: AR.append((key[1], e["entryIndex"], d[0]["name"], g.buffer(0)))
FLIP = (833, 835, 583, 585)
fig, ax = plt.subplots(1, 3, figsize=(19, 8.5))
for a, (title, stage) in zip(ax, [("now (before -229.6)", 0), ("-229.6 to -229.4: Aetolians march", 1), ("from -229.4", 2)]):
    for lon, i, n, g in AR:
        c = "#a8d8a0" if "Aetol" in n else "#c9b3e8" if "Thessaly" in n else "#e8e4a8" if "Macedon" in n else "#e4e4dc"
        if stage == 2 and lon == "020" and i in FLIP: c = "#5fbf7a"
        for q in getattr(g, "geoms", [g]):
            x, y = zip(*q.exterior.coords); a.fill(x, y, color=c, lw=0); a.plot(x, y, color="#666655", lw=.4)
        if stage == 0 and lon == "020" and i in FLIP + (978, 979):
            p = g.representative_point(); a.text(p.x, p.y, "#%d" % i, fontsize=9, ha="center", weight="bold")
    if stage == 1: a.fill(*zip(*march.exterior.coords), color="#1f7a3a")
    for nm, (u, v) in {"Lamia": (22.43,38.9), "Pharsalus": (22.38,39.29), "Larissa": (22.42,39.64), "Trikka": (21.77,39.55), "Demetrias": (22.92,39.35), "Tempe": (22.57,39.88)}.items():
        a.plot(u, v, "ko", ms=2); a.annotate(nm, (u, v), fontsize=8)
    a.set_xlim(21.2, 23.4); a.set_ylim(38.6, 40.35); a.set_aspect(1.29); a.set_title(title, fontsize=11)
plt.tight_layout(); plt.savefig(r"C:\My stuff\ClaudeTest\mapper\exports\thess229b_draft.png", dpi=85)
