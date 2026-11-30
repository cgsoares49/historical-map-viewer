import sys,math,heapq,pickle,os
sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper")
import export_polity_polygons as X
X.DATA_DIR=r"C:\My stuff\mapper"
import shapely, numpy as np
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
LAT0=37.7; KX=111.32*math.cos(math.radians(LAT0)); KY=110.57
fw=lambda p:((p[0]-22.5)*KX,(p[1]-36.9)*KY); bw=lambda p:(p[0]/KX+22.5,p[1]/KY+36.9)
km=math.dist
TMP=os.environ["TMPD"]
BB=(22.4,36.8,24.2,38.2)
T=X.load_tile("125","020")
print("PAR020",len(T["par_entries"]),"POL020",len(T["pol_by_index"]))
land=[]
for e in T["par_entries"]:
    if e["areaType"]!=1 or not e["polyRefs"]: continue
    if not any(d["name"]=="UNKNOWN" and d["from"]<=-9000 for d in e["dateRanges"]): continue
    try:
        ring,has=X.build_combined_ring(e["polyRefs"],T["cst_by_index"],T["pol_by_index"])
        if not has or len(ring)<4: continue
        P=X.ring_to_polygon(ring,[0]).buffer(0)
    except Exception: continue
    b=P.bounds
    if b[2]<BB[0] or b[0]>BB[2] or b[3]<BB[1] or b[1]>BB[3]: continue
    for g in (P.geoms if hasattr(P,"geoms") else [P]): land.append(Polygon([fw(q) for q in g.exterior.coords]).buffer(0))
LAND=unary_union(land); print("land polys",len(land),"valid",LAND.is_valid)
A=(23.6470,37.9400); B=(22.797,37.567)       # Piraeus, Nauplia
BBk=(fw((BB[0],BB[1])),fw((BB[2],BB[3]))); x0,y0=BBk[0]; x1,y1=BBk[1]
CELL=1.0; nx=int((x1-x0)/CELL)+1; ny=int((y1-y0)/CELL)+1
XX,YY=np.meshgrid(x0+np.arange(nx)*CELL,y0+np.arange(ny)*CELL)
strict=shapely.contains_xy(LAND.buffer(3.4),XX.ravel(),YY.ravel()).reshape(ny,nx)
loose=shapely.contains_xy(LAND.buffer(0.8),XX.ravel(),YY.ravel()).reshape(ny,nx)
dA=np.hypot(XX-fw(A)[0],YY-fw(A)[1]); dB=np.hypot(XX-fw(B)[0],YY-fw(B)[1])
blk=np.where((dA<10)|(dB<10),loose,strict)
cell=lambda p:(int(round((fw(p)[0]-x0)/CELL)),int(round((fw(p)[1]-y0)/CELL)))
def nearest_free(p):
    c=cell(p)
    for r in range(0,25):
        for dx in range(-r,r+1):
            for dy in range(-r,r+1):
                v=(c[0]+dx,c[1]+dy)
                if 0<=v[0]<nx and 0<=v[1]<ny and not blk[v[1],v[0]]: return v
s=nearest_free(A); g=nearest_free(B)
q=[(0,s)]; came={}; cost={s:0}
nb=[(1,0,1),(-1,0,1),(0,1,1),(0,-1,1),(1,1,1.4142),(1,-1,1.4142),(-1,1,1.4142),(-1,-1,1.4142)]
while q:
    _,u=heapq.heappop(q)
    if u==g: break
    for dx,dy,w in nb:
        v=(u[0]+dx,u[1]+dy)
        if not(0<=v[0]<nx and 0<=v[1]<ny) or blk[v[1],v[0]]: continue
        c=cost[u]+w
        if c<cost.get(v,1e18): cost[v]=c; came[v]=u; heapq.heappush(q,(c+math.hypot(v[0]-g[0],v[1]-g[1]),v))
path=[g]
while path[-1]!=s: path.append(came[path[-1]])
pts=[fw(A)]+[(x0+c[0]*CELL,y0+c[1]*CELL) for c in path[::-1]]+[fw(B)]
out=[pts[0]]; i=0
while i<len(pts)-1:
    j=len(pts)-1
    while j>i+1:
        d=LineString([pts[i],pts[j]]).distance(LAND)
        near=(km(pts[i],fw(A))<10 or km(pts[j],fw(A))<10 or km(pts[i],fw(B))<10 or km(pts[j],fw(B))<10)
        if d>(0.8 if near else 3.4): break
        j-=1
    out.append(pts[j]); i=j
def dens(w,step=0.5):
    o=[w[0]]
    for a,b in zip(w,w[1:]):
        n=max(1,int(km(a,b)/step))
        for k in range(1,n+1): o.append((a[0]+(b[0]-a[0])*k/n,a[1]+(b[1]-a[1])*k/n))
    return o
pts=dens(out); n=len(pts); cum=[0]
for p,qq in zip(pts,pts[1:]): cum.append(cum[-1]+km(p,qq))
L=cum[-1]
# light meander + smoothing (kept clear of land)
res=[]
for i,p in enumerate(pts):
    u=pts[max(i-1,0)]; v=pts[min(i+1,n-1)]; dx,dy=v[0]-u[0],v[1]-u[1]; d=math.hypot(dx,dy) or 1
    env=min(1,cum[i]/25)*min(1,(L-cum[i])/25)
    off=0.9*env*(math.sin(2*math.pi*cum[i]/70+0.8)+0.5*math.sin(2*math.pi*cum[i]/26+1.9))/1.5
    qq=(p[0]-dy/d*off,p[1]+dx/d*off)
    ok=Point(qq).distance(LAND)>=3.3 or km(qq,fw(A))<10 or km(qq,fw(B))<10
    res.append(qq if ok else p)
for _ in range(3): res=[res[0]]+[((res[i-1][0]+2*res[i][0]+res[i+1][0])/4,(res[i-1][1]+2*res[i][1]+res[i+1][1])/4) for i in range(1,n-1)]+[res[-1]]
res[0]=fw(A); res[-1]=fw(B)
cum=[0]
for p,qq in zip(res,res[1:]): cum.append(cum[-1]+km(p,qq))
L=cum[-1]
r=[]
for i in range(n):
    s_=cum[i]/L; rr=3.0+0.12*math.sin(2*math.pi*(6*s_)+0.7)
    if cum[i]<6: f=1-cum[i]/6; rr=rr*(1-f)+2.4*f
    if L-cum[i]<6: f=1-(L-cum[i])/6; rr=rr*(1-f)+2.8*f
    r.append(rr)
G=unary_union([Point(p).buffer(rr,resolution=10) for p,rr in zip(res,r)])
assert G.geom_type=="Polygon",G.geom_type
print("centreline %.0f km (%.1f days at 16 km/day) raw area %.0f km2 over land %.2f km2 mean width %.1f km"%(L,L/16.09,G.area,G.intersection(LAND).area,2*G.area/G.length))
ring=[bw(q) for q in LineString(list(G.exterior.coords)[:-1]+[G.exterior.coords[0]]).simplify(0.35).coords][:-1]
ring=[(round(x,4),round(y,4)) for x,y in ring]
P=Polygon([fw(q) for q in ring]); print("ring pts",len(ring),"valid",P.is_valid,"area %.0f"%P.area,"over land %.2f"%P.intersection(LAND).area)
pickle.dump({"ring":ring,"centre":[bw(p) for p in res]},open(TMP+"/macedon_naval.pkl","wb"))
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
fig,ax=plt.subplots(figsize=(10,9))
lg=LAND.intersection(box(*fw((22.3,36.7)),*fw((24.3,38.4))))
for gg in (lg.geoms if hasattr(lg,"geoms") else [lg]):
    xs,ys=zip(*[bw(q) for q in gg.exterior.coords]); ax.fill(xs,ys,color="#ddd"); ax.plot(xs,ys,color="#888",lw=.5)
ax.fill([q[0] for q in ring],[q[1] for q in ring],color="#c0392b",alpha=.5); ax.plot(*zip(*[bw(p) for p in res]),"k-",lw=.5)
for nm,p in (("Piraeus",A),("Nauplia",B),("Argos",(22.733,37.633))): ax.plot(*p,"ko",ms=4); ax.annotate(nm,p,fontsize=9)
ax.set_xlim(22.4,24.2); ax.set_ylim(36.8,38.2); ax.set_aspect(1/math.cos(math.radians(37.6))); ax.set_title("macedon0238_1: Piraeus -> Nauplia (-238.6..-238.5)")
fig.savefig(r"C:\My stuff\ClaudeTest\mapper\exports\macedon0238_1_preview.png",dpi=85,bbox_inches="tight")
