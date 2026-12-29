exec(open("agron232_layers.py", encoding="utf-8").read().split("def land_polys")[0])
from par_pol_range_edit import locate_pol
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
EXP = r"C:\My stuff\ClaudeTest\mapper\exports"; T = TL[("125","020")]
E = X.parse_par_full(X.read_lines(EXP + r"\PAR020_125_thess229b_draft.ASC"))
L = X.read_lines(EXP + r"\POL020_125_thess229b_draft.PRN"); P = X.parse_cst_pol_full(L); LP = locate_pol([l.encode("latin-1") for l in L])
fig, ax = plt.subplots(1, 2, figsize=(13, 8.5))
for a, t in zip(ax, (-229.5, -229.3)):
    for e in E:
        if e["areaType"] != 1 or e["dotPoint"] or not e["polyRefs"]: continue
        d = [r for r in e["dateRanges"] if r["from"] < t and (r["to"] == -1 or t <= r["to"])]
        if not d or "UNKNOWN" in d[0]["name"]: continue
        army = X.is_transient(e["polyRefs"], P)
        r, _ = X.build_combined_ring(e["polyRefs"], T["cst_by_index"], P); g = X.ring_to_polygon(r, [0])
        if g is None or g.is_empty: continue
        n = d[0]["name"]; c = "#1f7a3a" if army else "#5fbf7a" if n.endswith("League - Thessaly") else "#a8d8a0" if "Aetol" in n else "#c9b3e8" if "Thessaly" in n else "#e8e4a8" if "Macedon" in n else "#e4e4dc"
        for q in getattr(g.buffer(0), "geoms", [g.buffer(0)]): a.fill(*zip(*q.exterior.coords), color=c, lw=0, zorder=3 if army else 1)
    for n, v in LP.items():
        if any(f > -9000 and f != -9998.0 and f < t and (to == -1 or t <= to) for f, to, _ in v["ranges"]): a.plot(*zip(*P[n]["points"]), color="black", lw=.7, zorder=2)
    a.set_xlim(21.2, 23.4); a.set_ylim(38.6, 40.0); a.set_aspect(1.29); a.set_title("date %.1f" % t)
plt.tight_layout(); plt.savefig(EXP + r"\thess229b_verify.png", dpi=90)
