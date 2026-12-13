"""All pieces (by shared date range) of the naval shapes that reach Caralis, + the Ostia-Olbia pair; preview PNG."""
import sys, math
sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper")
import export_polity_polygons as X
X.DATA_DIR = r"C:\My stuff\mapper"
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
TILES = [(a, b) for a in ("125", "130") for b in ("005", "010", "006", "012") if not (a == "125" and b in ("006", "012")) and not (a == "130" and b in ("005", "010"))]
SH = []
for la, lo in TILES:
    T = X.load_tile(la, lo)
    for e in T["par_entries"]:
        if not e["polyRefs"] or not X.is_transient(e["polyRefs"], T["pol_by_index"]): continue
        try:
            ring, _ = X.build_combined_ring(e["polyRefs"], T["cst_by_index"], T["pol_by_index"])
        except Exception: continue
        SH.append((la, lo, e, ring, T))
def key(e): return {(round(r["from"], 1), round(r["to"], 1)) for r in e["dateRanges"]}
seeds = {"A -537.6": (-537.6, -537.3), "B -262.6": (-262.6, -262.4), "C -261.6": (-261.6, -261.5), "D -258.6": (-258.6, -258.5), "E Ostia-Olbia -238.8": (-238.8, -238.7)}
land = []
for la, lo in (("125", "005"), ("130", "006"), ("130", "012"), ("125", "010")):
    T = X.load_tile(la, lo)
    for c in T["cst_by_index"].values(): land.append([p for p in c["points"]])
fig, axs = plt.subplots(2, 3, figsize=(18, 12))
for ax, (nm, k) in zip(axs.flat, seeds.items()):
    print(nm)
    for c in land: ax.plot([p[0] for p in c], [p[1] for p in c], color="#888866", lw=.5)
    for la, lo, e, ring, T in SH:
        if k in key(e) and any(6 < p[0] < 14 and 36 < p[1] < 43 for p in ring):
            xs = [p[0] for p in ring]; ys = [p[1] for p in ring]
            name = next(r["name"] for r in e["dateRanges"] if (round(r["from"], 1), round(r["to"], 1)) == k)
            print("   %s/%s #%d refs %s bbox %.2f..%.2f / %.2f..%.2f | %s | ranges %d" % (la, lo, e["entryIndex"], e["polyRefs"], min(xs), max(xs), min(ys), max(ys), name, len(e["dateRanges"])))
            ax.fill(xs + xs[:1], ys + ys[:1], alpha=.6); ax.annotate("%s/%s#%d" % (la, lo, e["entryIndex"]), (sum(xs) / len(xs), sum(ys) / len(ys)), fontsize=7)
    for n, p in (("Caralis", (9.11, 39.22)), ("Olbia", (9.50, 40.92)), ("Ostia", (12.29, 41.73))): ax.plot(*p, "ko", ms=3); ax.annotate(n, p, fontsize=8)
    ax.set_xlim(7.5, 13); ax.set_ylim(37, 42.5); ax.set_aspect(1 / math.cos(math.radians(40))); ax.set_title(nm)
axs.flat[5].axis("off")
plt.tight_layout(); plt.savefig(r"C:\My stuff\ClaudeTest\mapper\exports\sardinia235_reuse.png", dpi=90)
