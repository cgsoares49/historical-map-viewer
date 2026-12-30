exec(open("agron232_layers.py", encoding="utf-8").read().split("def land_polys")[0])
import re, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from shapely.geometry import box
win = box(25.5, 36.3, 34, 41.6)
cols = {"Greater Phrygia": "#f0c070", "Hellespontine": "#e89090", "Lydia": "#c9a0e0", "Karia": "#90c8e8"}
fig, ax = plt.subplots(figsize=(17, 12))
for k in [("125","025"),("125","030"),("130","024")]:
    T = TL.get(k) or X.load_tile(*k); P = T["pol_by_index"]
    for e in T["par_entries"]:
        if e["dotPoint"] or not e["polyRefs"] or X.is_transient(e["polyRefs"], P): continue
        rs = [r for r in e["dateRanges"] if r["from"] <= -229.2 and (r["to"] == -1 or r["to"] > -229.2)]
        if not rs or "UNKNOWN" in rs[0]["name"]: continue
        try: ring, _ = X.build_combined_ring(e["polyRefs"], T["cst_by_index"], P); g = X.ring_to_polygon(ring, [0]).buffer(0)
        except Exception: continue
        c = g.intersection(win)
        if c.is_empty or c.area < 0.003: continue
        nm = rs[0]["name"]; col = next((v for q, v in cols.items() if q in nm), "#80c080" if "Pergam" in nm else "#f4e8a0" if "Hierax" in nm else "#dddddd")
        for q in getattr(c, "geoms", [c]):
            if not hasattr(q, "exterior"): continue
            ax.fill(*q.exterior.xy, color=col); ax.plot(*q.exterior.xy, "k", lw=.4)
            if q.area > 0.12:
                p = q.representative_point(); ax.annotate("%s #%d %s" % (k[1], e["entryIndex"], nm.replace("Kingdom of Antiochus Hierax", "Hierax")), (p.x, p.y), fontsize=7, ha="center")
for n, (u, v) in {"Pergamum": (27.18, 39.12), "Sardis": (28.04, 38.49), "L. Koloe": (28.01, 38.63), "Cyzicus": (27.87, 40.38), "Ancyra": (32.85, 39.93), "Harpasus": (28.3, 37.6), "Gordium": (31.98, 39.65), "Apamea": (30.17, 38.07), "Ephesus": (27.34, 37.94)}.items():
    ax.plot(u, v, "k*", ms=8); ax.annotate(n, (u + .04, v), fontsize=10, color="darkred", weight="bold")
ax.set_xlim(25.5, 34); ax.set_ylim(36.3, 41.6); ax.set_aspect(1.28)
plt.tight_layout(); plt.savefig(r"C:\My stuff\ClaudeTest\mapper\exports\attalus229_now.png", dpi=85)
