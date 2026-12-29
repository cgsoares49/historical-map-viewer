exec(open("agron232_layers.py", encoding="utf-8").read().split("def land_polys")[0])
from par_pol_range_edit import locate_pol
T = TL[("125","020")]; P = T["pol_by_index"]
LP = locate_pol([l.encode("latin-1") for l in X.read_lines(r"C:\My stuff\mapper\pols\125\POL020.PRN")])
area = [e for e in T["par_entries"] if e["areaType"] in (1, 2) and not e["dotPoint"] and not X.is_transient(e["polyRefs"], P)]
def nm(e):
    d = [r for r in e["dateRanges"] if r["from"] < -229.2 and (r["to"] == -1 or -229.2 <= r["to"])]
    return d[0]["name"] if d else "?"
e = next(x for x in area if x["entryIndex"] == 1056)
for r, _ in e["polyRefs"]:
    n = r - 1000
    if r <= 1000: print("coast ref", r); continue
    o = [(x["entryIndex"], nm(x)) for x in area if x["entryIndex"] != 1056 and any(rr == r for rr, _ in x["polyRefs"]) and nm(x) not in ("?", "UNKNOWN")]
    q = P[n]["points"]
    print(n, "(%.2f,%.2f)->(%.2f,%.2f)" % (*q[0], *q[-1]), [i for i, _ in o], [(a, b) for a, b, _ in LP[n]["ranges"]])
