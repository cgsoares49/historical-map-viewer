exec(open("agron232_layers.py", encoding="utf-8").read().split("def land_polys")[0])
from shapely.geometry import Point
T = TL[("125","020")]; P = T["pol_by_index"]; E = {e["entryIndex"]: e for e in T["par_entries"]}
from par_pol_range_edit import locate_pol
body = open(r"C:\My stuff\mapper\pols\125\POL020.PRN","rb").read().rstrip(b"\x1a").rstrip(b"\r\n").split(b"\r\n"); L = locate_pol(body)
def geo(i):
    r,_ = X.build_combined_ring(E[i]["polyRefs"], T["cst_by_index"], P); return X.ring_to_polygon(r,[0]).buffer(0)
for i,e in E.items():
    if e["polyRefs"] and not e["dotPoint"] and not X.is_transient(e["polyRefs"],P):
        try: g=geo(i)
        except Exception: continue
        if g.contains(Point(22.22,37.27)): print("contains athenaeum", i, [(r["from"],r["to"],r["name"]) for r in e["dateRanges"] if r["to"]==-1 or r["to"]>-240][:3])
users={}
for i,e in E.items():
    for ref in e["polyRefs"]:
        r = ref[0] if isinstance(ref,(list,tuple)) else ref.get("ref") if isinstance(ref,dict) else ref
        if r>=1000: users.setdefault(r-1000,[]).append(i)
def nm(i):
    return "/".join(r["name"] for r in E[i]["dateRanges"] if r["from"]<=-229.2 and (r["to"]==-1 or r["to"]>-229.2))
for i in (517,953,1129):
    print("==",i,[(r["from"],r["to"],r["name"],r["colorIndex"]) for r in E[i]["dateRanges"] if r["from"]<0 and (r["to"]==-1 or r["to"]>-260)], E[i]["polyRefs"])
    for ref,us in users.items():
        if i in us:
            print("  pol",ref,[(j,nm(j)) for j in us if j!=i],"ranges",[(a,b) for a,b,_ in L[ref]["ranges"]][-4:])
from shapely.affinity import scale
c = scale(Point(22.22,37.27).buffer(1,24),0.041,0.038)
for i in (1121,771,185,870):
    g=geo(i); print("overlap", i, c.intersection(g).area/c.area, "dist edge", g.exterior.distance(Point(22.22,37.27)))
