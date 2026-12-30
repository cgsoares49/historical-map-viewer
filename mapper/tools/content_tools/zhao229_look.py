exec(open("agron232_layers.py", encoding="utf-8").read().split("def land_polys")[0])
import os, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from shapely.geometry import box
fig, ax = plt.subplots(figsize=(11, 10))
col = {"Zhao": "#3cb371", "Qin": "#d09a6a", "Yan": "#b06ab0", "Wei": "#c04a80", "Qi": "#6a7ee0", "Chu": "#c05050"}
for lat in ("125", "130", "120"):
    for lon in ("105", "110", "115"):
        if not os.path.exists(r"C:\My stuff\mapper\polareas\%s\PAR%s.ASC" % (lat, lon)): continue
        try: T = X.load_tile(lat, lon)
        except Exception as ex: print("skip", lat, lon, ex); continue
        P = T["pol_by_index"]
        for e in T["par_entries"]:
            if e["dotPoint"] or e["areaType"] != 1 or not e["polyRefs"] or X.is_transient(e["polyRefs"], P): continue
            rs = [r for r in e["dateRanges"] if r["from"] <= -229.2 and (r["to"] == -1 or r["to"] > -229.2)]
            if not rs: continue
            nm = rs[0]["name"]
            try: ring, _ = X.build_combined_ring(e["polyRefs"], T["cst_by_index"], P); g = X.ring_to_polygon(ring, [0]).buffer(0)
            except Exception: continue
            c = next((v for k, v in col.items() if nm.startswith(k)), None)
            if not c or g.is_empty: continue
            for q in getattr(g, "geoms", [g]):
                if hasattr(q, "exterior"): ax.fill(*q.exterior.xy, color=c, lw=0); ax.plot(*q.exterior.xy, "k", lw=.3)
            if nm.startswith("Zhao"): print(lat, lon, e["entryIndex"], nm, [round(v, 1) for v in g.bounds])
for n, (u, v) in {"Handan": (114.48, 36.61), "Jinyang": (112.55, 37.75), "Dai": (114.55, 39.85), "Jingxing": (114.0, 38.05), "Xianyang": (108.7, 34.33), "Ji": (116.4, 39.9)}.items(): ax.plot(u, v, "k*"); ax.annotate(n, (u + .1, v), fontsize=10, weight="bold")
ax.set_xlim(108, 119); ax.set_ylim(34, 42); ax.set_aspect(1.27)
plt.tight_layout(); plt.savefig(r"C:\My stuff\ClaudeTest\mapper\exports\zhao229_now.png", dpi=90)
