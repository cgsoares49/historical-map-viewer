import sys, math, heapq, os, pickle
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper")
from iwa_lib import parse_iwa
import export_polity_polygons as X
X.DATA_DIR=r"C:\My stuff\mapper"
import shapely, numpy as np
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
LAT0=39.2; KX=111.32*math.cos(math.radians(LAT0)); KY=110.57
fw=lambda p:((p[0]-26.0)*KX,(p[1]-37.5)*KY); bw=lambda p:(p[0]/KX+26.0,p[1]/KY+37.5)
def km(a,b): return math.dist(a,b)
BB=(30.5,38.8,33.6,40.6)
lakes=[]
for f in ("IWA025.PRN","IWA030.PRN"):
    for rings in parse_iwa(r"C:\My stuff\mapper\inwaters\125\%s"%f):
        if len(rings[0]["pts"])<3: continue
        p=Polygon(rings[0]["pts"]).buffer(0); b=p.bounds
        if b[2]>BB[0] and b[0]<BB[2] and b[3]>BB[1] and b[1]<BB[3]: lakes.append(Polygon([fw(q) for q in p.exterior.coords]).buffer(0))
LAK=unary_union(lakes); OBS=LAK.buffer(3.2); shapely.prepare(OBS)
CELL=1.5; x0,y0=fw((BB[0],BB[1])); x1,y1=fw((BB[2],BB[3])); nx=int((x1-x0)/CELL)+1; ny=int((y1-y0)/CELL)+1
XX,YY=np.meshgrid(x0+np.arange(nx)*CELL,y0+np.arange(ny)*CELL)
blk=shapely.contains_xy(OBS,XX.ravel(),YY.ravel()).reshape(ny,nx)
cell=lambda p:(int(round((fw(p)[0]-x0)/CELL)),int(round((fw(p)[1]-y0)/CELL)))
def astar(a,b):
    s=cell(a); g=cell(b); blk[s[1],s[0]]=False; blk[g[1],g[0]]=False
    q=[(0,s)]; came={}; cost={s:0}; nb=[(1,0,1),(-1,0,1),(0,1,1),(0,-1,1),(1,1,1.4142),(1,-1,1.4142),(-1,1,1.4142),(-1,-1,1.4142)]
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
    pts=[(x0+c[0]*CELL,y0+c[1]*CELL) for c in path[::-1]]; pts[0]=fw(a); pts[-1]=fw(b)
    out=[pts[0]]; i=0
    while i<len(pts)-1:
        j=len(pts)-1
        while j>i+1 and LineString([pts[i],pts[j]]).intersects(OBS.buffer(-0.01)): j-=1
        out.append(pts[j]); i=j
    return out
def chain(w):
    out=[]
    for a,b in zip(w,w[1:]):
        s=astar(a,b); out+= s if not out else s[1:]
    return out
def densify(w,step=0.5):
    pts=[w[0]]
    for a,b in zip(w,w[1:]):
        d=km(a,b); n=max(1,int(d/step))
        for k in range(1,n+1): pts.append((a[0]+(b[0]-a[0])*k/n,a[1]+(b[1]-a[1])*k/n))
    return pts
PESS=(31.5836,39.3329); PERG=(27.1844,39.1328); PC=(27.93,39.21); PAIR_N,PAIR_S=39.5924,39.4838; CROSS=(30.0,(PAIR_N+PAIR_S)/2)
def build(w,amp,wl,ph,r0,wob,head,pin=None,rpin=None,seed=0):
    pts=densify(chain(w)); n=len(pts); cum=[0]
    for a,b in zip(pts,pts[1:]): cum.append(cum[-1]+km(a,b))
    L=cum[-1]; kx=min(range(n),key=lambda i:km(pts[i],fw(pin))) if pin else None
    out=[]
    for i,p in enumerate(pts):
        a=pts[max(i-1,0)]; b=pts[min(i+1,n-1)]; dx,dy=b[0]-a[0],b[1]-a[1]; d=math.hypot(dx,dy) or 1
        env=math.sin(math.pi*cum[i]/L)**0.5
        if pin: env*=1-math.exp(-((cum[i]-cum[kx])/9.0)**2)
        off=amp*env*(math.sin(2*math.pi*cum[i]/wl+ph)+0.5*math.sin(2*math.pi*cum[i]/(wl*0.37)+ph*2.1))/1.5
        q=(p[0]-dy/d*off,p[1]+dx/d*off)
        out.append(q if Point(q).distance(LAK)>=3.2*0.8+0.4 else p)
    for _ in range(4): out=[out[0]]+[((out[i-1][0]+2*out[i][0]+out[i+1][0])/4,(out[i-1][1]+2*out[i][1]+out[i+1][1])/4) for i in range(1,n-1)]+[out[-1]]
    out[-1]=fw(PESS)
    cum=[0]
    for a,b in zip(out,out[1:]): cum.append(cum[-1]+km(a,b))
    L=cum[-1]; r=[]
    for i,q in enumerate(out):
        s=cum[i]/L; base=r0+wob*math.sin(2*math.pi*(4*s)+ph)+0.5*wob*math.sin(2*math.pi*(11*s)+1.7)
        r.append(max(1.3,min(base,Point(q).distance(LAK)-0.9)))
    for _ in range(8): r=[r[0]]+[(r[i-1]+2*r[i]+r[i+1])/4 for i in range(1,n-1)]+[r[-1]]
    if pin:
        for i in range(n):
            wt=math.exp(-((cum[i]-cum[kx])/9.0)**2); r[i]=r[i]*(1-wt)+rpin*wt
    for i in range(n): r[i]=max(1.3,min(r[i],Point(out[i]).distance(LAK)-0.9))
    for i in range(n):
        de=L-cum[i]
        if de<6: f=1-de/6; r[i]=r[i]*(1-f)+head*f
    r[-1]=head
    g=unary_union([Point(q).buffer(rr,resolution=10) for q,rr in zip(out,r)]); assert g.geom_type=="Polygon",g.geom_type
    return g,L
ANC=(32.86,39.93)   # Ancyra (from memory; city coords in cities.xlsx not checked)
SEG,L=build([ANC,PESS],3.0,60,0.7,4.7,0.5,5.5)
print("Ancyra->Pessinus centreline %.0f km (%.1f days at 10 mi/day), area %.0f km2, valid %s"%(L,L/16.09,SEG.area,SEG.is_valid))
ring=[bw(q) for q in list(SEG.simplify(0.4).exterior.coords)[:-1]]
k=min(range(len(ring)),key=lambda i:km(fw(ring[i]),fw(ANC))); ring=ring[k:]+ring[:k]
ring=[(round(x,4),round(y,4)) for x,y in ring]
g=Polygon([fw(q) for q in ring])
print("pts",len(ring),"valid",g.is_valid,"area %.0f km2"%g.area,"lake overlap %.3f"%g.intersection(LAK).area,"min lake dist %.2f"%g.distance(LAK),"min lon %.3f max lon %.3f"%(min(q[0] for q in ring),max(q[0] for q in ring)),"covers Ancyra",g.contains(Point(fw(ANC))),"covers Pessinus",g.contains(Point(fw(PESS))))
pickle.dump({"ring":ring},open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"tectosages_rings.pkl"),"wb"))
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
T=X.load_tile("125","030"); fig,ax=plt.subplots(figsize=(10,6))
for p in lakes: xx,yy=zip(*[bw(q) for q in p.exterior.coords]); ax.fill(xx,yy,color="#9ecae1",alpha=.7)
for n_,c in ((338,"#999"),(382,"#9467bd"),(381,"#d62728")):
    xx,yy=zip(*T["pol_by_index"][n_]["points"]); ax.plot(xx,yy,color=c,lw=1,label="existing POL %d"%n_)
xx=[q[0] for q in ring]+[ring[0][0]]; yy=[q[1] for q in ring]+[ring[0][1]]; ax.fill(xx,yy,color="#ff7f0e",alpha=.4); ax.plot(xx,yy,color="#ff7f0e",label="new Ancyra->Pessinus")
for nm,p in (("Ancyra",ANC),("Pessinus",PESS)): ax.plot(*p,"ko",ms=4); ax.annotate(nm,p,xytext=(3,3),textcoords="offset points")
ax.set_xlim(30.8,33.5); ax.set_ylim(38.9,40.3); ax.set_aspect(1/math.cos(math.radians(39.5))); ax.grid(alpha=.25); ax.legend(loc="lower right",fontsize=7); plt.tight_layout()
plt.savefig(r"C:\My stuff\ClaudeTest\mapper\exports\galatians0238_1_preview.png",dpi=95)
