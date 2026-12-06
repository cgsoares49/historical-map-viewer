import math,pickle,heapq
import numpy as np
from shapely.geometry import Point,LineString,Polygon,box
from shapely.ops import unary_union
from shapely import prepared
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
KX=111.32*math.cos(math.radians(37.0)); KY=110.57
fw=lambda p:((p[0])*KX,(p[1]-35.0)*KY); bw=lambda p:(p[0]/KX,p[1]/KY+35.0)
LAND=pickle.load(open("land.pkl","rb")); PL=prepared.prep(LAND)
S=fw((2.4476,36.5928)); E=fw((-6.2931,36.5293))
G=3.0; x0,x1=fw((-8.5,0))[0],fw((11.2,0))[0]; y0,y1=0.0,fw((0,39.2))[1]
nx=int((x1-x0)/G)+1; ny=int((y1-y0)/G)+1
from shapely import contains_xy, distance
xs=x0+np.arange(nx)*G; ys=y0+np.arange(ny)*G
X,Y=np.meshgrid(xs,ys)
inl=contains_xy(LAND,X,Y)
# distance to land via boundary: compute using shapely distance on sea cells near land only (coarse: distance to LAND)
from shapely import points
D=np.full(X.shape,99.0)
cand=~inl
pts=points(X[cand],Y[cand]); D[cand]=np.minimum(distance(pts,LAND),99.0)
D[inl]=0
print("grid",nx,ny)
def cell(p): return (int(round((p[1]-y0)/G)),int(round((p[0]-x0)/G)))
def nearest_sea(p,minD=6):
    c=cell(p)
    best=None
    for r in range(0,40):
        for dy in range(-r,r+1):
            for dx in range(-r,r+1):
                if max(abs(dx),abs(dy))!=r: continue
                j,i=c[0]+dy,c[1]+dx
                if 0<=j<ny and 0<=i<nx and D[j,i]>=minD: return (j,i)
    return None
s=nearest_sea(S); e=nearest_sea(E)
print("start cell",s,bw((xs[s[1]],ys[s[0]])),"end",e,bw((xs[e[1]],ys[e[0]])))
PREF=18.0
def cost(j,i):
    d=D[j,i]
    if d<5: return None
    return 1+0.15*max(0,d-10)
dist={s:0};prev={};pq=[(0,s)]
N8=[(-1,-1),(-1,0),(-1,1),(0,-1),(0,1),(1,-1),(1,0),(1,1)]
while pq:
    d0,u=heapq.heappop(pq)
    if u==e: break
    if d0>dist.get(u,1e18): continue
    for dj,di in N8:
        j,i=u[0]+dj,u[1]+di
        if not(0<=j<ny and 0<=i<nx): continue
        c=cost(j,i)
        if c is None: continue
        nd=d0+c*G*math.hypot(dj,di)
        if nd<dist.get((j,i),1e18): dist[(j,i)]=nd;prev[(j,i)]=u;heapq.heappush(pq,(nd,(j,i)))
path=[e]
while path[-1]!=s: path.append(prev[path[-1]])
path=path[::-1]
pts=[(xs[i],ys[j]) for j,i in path]
# string-pull with clearance 5 km
def clear(a,b): return LineString([a,b]).distance(LAND)>=5.0
sm=[pts[0]];k=0
while k<len(pts)-1:
    m=min(len(pts)-1,k+40)
    while m>k+1 and not (clear(pts[k],pts[m]) and LineString([pts[k],pts[m]]).distance(LineString(pts[k:m+1]))<1 and max(Point(q).distance(LineString([pts[k],pts[m]])) for q in pts[k:m+1])<5): m-=1
    sm.append(pts[m]);k=m
route=[S]+sm+[E]
L=sum(math.dist(a,b) for a,b in zip(route,route[1:]))
print("route km",L,"days@18km/d",L/18, "waypoints",len(route))
pickle.dump({"route_km":route},open("route2.pkl","wb"))
print([tuple(round(v,3) for v in bw(p)) for p in route])
fig,ax=plt.subplots(figsize=(16,5))
for g in (LAND.geoms if hasattr(LAND,"geoms") else [LAND]):
    a,b=g.exterior.xy; ax.fill(a,b,color="#ddd"); 
ax.plot(*zip(*route),"r-",lw=1)
ax.set_xlim(x0,x1); ax.set_ylim(y0,y1); ax.set_aspect(1)
fig.savefig("route2_plot.png",dpi=70,bbox_inches="tight")
