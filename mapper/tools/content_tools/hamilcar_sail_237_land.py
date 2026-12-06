import sys,math,pickle
sys.path.insert(0, r"C:\my stuff\claudetest\mapper")
import export_polity_polygons as X
X.DATA_DIR=r"C:\My stuff\mapper"
from shapely.geometry import Polygon
from shapely.ops import unary_union
KX=111.32*math.cos(math.radians(37.0)); KY=110.57
fw=lambda p:((p[0]-0.0)*KX,(p[1]-35.0)*KY)
land=[]
for lon in ("350","355","000","005","010"):
    T=X.load_tile("125",lon); n=0
    for e in T["par_entries"]:
        if e["areaType"]!=1 or not e["polyRefs"]: continue
        if not any(d["name"]=="UNKNOWN" and d["from"]<=-9000 for d in e["dateRanges"]): continue
        try:
            ring,has=X.build_combined_ring(e["polyRefs"],T["cst_by_index"],T["pol_by_index"])
            if not has or len(ring)<4: continue
            P=X.ring_to_polygon(ring,[0]).buffer(0)
        except Exception as ex: continue
        for g in (P.geoms if hasattr(P,"geoms") else [P]):
            land.append(Polygon([fw(q) for q in g.exterior.coords]).buffer(0)); n+=1
    print(lon,n)
LAND=unary_union(land); print(LAND.area, LAND.bounds)
pickle.dump(LAND,open("land.pkl","wb"))
