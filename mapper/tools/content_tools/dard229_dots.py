exec(open("agron232_layers.py", encoding="utf-8").read().split("def land_polys")[0])
M = r"C:\My stuff\mapper"
E = X.parse_par_full(X.read_lines(M + r"\polareas\130\PAR018.ASC"))
P = TL[("130","018")]["pol_by_index"]
print(sorted(E[0].keys()))
for e in E:
    names = " ".join(r["name"] for r in e["dateRanges"])
    if not any(k in names for k in ("Dardan","Celts - Scord","Autari","Celts","Paeon")): continue
    if not any(r["to"] == -1 or r["to"] > -300 for r in e["dateRanges"]): continue
    if e["polyRefs"] and X.is_transient(e["polyRefs"], P) and "Dardani" not in names: continue
    where = e.get("dotPoint") or ""
    print(e["entryIndex"], "T%s" % e["areaType"], "dot=%s" % (e["dotPoint"],), [(r["from"], r["to"], r["name"]) for r in e["dateRanges"] if r["to"] == -1 or r["to"] > -300], e["polyRefs"][:3], len(e["polyRefs"]))
from shapely.geometry import Polygon as Pg
for e in E:
    if e["entryIndex"] in (37,45,48):
        p = P[e["polyRefs"][0][0]-1000]["points"]; c = Pg(p).centroid; print("dot", e["entryIndex"], "centre %.2f,%.2f" % (c.x, c.y), "size %.2f x %.2f" % (max(q[0] for q in p)-min(q[0] for q in p), max(q[1] for q in p)-min(q[1] for q in p)))
