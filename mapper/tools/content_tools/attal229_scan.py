import os, re
exec(open("agron232_layers.py", encoding="utf-8").read().split("def land_polys")[0])
from collections import Counter
print(sorted(TL.keys()))
for k, T in TL.items():
    c = Counter(); ends = {}
    for e in T["par_entries"]:
        for r in e["dateRanges"]:
            n = r["name"]
            if re.search("Hierax|Pergam|Attal", n) and r["from"] < -200 and (r["to"] == -1 or r["to"] > -240):
                c[(n, r["from"], r["to"], r["colorIndex"], e["areaType"])] += 1; ends.setdefault((n, r["from"], r["to"], r["colorIndex"], e["areaType"]), []).append(e["entryIndex"])
    for key, v in sorted(c.items()):
        print(k, key, v, ends[key][:25])
print("---- all tiles")
for k in [("125","030"),("130","024")]:
    T = X.load_tile(*k); c = {}
    for e in T["par_entries"]:
        for r in e["dateRanges"]:
            n = r["name"]
            if re.search("Hierax|Pergam|Attal", n) and r["from"] < -200 and (r["to"] == -1 or r["to"] > -240):
                c.setdefault((n, r["from"], r["to"], r["colorIndex"], e["areaType"]), []).append(e["entryIndex"])
    for key, v in sorted(c.items()): print(k, key, v[:30])
