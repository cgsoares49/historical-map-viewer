exec(open("agron232_layers.py", encoding="utf-8").read().split("def land_polys")[0])
T = TL[("125","020")]; P = T["pol_by_index"]
for e in T["par_entries"]:
    if e["entryIndex"] == 911 or any("Garrison" in r["name"] for r in e["dateRanges"]):
        x = [p for rf, _ in e["polyRefs"] if rf > 1000 for p in P[rf-1000]["points"]]
        if not x or (e["entryIndex"] != 911 and not any(r["from"] > -335 and r["from"] < -200 for r in e["dateRanges"])): continue
        print(e["entryIndex"], e["polyRefs"], "(%.3f,%.3f) %.3fx%.3f n=%d" % (sum(p[0] for p in x)/len(x), sum(p[1] for p in x)/len(x), max(p[0] for p in x)-min(p[0] for p in x), max(p[1] for p in x)-min(p[1] for p in x), len(x)), [(r["from"], r["to"], r["name"], r["colorIndex"]) for r in e["dateRanges"]])
x = P[846]["points"]; print("846", x)
