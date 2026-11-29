import sys,math,os,pickle,itertools
sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper\tools\content_tools"); sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper")
from iwa_lib import parse_iwa
import export_polity_polygons as X
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
M=r"C:\My stuff\mapper"
LAT0=36.9; KX=111.32*math.cos(math.radians(LAT0)); KY=110.57
fw=lambda p:((p[0]-10.0)*KX,(p[1]-36.9)*KY); bw=lambda p:(p[0]/KX+10.0,p[1]/KY+36.9)
S=(10.12,37.11); E=(9.6,36.65); PAIR=(37.0228,37.1007)
R_TAIL,R_HEAD=3.3,5.4
def make(xlat,rx,xlon=10.0):
    way=[fw(S),fw((xlon,xlat)),fw(E)]
    seg=[math.dist(a,b) for a,b in zip(way,way[1:])]; L=sum(seg); dx=seg[0]
    rad=lambda d: R_TAIL+(rx-R_TAIL)*d/dx if d<dx else rx+(R_HEAD-rx)*(d-dx)/(L-dx)
    pts=[]
    for a,b,s in zip(way,way[1:],seg):
        n=max(1,int(s/0.25))
        for k in range(0 if not pts else 1,n+1): pts.append((a[0]+(b[0]-a[0])*k/n,a[1]+(b[1]-a[1])*k/n))
    cum=[0]
    for a,b in zip(pts,pts[1:]): cum.append(cum[-1]+math.dist(a,b))
    circ=[Point(p).buffer(rad(c),resolution=16) for p,c in zip(pts,cum)]
    poly=unary_union([unary_union([circ[i],circ[i+1]]).convex_hull for i in range(len(circ)-1)])
    return poly,L
def chord(poly):
    xl=fw((10.0,0))[0]; ln=LineString([(xl,-500),(xl,500)]).intersection(poly)
    b=ln.bounds; return bw((xl,b[1]))[1],bw((xl,b[3]))[1]
best=None
for xlat in [37.04+0.002*i for i in range(0,31)]:
    for rx in [2.6+0.05*i for i in range(0,41)]:
        poly,L=make(xlat,rx); lo,hi=chord(poly); err=abs(lo-PAIR[0])+abs(hi-PAIR[1])
        if best is None or err<best[0]: best=(err,xlat,rx,lo,hi)
print("best err deg %.4f xlat %.3f rx %.2f chord %.4f..%.4f (pair %s)"%best[:4]+(PAIR,)) if False else print("best",best,"pair",PAIR)
err,xlat,rx,lo,hi=best; poly,L=make(xlat,rx)
print("route km %.1f days %.1f  chord km %.2f"%(L,L/16,(hi-lo)*KY))
lakes=[]
for t in ("005","010"):
    for g in parse_iwa(M+r"\inwaters\125\IWA%s.PRN"%t):
        p=g[0]["pts"]
        if len(p)>=3 and 9.3<max(q[0] for q in p) and min(q[0] for q in p)<10.4 and 36.3<max(q[1] for q in p) and min(q[1] for q in p)<37.3: lakes.append(Polygon([fw(q) for q in p]).buffer(0))
LAK=unary_union(lakes); print("lake overlap km2 %.2f"%poly.intersection(LAK).area)
xl=fw((10.0,0))[0]; big=1000
east=poly.intersection(box(xl,-big,big,big)); west=poly.intersection(box(-big,-big,xl,big))
def ring(g):
    g=max(g.geoms,key=lambda q:q.area) if g.geom_type=="MultiPolygon" else g
    c=list(g.exterior.coords)[:-1]; n=len(c)
    hit=[i for i,q in enumerate(c) if abs(q[0]-xl)<1e-6]; assert len(hit)==2,hit
    i,j=hit
    start=j if (j-i)%n==1 else i if (i-j)%n==1 else None
    assert start is not None
    arc=[c[(start+k)%n] for k in range(n)]
    return [bw(q) for q in LineString(arc).simplify(0.06).coords]
def snap(r):
    ys=[r[0][1],r[-1][1]]; out=[(round(q[0],4),round(q[1],4)) for q in r]
    for idx in (0,-1): out[idx]=(10.0,PAIR[1] if r[idx][1]>sum(ys)/2 else PAIR[0])
    return out
ER,WR=snap(ring(east)),snap(ring(west))
fin=lambda r:Polygon([fw(q) for q in r])
print("east pts",len(ER),"west pts",len(WR),"areas %.1f %.1f"%(fin(ER).area,fin(WR).area),"mean width km %.1f"%((fin(ER).area+fin(WR).area)/L),"valid",fin(ER).is_valid,fin(WR).is_valid)
pickle.dump({"ER":ER,"WR":WR},open(os.environ["TMPD"]+"/comb_rings.pkl","wb"))
