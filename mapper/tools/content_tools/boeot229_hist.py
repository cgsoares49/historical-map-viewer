exec(open("agron232_layers.py", encoding="utf-8").read().split("def land_polys")[0])
T = TL[("125","020")]
for e in T["par_entries"]:
    if e["entryIndex"] in (43,44,200,232,233,563,1056,1057):
        print(e["entryIndex"], [(r["from"], r["to"], r["name"], r["colorIndex"]) for r in e["dateRanges"] if r["from"] < -200 and (r["to"] == -1 or r["to"] > -280)])
