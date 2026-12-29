exec(open("agron232_layers.py", encoding="utf-8").read().split("def land_polys")[0])
T = TL[("125","020")]; P = T["pol_by_index"]
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
fig, ax = plt.subplots(figsize=(14, 8.5))
for e in T["par_entries"]:
    if e["dotPoint"]: continue
    rs = [r for r in e["dateRanges"] if r["from"] <= -228.9 and (r["to"] == -1 or r["to"] > -228.9)]
    if not rs: continue
    try:
        ring, _ = X.build_combined_ring(e["polyRefs"], T["cst_by_index"], P); g = X.ring_to_polygon(ring, [0])
    except Exception: continue
    x0, y0, x1, y1 = g.bounds
    if x1 < 21.8 or x0 > 24.2 or y1 < 37.9 or y0 > 39.2: continue
    nm = rs[0]["name"]; p = g.representative_point()
    col = "#d9a" if "Aetol" in nm else "#9bd" if "Maced" in nm else "#ad9" if "Achae" in nm else "#dc8"
    for gg in getattr(g, "geoms", [g]):
        ax.fill(*gg.exterior.xy, color=col, alpha=.6); ax.plot(*gg.exterior.xy, "k", lw=.5)
    c = g.intersection(X.shapely.geometry.box(21.8, 37.9, 24.2, 39.2)) if hasattr(X, "shapely") else g
    if not c.is_empty:
        p = c.representative_point(); ax.annotate("#%d %s" % (e["entryIndex"], nm), (p.x, p.y), fontsize=7, ha="center")
    print(e["entryIndex"], "T%s" % e["areaType"], "(%.2f,%.2f) a=%.3f" % (p.x, p.y, g.area), [(r["from"], r["to"], r["name"], r["colorIndex"]) for r in e["dateRanges"] if r["to"] == -1 or r["to"] > -229.9][:4], [r for r, _ in e["polyRefs"]])
for n, (u, v) in {"Thebes": (23.32, 38.32), "Opus": (23.03, 38.66), "Thronium": (22.75, 38.79), "Larymna": (23.28, 38.57), "Elatea": (22.77, 38.63), "Chaeronea": (22.85, 38.49), "Delphi": (22.50, 38.48), "Thermopylae": (22.54, 38.80), "Megara": (23.34, 38.00)}.items():
    ax.plot(u, v, "k.", ms=4); ax.annotate(n, (u, v), fontsize=8, color="darkred")
ax.set_xlim(21.8, 24.2); ax.set_ylim(37.9, 39.2); ax.set_aspect(1.27)
plt.tight_layout(); plt.savefig(r"C:\My stuff\ClaudeTest\mapper\exports\boeot229_now.png", dpi=110)
