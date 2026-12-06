import math,pickle
from shapely.geometry import Point,LineString,Polygon,box
from shapely.ops import unary_union
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
KX=111.32*math.cos(math.radians(37.0)); KY=110.57
fw=lambda p:((p[0])*KX,(p[1]-35.0)*KY); bw=lambda p:(p[0]/KX,p[1]/KY+35.0)
LAND=pickle.load(open("land.pkl","rb")); km=math.dist
route=pickle.load(open("route2.pkl","rb"))["route_km"]
def dens(w,step=0.5):
    o=[w[0]]
    for a,b in zip(w,w[1:]):
        n=max(1,int(km(a,b)/step))
        for k in range(1,n+1): o.append((a[0]+(b[0]-a[0])*k/n,a[1]+(b[1]-a[1])*k/n))
    return o
# smooth the route (Chaikin x3) keeping ends
w=route
for _ in range(3):
    n=[w[0]]
    for a,b in zip(w,w[1:]): n+= [(0.75*a[0]+0.25*b[0],0.75*a[1]+0.25*b[1]),(0.25*a[0]+0.75*b[0],0.25*a[1]+0.75*b[1])]
    w=n+[w[-1]]
pts=dens(w); n=len(pts); cum=[0]
for p,q in zip(pts,pts[1:]): cum.append(cum[-1]+km(p,q))
L=cum[-1]; seed=2.3; res=[]
for i,p in enumerate(pts):
    u=pts[max(i-1,0)]; v=pts[min(i+1,n-1)]; dx,dy=v[0]-u[0],v[1]-u[1]; d=math.hypot(dx,dy) or 1
    env=min(1,cum[i]/25)*min(1,(L-cum[i])/25)
    off=0.9*env*(math.sin(2*math.pi*cum[i]/70+seed)+0.5*math.sin(2*math.pi*cum[i]/26+seed+1.1))/1.5
    q=(p[0]-dy/d*off,p[1]+dx/d*off)
    res.append(q if (Point(q).distance(LAND)>=2.5 or i<12 or i>n-12) else p)
for _ in range(3): res=[res[0]]+[((res[i-1][0]+2*res[i][0]+res[i+1][0])/4,(res[i-1][1]+2*res[i][1]+res[i+1][1])/4) for i in range(1,n-1)]+[res[-1]]
res[0]=pts[0]; res[-1]=pts[-1]
cum=[0]
for p,q in zip(res,res[1:]): cum.append(cum[-1]+km(p,q))
L=cum[-1]; r=[]
for i,p in enumerate(res):
    base=5.0+0.2*math.sin(2*math.pi*6*cum[i]/L+0.7)
    dl=Point(p).distance(LAND)
    rr=min(base,max(3.0,dl-0.2)) if (i>12 and i<n-12) else base
    if cum[i]<6: f=1-cum[i]/6; rr=rr*(1-f)+4.5*f
    if L-cum[i]<6: f=1-(L-cum[i])/6; rr=rr*(1-f)+5.0*f
    r.append(rr)
for _ in range(4): r=[r[0]]+[(r[i-1]+2*r[i]+r[i+1])/4 for i in range(1,n-1)]+[r[-1]]
G=unary_union([Point(p).buffer(rr,resolution=10) for p,rr in zip(res,r)])
assert G.geom_type=="Polygon",G.geom_type
ring=[bw(q) for q in LineString(list(G.exterior.coords)).simplify(0.35).coords][:-1]
ring=[(round(x,4),round(y,4)) for x,y in ring]
P=Polygon([fw(q) for q in ring]); PL=Polygon(ring)
print("centre %.0f km (%.1f d@16.09) ring pts %d valid %s area %.0f km2 width %.1f km land overlap %.1f km2"%(L,L/16.09,len(ring),P.is_valid,P.area,2*P.area/P.length,P.intersection(LAND).area))
# split at 10,5,0,-5
cuts=[0.0,-5.0]; edges=[5.0]+cuts+[-10.0]
pieces=[]
for a,b in zip(edges,edges[1:]):
    pc=PL.intersection(box(b,34.0,a,40.0))
    gs=list(pc.geoms) if hasattr(pc,"geoms") else [pc]
    assert len(gs)==1,(a,b,len(gs))
    rg=[(round(x,4),round(y,4)) for x,y in list(gs[0].exterior.coords)[:-1]]
    pieces.append(rg)
    on=[q for q in rg if q[0] in (a,b)]
    print("piece lon %s..%s: %d pts, area ok, chord vertices %s"%(b,a,len(rg),on))
pickle.dump({"ring":ring,"pieces":pieces,"centre":[bw(p) for p in res]},open("snake2.pkl","wb"))
fig,axs=plt.subplots(2,1,figsize=(16,9))
for ax,(xl,yl) in zip(axs,(((-8,3),(35,38)),((2,11),(36,38)))):
    lg=LAND
    for g in (lg.geoms if hasattr(lg,"geoms") else [lg]):
        a,b=zip(*[bw(q) for q in g.exterior.coords]); ax.fill(a,b,color="#ddd")
    for rg in pieces: ax.fill([q[0] for q in rg],[q[1] for q in rg],alpha=.6,edgecolor="r",lw=.3)
    ax.set_xlim(xl); ax.set_ylim(yl); ax.set_aspect(1/math.cos(math.radians(37)))
fig.savefig("snake2_plot.png",dpi=70,bbox_inches="tight")
