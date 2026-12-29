# what the map shows north of Paeonia at -229.9 (look only)
exec(open("thess229_plot.py", encoding="utf-8").read().split("def col(n)")[0].replace('cache = {}', 'cache = {}'))
import matplotlib.colors as mc
from shapely.geometry import box
AREA = box(19.6, 41.3, 23.0, 44.0)
prim = {}
for l in open(M + r"\primaries.txt", encoding="latin-1").read().splitlines()[1:]:
    p = [s.strip() for s in l.split(",")]
    if len(p) >= 5: prim[p[1]] = tuple(int(v)/255 for v in p[2:5])
items = []
for key, T in TL.items():
    for e in T["par_entries"]:
        if not e["polyRefs"] or X.is_transient(e["polyRefs"], T["pol_by_index"]): continue
        dr = X.match_date(e["dateRanges"], -229.9)
        if not dr: continue
        d = dr[0] if isinstance(dr, (list, tuple)) else dr
        try:
            ring, _ = X.build_combined_ring(e["polyRefs"], T["cst_by_index"], T["pol_by_index"]); g = X.ring_to_polygon(ring, [0])
        except Exception as ex: print("ring fail", key, e["entryIndex"], ex); continue
        if g is None or g.is_empty: continue
        g = g.buffer(0)
        if g.intersects(AREA):
            items.append((key, e["entryIndex"], e["areaType"], e["dotPoint"], d["name"], d["colorIndex"], g, [(r["from"], r["to"], r["name"]) for r in e["dateRanges"] if r["to"] == -1 or r["to"] > -300]))
for key, i, at, dot, nm, c, g, rs in items:
    if nm.split(" - ")[0] in ("Dardani", "Celts") or "Scord" in nm or "Autari" in nm or (at != 1 and "UNKNOWN" not in nm):
        p = g.representative_point(); print(key[0], key[1], "PAR", i, "T%s" % at, "dot" if dot else "", nm, c, "(%.2f,%.2f)" % (p.x, p.y), "a=%.3f" % g.area, rs)
fig, ax = plt.subplots(figsize=(11, 11))
for key, i, at, dot, nm, c, g, rs in sorted(items, key=lambda it: it[2] != 1):
    base_name = nm.split(" - ")[0]
    fc = {"Dardani": "#c0c070", "Celts": "#e08080"}.get(base_name, "#e8e4c8" if "Macedon" in nm else ("#b0c8e8" if "Illyr" in nm else "#e4e4dc"))
    for q in getattr(g, "geoms", [g]):
        x, y = zip(*q.exterior.coords); ax.fill(x, y, color=fc, lw=0); ax.plot(x, y, color="#555544", lw=.5)
    if g.intersection(AREA).area > 0.03 or base_name in ("Dardani", "Celts"):
        p = g.intersection(AREA).representative_point(); ax.text(p.x, p.y, "%s %d" % (nm, i), fontsize=6, ha="center")
for n, (x, y) in {"Scupi": (21.43, 42.0), "Naissus": (21.9, 43.32), "Bylazora": (21.75, 41.75), "Stobi": (21.97, 41.55), "Singidunum": (20.45, 44.8), "Scodra": (19.5, 42.07)}.items():
    ax.plot(x, y, "k^", ms=4); ax.text(x, y + .03, n, fontsize=8)
ax.set_xlim(19.6, 23.0); ax.set_ylim(41.3, 44.0); ax.set_aspect(1.35)
plt.tight_layout(); plt.savefig(EXP + r"\dard229_area.png", dpi=110)
