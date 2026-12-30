exec(open("agron232_layers.py", encoding="utf-8").read().split("def land_polys")[0])
for k, ids in ((("125","025"), (803,805,807,808)), (("125","030"), (343,))):
    T = TL.get(k) or X.load_tile(*k); P = T["pol_by_index"]
    for e in T["par_entries"]:
        if e["entryIndex"] in ids:
            r,_ = X.build_combined_ring(e["polyRefs"], T["cst_by_index"], P); g = X.ring_to_polygon(r,[0]).buffer(0)
            print(k, e["entryIndex"], e["areaType"], e["polyRefs"], [round(x,2) for x in g.bounds], len(r), [(x["from"],x["name"][-28:]) for x in e["dateRanges"]])
