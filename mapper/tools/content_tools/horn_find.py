# who lies along Macedonia's east side at -229.5 (look only)
exec(open("agron232_layers.py", encoding="utf-8").read().split("def land_polys")[0])
from shapely.geometry import box, Point
W = box(22.2, 40.9, 23.6, 42.7); AR = []
for key, T in TL.items():
    for e in T["par_entries"]:
        if e["areaType"] != 1 or e["dotPoint"] or not e["polyRefs"] or X.is_transient(e["polyRefs"], T["pol_by_index"]): continue
        d = [r for r in e["dateRanges"] if r["from"] < -229.5 and (r["to"] == -1 or -229.5 <= r["to"])]
        if not d: continue
        r, _ = X.build_combined_ring(e["polyRefs"], T["cst_by_index"], T["pol_by_index"]); g = X.ring_to_polygon(r, [0])
        if g is None or g.is_empty: continue
        g = g.buffer(0)
        if g.intersects(W) and "UNKNOWN" not in d[0]["name"]:
            AR.append((key, e["entryIndex"], d[0]["name"], g))
for key, i, n, g in AR:
    near = [p for p in ((22.69,42.13),(22.88,41.34),(22.3334,42.4703)) if g.distance(Point(p)) < 0.02]
    print(key[1], i, n, [round(v,2) for v in g.bounds], "touches", near)
