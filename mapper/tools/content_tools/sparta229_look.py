exec(open("agron232_layers.py", encoding="utf-8").read().split("def land_polys")[0])
T = TL[("125","020")]; P = T["pol_by_index"]
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from shapely.geometry import box
win = box(21.7, 36.9, 23.2, 38.05)
fig, ax = plt.subplots(figsize=(12, 11))
for e in T["par_entries"]:
    if e["dotPoint"] or not e["polyRefs"] or X.is_transient(e["polyRefs"], P): continue
    rs = [r for r in e["dateRanges"] if r["from"] <= -229.2 and (r["to"] == -1 or r["to"] > -229.2)]
    if not rs or "UNKNOWN" in rs[0]["name"]: continue
    try: ring, _ = X.build_combined_ring(e["polyRefs"], T["cst_by_index"], P); g = X.ring_to_polygon(ring, [0]).buffer(0)
    except Exception: continue
    c = g.intersection(win)
    if c.is_empty or c.area < 0.001: continue
    nm = rs[0]["name"]; col = "#e4b4ae" if "Aetol" in nm else "#c3dda5" if "Achae" in nm else "#e8a060" if ("Sparta" in nm or "Laco" in nm) else "#c9b3e8" if "Maced" in nm else "#e3d49c"
    for q in getattr(g, "geoms", [g]): ax.fill(*q.exterior.xy, color=col); ax.plot(*q.exterior.xy, "k", lw=.5)
    for q in getattr(c, "geoms", [c]):
        if hasattr(q, "exterior") and q.area > 0.002:
            p = q.representative_point(); ax.annotate("#%d %s" % (e["entryIndex"], nm.replace("League", "Lg")), (p.x, p.y), fontsize=7, ha="center")
    print(e["entryIndex"], "T%s" % e["areaType"], "(%.2f,%.2f) a=%.3f" % (c.representative_point().x, c.representative_point().y, g.area), [(r["from"], r["to"], r["name"], r["colorIndex"]) for r in e["dateRanges"] if r["from"] < -200 and (r["to"] == -1 or r["to"] > -236)])
for n, (u, v) in {"Tegea": (22.42, 37.455), "Mantinea": (22.39, 37.617), "Orchomenus": (22.31, 37.72), "Caphyae": (22.26, 37.78), "Megalopolis": (22.13, 37.40), "Athenaeum?": (22.22, 37.27), "Sparta": (22.43, 37.075), "Argos": (22.72, 37.63), "Pallantium": (22.35, 37.46), "Asea": (22.28, 37.38)}.items():
    ax.plot(u, v, "k*", ms=7); ax.annotate(n, (u + .01, v), fontsize=9, color="darkred")
ax.set_xlim(21.7, 23.2); ax.set_ylim(36.9, 38.05); ax.set_aspect(1.26)
plt.tight_layout(); plt.savefig(r"C:\My stuff\ClaudeTest\mapper\exports\sparta229_now.png", dpi=110)
