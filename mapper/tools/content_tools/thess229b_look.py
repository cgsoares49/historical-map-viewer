# current state of Thessaly pieces and the reuse shapes (look only)
exec(open("agron232_layers.py", encoding="utf-8").read().split("def land_polys")[0])
M = r"C:\My stuff\mapper"
T = TL[("125","020")]; P = T["pol_by_index"]
for e in T["par_entries"]:
    nm = " ".join(r["name"] for r in e["dateRanges"] if r["from"] < -227 and (r["to"] == -1 or r["to"] > -231))
    if not nm or e["dotPoint"] or X.is_transient(e["polyRefs"], P) and "Aetol" not in nm: continue
    if e["entryIndex"] not in (835,583,585,978,979,833) and not any(k in nm for k in ("Thessaly","Aetolian League - Army","Magnes","Perrhaeb","Phthiot","Dolop","Malis","Oetae","Aenian")): continue
    r, _ = X.build_combined_ring(e["polyRefs"], T["cst_by_index"], P); g = X.ring_to_polygon(r, [0]); p = g.representative_point()
    print(e["entryIndex"], "T%s" % e["areaType"], "(%.2f,%.2f) a=%.2f" % (p.x, p.y, g.area), [(r["from"], r["to"], r["name"], r["colorIndex"]) for r in e["dateRanges"] if r["from"] < -227 and (r["to"] == -1 or r["to"] > -231)])
for n in (765, 829, 792):
    q = P[n]["points"]; print("POL", n, len(q), "first (%.2f,%.2f)" % tuple(q[0]), "last (%.2f,%.2f)" % tuple(q[-1]), "lat %.2f..%.2f lon %.2f..%.2f" % (min(p[1] for p in q), max(p[1] for p in q), min(p[0] for p in q), max(p[0] for p in q)))
    for e in T["par_entries"]:
        if any(r == 1000 + n for r, _ in e["polyRefs"]): print("    used by", e["entryIndex"], [(r["from"], r["to"], r["name"]) for r in e["dateRanges"]][:4])
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
fig, ax = plt.subplots(1, 3, figsize=(15, 7))
for a, n in zip(ax, (765, 829, 792)):
    q = P[n]["points"]; x, y = zip(*(list(q) + [q[0]])); a.fill(x, y, color="#d0402a", alpha=.5); a.plot(x, y, "k", lw=.6)
    a.plot(*q[0], "go"); a.set_xlim(21.6, 23.3); a.set_ylim(38.7, 40.2); a.set_aspect(1.3); a.set_title("POL %d" % n)
    for nm, (u, v) in {"Lamia": (22.43, 38.9), "Larissa": (22.42, 39.64), "Pharsalus": (22.38, 39.29)}.items(): a.plot(u, v, "ko", ms=3); a.annotate(nm, (u, v))
plt.tight_layout(); plt.savefig(r"C:\My stuff\ClaudeTest\mapper\exports\thess229b_shapes.png", dpi=80)
