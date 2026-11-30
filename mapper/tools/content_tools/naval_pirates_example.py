import sys,math,pickle,os
sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper")
import export_polity_polygons as X
X.DATA_DIR=r"C:\My stuff\mapper"
from shapely.geometry import Polygon,LineString,Point,box
from shapely.ops import unary_union
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
TMP=os.environ["TMPD"]
KX=111.32*math.cos(math.radians(37.0)); KY=110.57
fw=lambda p:((p[0]-21.0)*KX,(p[1]-35.0)*KY); bw=lambda p:(p[0]/KX+21.0,p[1]/KY+35.0)
km=math.dist
R=pickle.load(open(TMP+"/pir_routes.pkl","rb"))
land=[]
for lon in ("020","025"):
    T=X.load_tile("125",lon)
    for e in T["par_entries"]:
        if e["areaType"]!=1 or not e["polyRefs"]: continue
        if not any(d["name"]=="UNKNOWN" and d["from"]<=-9000 for d in e["dateRanges"]): continue
        try:
            ring,has=X.build_combined_ring(e["polyRefs"],T["cst_by_index"],T["pol_by_index"])
            if not has or len(ring)<4: continue
            P=X.ring_to_polygon(ring,[0]).buffer(0)
        except Exception: continue
        b=P.bounds
        if b[2]<21.0 or b[0]>25.6 or b[3]<35.0 or b[1]>38.8: continue
        for g in (P.geoms if hasattr(P,"geoms") else [P]): land.append(Polygon([fw(q) for q in g.exterior.coords]).buffer(0))
LAND=unary_union(land)
def dens(w,step=0.5):
    o=[w[0]]
    for a,b in zip(w,w[1:]):
        n=max(1,int(km(a,b)/step))
        for k in range(1,n+1): o.append((a[0]+(b[0]-a[0])*k/n,a[1]+(b[1]-a[1])*k/n))
    return o
def offshore(P,clr=1.8):
    c=fw(P)
    for rad in [0.25*k for k in range(0,40)]:
        best=None
        for ang in range(0,360,10):
            q=(c[0]+rad*math.cos(math.radians(ang)),c[1]+rad*math.sin(math.radians(ang)))
            if not LAND.contains(Point(q)) and Point(q).distance(LAND)>=clr:
                if best is None or Point(q).distance(LAND)>best[0]: best=(Point(q).distance(LAND),q)
        if best: return bw(best[1])
    return P
OFF={}
def snake(route,seed,rt=2.4,rh=2.8):
    route=list(route)
    for idx in (0,-1):
        k=tuple(round(v,3) for v in route[idx])
        if k not in OFF: OFF[k]=offshore(route[idx])
        route[idx]=OFF[k]
    print("   endpoints moved to",[tuple(round(v,3) for v in route[0]),tuple(round(v,3) for v in route[-1])])
    w=[fw(p) for p in route]; pts=dens(w); n=len(pts); cum=[0]
    for p,q in zip(pts,pts[1:]): cum.append(cum[-1]+km(p,q))
    L=cum[-1]; res=[]
    for i,p in enumerate(pts):
        u=pts[max(i-1,0)]; v=pts[min(i+1,n-1)]; dx,dy=v[0]-u[0],v[1]-u[1]; d=math.hypot(dx,dy) or 1
        env=min(1,cum[i]/25)*min(1,(L-cum[i])/25)
        off=0.9*env*(math.sin(2*math.pi*cum[i]/70+seed)+0.5*math.sin(2*math.pi*cum[i]/26+seed+1.1))/1.5
        q=(p[0]-dy/d*off,p[1]+dx/d*off)
        res.append(q if (Point(q).distance(LAND)>=2.0 or i<12 or i>n-12) else p)
    for _ in range(3): res=[res[0]]+[((res[i-1][0]+2*res[i][0]+res[i+1][0])/4,(res[i-1][1]+2*res[i][1]+res[i+1][1])/4) for i in range(1,n-1)]+[res[-1]]
    res[0]=w[0]; res[-1]=w[-1]
    cum=[0]
    for p,q in zip(res,res[1:]): cum.append(cum[-1]+km(p,q))
    L=cum[-1]; r=[]
    for i,p in enumerate(res):
        base=3.0+0.12*math.sin(2*math.pi*6*cum[i]/L+0.7)
        dl=Point(p).distance(LAND)
        rr=min(base,max(2.0,dl-0.2)) if (i>12 and i<n-12) else base
        if cum[i]<6: f=1-cum[i]/6; rr=rr*(1-f)+rt*f
        if L-cum[i]<6: f=1-(L-cum[i])/6; rr=rr*(1-f)+rh*f
        r.append(rr)
    for _ in range(4): r=[r[0]]+[(r[i-1]+2*r[i]+r[i+1])/4 for i in range(1,n-1)]+[r[-1]]
    G=unary_union([Point(p).buffer(rr,resolution=10) for p,rr in zip(res,r)])
    assert G.geom_type=="Polygon",G.geom_type
    ring=[bw(q) for q in LineString(list(G.exterior.coords)).simplify(0.35).coords][:-1]
    ring=[(round(x,4),round(y,4)) for x,y in ring]
    P=Polygon([fw(q) for q in ring])
    return ring,[bw(p) for p in res],L,P
out={}
for key,nm,seed in (("A","legA Aulis->Rhamnous",0.8),("B","legB Rhamnous->Chania(Cydonia)",1.9)):
    ring,cl,L,P=snake(R[nm],seed)
    isl=P.intersection(LAND).area
    print("%s: centreline %.0f km (%.1f d at 16 km/d) | ring pts %d valid %s area %.0f km2 mean width %.1f km | land overlap %.1f km2"%(key,L,L/16.09,len(ring),P.is_valid,P.area,2*P.area/P.length,isl))
    out[key]={"ring":ring,"centre":cl}
pickle.dump(out,open(TMP+"/pir_snakes.pkl","wb"))
fig,axs=plt.subplots(1,2,figsize=(15,9),gridspec_kw={"width_ratios":[1,1.4]})
for ax,box_,key in ((axs[0],(23.4,24.3,38.0,38.55),"A"),(axs[1],(23.2,25.0,35.3,38.5),"B")):
    lg=LAND.intersection(box(*fw((box_[0]-.3,box_[2]-.3)),*fw((box_[1]+.3,box_[3]+.3))))
    for gg in (lg.geoms if hasattr(lg,"geoms") else [lg]):
        xs,ys=zip(*[bw(q) for q in gg.exterior.coords]); ax.fill(xs,ys,color="#ddd"); ax.plot(xs,ys,color="#888",lw=.4)
    for k,c in (("A","#c0392b"),("B","#1f77b4")):
        rg=out[k]["ring"]; ax.fill([q[0] for q in rg],[q[1] for q in rg],color=c,alpha=.5,label="snake %s"%k)
    for nm,P in (("Aulis",(23.595,38.395)),("Rhamnous",(24.0,38.215)),("Sounion",(24.02,37.65)),("Cydonia",(24.02,35.515)),("Chalcis",(23.6,38.46))): ax.plot(*P,"ko",ms=4); ax.annotate(nm,P,fontsize=8)
    ax.set_xlim(box_[0],box_[1]); ax.set_ylim(box_[2],box_[3]); ax.set_aspect(1/math.cos(math.radians(37))); ax.legend(fontsize=8)
fig.savefig(r"C:\My stuff\ClaudeTest\mapper\exports\aetolia0238_pirates_preview_v3.png",dpi=70,bbox_inches="tight")
# where is the overlap?
for key in ("A","B"):
    P=Polygon([fw(q) for q in out[key]["ring"]]).buffer(0); ov=P.intersection(LAND)
    parts=list(ov.geoms) if hasattr(ov,"geoms") else [ov]
    parts=sorted([p for p in parts if p.area>1.0],key=lambda g:-g.area)[:6]
    print(key,"overlap pieces >1 km2:",[("%.0f km2 at %.3f,%.3f"%((p.area,)+bw((p.centroid.x,p.centroid.y)))) for p in parts])
for key in ("A",):
    cl=[fw(p) for p in out[key]["centre"]]
    print("centre clearance (km) every ~4 km:",[("%.0f:%.1f"%(i*0.5,Point(q).distance(LAND))) for i,q in enumerate(cl) if i%8==0])
    print("route pts (lon,lat):",[tuple(round(v,3) for v in p) for p in R["legA Aulis->Rhamnous"]])
