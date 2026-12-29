exec(open("agron232_layers.py", encoding="utf-8").read().split("def land_polys")[0])
T = TL[("125","020")]; P = T["pol_by_index"]
for e in T["par_entries"]:
    if e["entryIndex"] in (982,983,1043,1044,1045,1078) or any(("Pirae" in r["name"] or "Peirae" in r["name"] or "Munych" in r["name"] or "Munich" in r["name"] or "Souni" in r["name"] or "Suni" in r["name"]) for r in e["dateRanges"]):
        rs = e["dateRanges"]
        near = [r for r in rs if r["from"] < -228 and (r["to"] == -1 or r["to"] > -330)]
        x = [p for rf, _ in e["polyRefs"] if rf > 1000 for p in P[rf-1000]["points"]]
        print(e["entryIndex"], "T%s" % e["areaType"], e["polyRefs"][:6], "lon %.3f-%.3f lat %.3f-%.3f n=%d" % (min(p[0] for p in x), max(p[0] for p in x), min(p[1] for p in x), max(p[1] for p in x), len(x)) if x else "coast ref", "| %d ranges:" % len(rs), [(r["from"], r["to"], r["name"], r["colorIndex"]) for r in near][-8:] or [(r["from"], r["to"], r["name"]) for r in rs][:6])
