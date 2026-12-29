# border segments of the four flipping entries: who is on the other side, and is the line lit after -229.4
exec(open("thess229b_look.py", encoding="utf-8").read().split("for e in T[")[0])
from par_pol_range_edit import locate_pol
L = X.read_lines(M + r"\pols\125\POL020.PRN"); LP = locate_pol([l.encode("latin-1") for l in L]); C = T["cst_by_index"]
FLIP = (833, 835, 583, 585)
def name(e):
    d = [r for r in e["dateRanges"] if r["from"] < -229.3 and (r["to"] == -1 or -229.3 <= r["to"])]
    return d[0]["name"] if d else "?"
area = [e for e in T["par_entries"] if e["areaType"] == 1 and not e["dotPoint"] and not X.is_transient(e["polyRefs"], P)]
for i in FLIP:
    e = next(e for e in T["par_entries"] if e["entryIndex"] == i); print("entry", i, len(e["polyRefs"]), "refs")
    for r, fl in e["polyRefs"]:
        if r <= 1000: continue
        n = r - 1000; q = P[n]["points"]
        others = [(o["entryIndex"], name(o)) for o in area if o["entryIndex"] != i and any(rr == r for rr, _ in o["polyRefs"])]
        lit = [(a, b) for a, b, _ in LP[n]["ranges"] if a != -9998.0 and a != -9999.0 and a < -229.3 and (b == -1.0 or -229.3 <= b)]
        inside = others and all(o[0] in FLIP or "Aetol" in o[1] for o in others)
        print("   POL", n, "%d pts (%.2f,%.2f)->(%.2f,%.2f)" % (len(q), *q[0], *q[-1]), "lit" if lit else "UNLIT", "" if inside else "FRONTIER", others, [(a, b) for a, b, _ in LP[n]["ranges"]][:4])
