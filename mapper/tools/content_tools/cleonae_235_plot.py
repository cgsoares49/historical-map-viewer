"""Plot candidate reuse shapes (125/020) around Cleonae."""
import sys, math
sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper")
import export_polity_polygons as X
X.DATA_DIR = r"C:\My stuff\mapper"
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
T = X.load_tile("125", "020")
IDS = [609, 624, 1061, 1073, 313, 877]
fig, axs = plt.subplots(2, 3, figsize=(16, 11))
for ax, i in zip(axs.flat, IDS):
    for c in T["cst_by_index"].values():
        p = c["points"]
        if any(22.3 < q[0] < 23.3 and 37.4 < q[1] < 38.1 for q in p): ax.plot([q[0] for q in p], [q[1] for q in p], color="#888866", lw=.7)
    e = next(e for e in T["par_entries"] if e["entryIndex"] == i)
    r, _ = X.build_combined_ring(e["polyRefs"], T["cst_by_index"], T["pol_by_index"])
    ax.fill([q[0] for q in r], [q[1] for q in r], color="tab:red", alpha=.5)
    d = e["dateRanges"][0]; print(i, d["name"], d["from"], "pts", len(r), "polyRefs", e["polyRefs"])
    for n, p in (("Corinth", (22.88, 37.906)), ("Cleonae", (22.745, 37.81)), ("Argos", (22.722, 37.633))): ax.plot(*p, "ko", ms=4); ax.annotate(n, p, fontsize=9)
    ax.set_xlim(22.45, 23.15); ax.set_ylim(37.52, 38.02); ax.set_aspect(1 / math.cos(math.radians(37.8))); ax.set_title("#%d %s %.1f" % (i, d["name"][:34], d["from"]), fontsize=9)
plt.tight_layout(); plt.savefig(r"C:\My stuff\ClaudeTest\mapper\exports\cleonae235_reuse.png", dpi=90)
