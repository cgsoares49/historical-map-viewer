exec(open("agron232_layers.py", encoding="utf-8").read().split("def land_polys")[0])
from par_pol_range_edit import locate_pol
T = TL[("125","020")]; P = T["pol_by_index"]
names = {}
for t in TL.values():
    for e in t["par_entries"]:
        for r in e["dateRanges"]:
            if r["name"].strip() == "Boeotia" or r["name"].startswith("Boeotia - "): names.setdefault((r["name"], r["colorIndex"]), []).append((r["from"], r["to"]))
for k, v in sorted(names.items()): print(k, len(v), v[0])
LP = locate_pol([l.encode("latin-1") for l in X.read_lines(r"C:\My stuff\mapper\pols\125\POL020.PRN")])
ids = (43, 44, 200, 232, 563)
area = [e for e in T["par_entries"] if e["areaType"] in (1, 2) and not e["dotPoint"] and not X.is_transient(e["polyRefs"], P)]
def nm(e):
    d = [r for r in e["dateRanges"] if r["from"] < -229.2 and (r["to"] == -1 or -229.2 <= r["to"])]
    return d[0]["name"] if d else "?"
seen = set()
for e in area:
    if e["entryIndex"] not in ids: continue
    for r, _ in e["polyRefs"]:
        n = r - 1000
        if r <= 1000 or n in seen: continue
        seen.add(n)
        o = [(x["entryIndex"], nm(x)) for x in area if any(rr == r for rr, _ in x["polyRefs"])]
        rg = [(a, b) for a, b, _ in LP[n]["ranges"]]
        lit = any(a not in (-9998.0, -9999.0) and a < -229.2 and (b == -1.0 or b >= -229.2) for a, b in rg)
        q = P[n]["points"]
        print(n, "(%.2f,%.2f)->(%.2f,%.2f)" % (*q[0], *q[-1]), "lit" if lit else "UNLIT", [i for i, _ in o], sorted({s.split(" - ")[0] for _, s in o}), rg[:5])
