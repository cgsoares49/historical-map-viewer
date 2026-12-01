import sys, os, math, pickle
sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper")
import export_polity_polygons as X
X.DATA_DIR=r"C:\My stuff\mapper"
from shapely.geometry import Polygon, Point, LineString
from shapely.ops import unary_union
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
M=r"C:\My stuff\mapper"; EXP=r"C:\My stuff\ClaudeTest\mapper\exports"
P=X.parse_cst_pol_full(X.read_lines(M+r"\pols\125\POL025.PRN"))
K=(111.32*math.cos(math.radians(39.2)),110.57); fw=lambda p:(p[0]*K[0],p[1]*K[1]); bw=lambda p:(p[0]/K[0],p[1]/K[1])
GA=Polygon([fw(q) for q in P[676]["points"]]).buffer(0); HI=Polygon([fw(q) for q in P[677]["points"]]).buffer(0)
PERG=(27.1844,39.1328)
contact=GA.boundary.intersection(HI.boundary)
cp=[q for g in (contact.geoms if hasattr(contact,"geoms") else [contact]) for q in (g.coords if g.geom_type!="Point" else [g.coords[0]])]
west=min(cp,key=lambda q:q[0]); print("contact line westmost end",[round(v,4) for v in bw(west)],"| east end",[round(v,4) for v in bw(max(cp,key=lambda q:q[0]))])
HR,TR=float(sys.argv[3]) if len(sys.argv)>3 else 4.8, 3.6
HC=tuple(float(v) for v in sys.argv[1:3]) if len(sys.argv)>2 else tuple(bw((west[0]+1.0,west[1])))
hc=fw(HC); print("head centre",[round(v,4) for v in HC],"r",HR)
g=unary_union([Point(fw(PERG)).buffer(TR,resolution=12),Point(hc).buffer(HR,resolution=12)]).convex_hull
ring=[bw(q) for q in list(g.simplify(0.15).exterior.coords)[:-1]]
k=min(range(len(ring)),key=lambda i:math.dist(fw(ring[i]),fw(PERG))); ring=ring[k:]+ring[:k]
ring=[(round(x,4),round(y,4)) for x,y in ring]; A=Polygon([fw(q) for q in ring])
L=math.dist(fw(PERG),hc)
print("pts",len(ring),"valid",A.is_valid,"area %.0f km2"%A.area,"centreline %.1f km (%.1f days)"%(L,L/16.09))
for nm,gg in (("Galatians #676",GA),("Hierax #677",HI)):
    print("bite into %-15s %.1f km2 = %.0f%% of its area | head-tip covered: %s"%(nm,A.intersection(gg).area,100*A.intersection(gg).area/gg.area,A.contains(Point(min(gg.exterior.coords,key=lambda q:q[0])))))
print("covers Pergamum",A.contains(Point(fw(PERG))),"| bite is across BOTH heads:",A.intersects(GA) and A.intersects(HI))
pickle.dump({"ring":ring},open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"attalus_rings.pkl"),"wb"))
fig,ax=plt.subplots(figsize=(9,7))
for gg,c,l in ((GA,"#2ca02c","Galatians #676"),(HI,"#ff7f0e","Hierax #677")):
    xx,yy=zip(*[bw(q) for q in gg.exterior.coords]); ax.fill(xx,yy,color=c,alpha=.35); ax.plot(xx,yy,color=c,lw=1,label=l)
xx,yy=zip(*(ring+ring[:1])); ax.fill(xx,yy,color="#1f77b4",alpha=.35); ax.plot(xx,yy,color="#1f77b4",lw=1.2,label="Attalus (new)")
ax.plot(*PERG,"ko"); ax.annotate("Pergamum",PERG,xytext=(-45,6),textcoords="offset points")
ax.set_xlim(27.05,27.55); ax.set_ylim(38.95,39.3); ax.set_aspect(1/math.cos(math.radians(39.2))); ax.grid(alpha=.25); ax.legend(fontsize=7,loc="upper right"); plt.tight_layout()
plt.savefig(EXP+r"\pergamon0238_1_preview.png",dpi=95)
