exec(open("agron232_layers.py", encoding="utf-8").read().split("def land_polys")[0])
T = TL[("125","020")]; P = T["pol_by_index"]
for e in T["par_entries"]:
    nm = " / ".join(r["name"] for r in e["dateRanges"] if r["to"] == -1 or (r["to"] > -300 and r["from"] < -200))
    if any(k in nm for k in ("Athens","Piraeus","Munych","Sunium","Salamis","Rhamnus","Eleusis")):
        r, _ = X.build_combined_ring(e["polyRefs"], T["cst_by_index"], P); g = X.ring_to_polygon(r, [0]) if len(r) > 2 else None
        p = g.representative_point() if g else None
        print(e["entryIndex"], "T%s dot=%s" % (e["areaType"], e["dotPoint"]), "(%.3f,%.3f) a=%.5f bounds=%s" % (p.x, p.y, g.area, ["%.3f" % v for v in g.bounds]) if g else "", [(r["from"], r["to"], r["name"], r["colorIndex"]) for r in e["dateRanges"] if r["from"] < -200 and (r["to"] == -1 or r["to"] > -265)], e["polyRefs"][:14])
