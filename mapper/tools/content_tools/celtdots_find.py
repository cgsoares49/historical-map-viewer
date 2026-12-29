# Celt tribal dots inside the Scordisci area that are still on after -279.2 (look only)
exec(open("agron232_layers.py", encoding="utf-8").read().split("def land_polys")[0])
from shapely.geometry import Point, Polygon
M = r"C:\My stuff\mapper"
T = TL[("130","018")]
def ring(tile, e):
    r, _ = X.build_combined_ring(e["polyRefs"], tile["cst_by_index"], tile["pol_by_index"]); return X.ring_to_polygon(r, [0]).buffer(0)
S = ring(T, next(e for e in T["par_entries"] if e["entryIndex"] == 294))
print("Scordisci bounds", [round(v,2) for v in S.bounds], "tiles loaded", len(TL))
for key, tile in TL.items():
    for e in tile["par_entries"]:
        rs = [r for r in e["dateRanges"] if "Celt" in r["name"] and (r["to"] == -1 or r["to"] > -279.2)]
        if not rs or not (e["dotPoint"] or e["areaType"] == 0): continue
        if e["dotPoint"]: p = Point(*e["dotPoint"])
        else: p = Polygon(tile["pol_by_index"][e["polyRefs"][0][0]-1000]["points"]).centroid
        if S.distance(p) < 0.25: print(key, e["entryIndex"], "T%s" % e["areaType"], "dot" if e["dotPoint"] else "poly", (round(p.x,2), round(p.y,2)), "inside" if S.contains(p) else "near %.2f" % S.distance(p), [(r["from"], r["to"], r["name"]) for r in rs])
