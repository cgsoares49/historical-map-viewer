r"""Deccan -230 (Linn Atlas): what MAPPER holds. PNG only, reads canonical."""
import sys, os, math, pickle, re
sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper"); sys.stdout.reconfigure(encoding="utf-8")
import export_polity_polygons as X
X.DATA_DIR = r"C:\My stuff\mapper"
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
E = r"C:\My stuff\ClaudeTest\mapper\exports"; DATE = -230.0
ents, names = [], {}
for la in ("110", "105", "100", "095"):
    for lo in ("070", "075", "080"):
        try: T = X.load_tile(la, lo)
        except Exception as ex: print("no tile", la, lo); continue
        for e in T["par_entries"]:
            for d in e["dateRanges"]:
                if re.search("atavahan|andhra|rathik|rashtrik|sala|satiya|chola|chera|pandy", d["name"], re.I):
                    names.setdefault((d["name"], la + "/" + lo), []).append((e["entryIndex"], d["from"], d["to"], d.get("colorIndex")))
            if e["areaType"] not in (1, 2): continue
            d = [d for d in e["dateRanges"] if d["from"] <= DATE < d["to"]]
            if not d or X.is_transient(e["polyRefs"], T["pol_by_index"]): continue
            try:
                ring, _ = X.build_combined_ring(e["polyRefs"], T["cst_by_index"], T["pol_by_index"]); s = X.ring_to_polygon(ring, [0]).buffer(0)
            except Exception: continue
            ents.append((la + "/" + lo, e["entryIndex"], d[0]["name"], s, e["areaType"]))
for k, v in sorted(names.items()): print(k, v[:5], len(v))
pickle.dump(ents, open(E + r"\deccan230.pkl", "wb"))
km = lambda s: s.area * 111.32 * 110.57 * math.cos(math.radians(17))
print("--- big areas at -230")
for t, i, n, s, a in ents:
    if km(s) > 1500: print(t, i, n, "type%d" % a, round(km(s)), [round(v, 1) for v in s.bounds])
def polys(g): return [p for p in getattr(g, "geoms", [g]) if p.geom_type == "Polygon"]
col = {}
pal = ["#dddddd", "#f4a460", "#6a8fe0", "#d8b878", "#c890c0", "#80c0b0", "#b0a090", "#e8d070", "#c07040", "#a0d080", "#f0b0b0"]
fig, ax = plt.subplots(figsize=(13, 13), dpi=110)
for t, i, n, s, a in ents:
    base = n.split(" - ")[0]
    if base not in col: col[base] = "#f4a460" if base.startswith("Maurya") else "#dddddd" if base == "UNKNOWN" else pal[2 + len(col) % 9]
    for p in polys(s): ax.fill(*p.exterior.xy, fc=col[base], ec="#555555", lw=0.6)
    if km(s) > 4000: q = s.representative_point(); ax.text(q.x, q.y, "%s #%d\n%s" % (t, i, base[:22]), fontsize=6.5, ha="center", bbox=dict(fc="white", ec="none", alpha=.7))
ax.set_xlim(70, 85); ax.set_ylim(8, 23); ax.set_aspect(1.04); ax.set_title("Deccan: what MAPPER shows at -230")
fig.tight_layout(); fig.savefig(E + r"\deccan230_now.png")
