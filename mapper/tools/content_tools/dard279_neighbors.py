# who touches the traced Dardanian outline at any date -279.2..-229 (look only)
exec(open("thess229_plot.py", encoding="utf-8").read().split("def col(n)")[0])
from shapely.geometry import Polygon
from shapely.ops import unary_union
src = open("dard229_kingdom_plot.py", encoding="utf-8").read()
exec(src[src.index("T = [("):src.index("x, y = zip(*(K")])
KP = Polygon(K)
print("K bounds", [round(v,2) for v in KP.bounds], "area", round(KP.area,3))
NB = []
for key, T in TL.items():
    for e in T["par_entries"]:
        if not e["polyRefs"] or e["dotPoint"] or X.is_transient(e["polyRefs"], T["pol_by_index"]): continue
        rs = [r for r in e["dateRanges"] if r["from"] < -229 and (r["to"] == -1 or r["to"] > -279.2)]
        if not rs: continue
        ring, _ = X.build_combined_ring(e["polyRefs"], T["cst_by_index"], T["pol_by_index"]); g = X.ring_to_polygon(ring, [0])
        if g is None or g.is_empty: continue
        g = g.buffer(0)
        a = g.intersection(KP).area
        if a > 0.001 or g.distance(KP) < 0.15:
            NB.append((key, e["entryIndex"], e["areaType"], g, rs))
            print(key, e["entryIndex"], "T%s" % e["areaType"], "in K %.3f" % a, [(r["from"], r["to"], r["name"]) for r in rs], "refs", e["polyRefs"])
