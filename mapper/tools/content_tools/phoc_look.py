exec(open("agron232_layers.py", encoding="utf-8").read().split("def land_polys")[0])
T = TL[("125","020")]; P = T["pol_by_index"]
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
fig, ax = plt.subplots(figsize=(11, 8))
for e in T["par_entries"]:
    if e["dotPoint"] or not e["polyRefs"] or X.is_transient(e["polyRefs"], P): continue
    rs = [r for r in e["dateRanges"] if r["from"] <= -228.9 and (r["to"] == -1 or r["to"] > -228.9)]
    if not rs or "UNKNOWN" in rs[0]["name"]: continue
    try: ring, _ = X.build_combined_ring(e["polyRefs"], T["cst_by_index"], P); g = X.ring_to_polygon(ring, [0])
    except Exception: continue
    x0, y0, x1, y1 = g.bounds
    if x1 < 22.2 or x0 > 23.3 or y1 < 38.2 or y0 > 38.9: continue
    i = e["entryIndex"]; c = "#e8b04a" if i == 1056 else "#c98ad0" if i == 1057 else "#e4b4ae" if "Aetol" in rs[0]["name"] else "#dc8"
    for gg in getattr(g, "geoms", [g]): ax.fill(*gg.exterior.xy, color=c); ax.plot(*gg.exterior.xy, "k", lw=.6)
    p = g.representative_point(); ax.annotate("#%d" % i, (p.x, p.y), fontsize=10)
    if i in (1056, 1057, 959, 236, 233): print(i, [(r["from"], r["to"], r["name"]) for r in e["dateRanges"] if r["from"] < -228 and (r["to"] == -1 or r["to"] > -360)])
for n, (u, v) in {"Delphi": (22.501, 38.482), "Elatea": (22.77, 38.63), "Lilaea": (22.50, 38.63), "Amphicleia": (22.59, 38.64), "Hyampolis": (22.91, 38.60), "Abae": (22.93, 38.58), "Daulis": (22.73, 38.51), "Panopeus": (22.80, 38.49), "Ambryssus": (22.63, 38.44), "Stiris": (22.72, 38.40), "Anticyra": (22.63, 38.38), "Tithorea": (22.67, 38.58), "Drymaea": (22.57, 38.68)}.items():
    ax.plot(u, v, "k.", ms=4); ax.annotate(n, (u, v), fontsize=8, color="darkred")
ax.set_xlim(22.2, 23.2); ax.set_ylim(38.2, 38.85); ax.set_aspect(1.27)
plt.tight_layout(); plt.savefig(r"C:\My stuff\ClaudeTest\mapper\exports\phocis229_now.png", dpi=100)
