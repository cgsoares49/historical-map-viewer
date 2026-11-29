import sys,math,os
sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper\tools\content_tools"); sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper")
from iwa_lib import parse_iwa
import export_polity_polygons as X
import shapely
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
M=r"C:\My stuff\mapper"; EXP=r"C:\My stuff\ClaudeTest\mapper\exports"
LAT0=36.75; KX=111.32*math.cos(math.radians(LAT0)); KY=110.57
fw=lambda p:((p[0]-10.0)*KX,(p[1]-36.75)*KY); bw=lambda p:(p[0]/KX+10.0,p[1]/KY+36.75)
S=(10.156,36.836); XP=(10.0,36.77); E=(9.6,36.65)   # tunis camp -> tile line -> Medjez el Bab
PAIR=(36.7225,36.8175)
R_TAIL,R_X,R_HEAD=3.2,float(os.environ.get("RX","4.85")),4.9
way=[fw(S),fw(XP),fw(E)]
def rad(d,L,dx):
    # radius as function of distance along route
    if d<dx: return R_TAIL+(R_X-R_TAIL)*d/dx
    return R_X+(R_HEAD-R_X)*(d-dx)/(L-dx)
seg=[math.dist(a,b) for a,b in zip(way,way[1:])]; L=sum(seg); dx=seg[0]
pts=[]; 
for a,b,s in zip(way,way[1:],seg):
    n=max(1,int(s/0.25))
    for k in range(0 if not pts else 1,n+1): pts.append((a[0]+(b[0]-a[0])*k/n,a[1]+(b[1]-a[1])*k/n))
cum=[0]
for a,b in zip(pts,pts[1:]): cum.append(cum[-1]+math.dist(a,b))
circ=[Point(p).buffer(rad(c,L,dx),resolution=16) for p,c in zip(pts,cum)]
poly=unary_union([unary_union([circ[i],circ[i+1]]).convex_hull for i in range(len(circ)-1)])
print("route km %.1f  days@16km/d %.1f"%(L,L/16))
# lakes
lakes=[]
for t in ("005","010"):
    for g in parse_iwa(M+r"\inwaters\125\IWA%s.PRN"%t):
        p=g[0]["pts"]
        if len(p)>=3 and 9.3<max(q[0] for q in p) and min(q[0] for q in p)<10.4 and 36.3<max(q[1] for q in p) and min(q[1] for q in p)<37.0:
            lakes.append(Polygon([fw(q) for q in p]).buffer(0))
LAK=unary_union(lakes); print("overlap with lakes km2 %.2f"%poly.intersection(LAK).area)
# split at lon 10.0
xl=fw((10.0,0))[0]
big=1000
east=poly.intersection(box(xl,-big,big,big)); west=poly.intersection(box(-big,-big,xl,big))
def ring(g):
    g=max(g.geoms,key=lambda q:q.area) if g.geom_type=="MultiPolygon" else g
    c=list(g.exterior.coords)[:-1]; n=len(c)
    hit=[i for i,q in enumerate(c) if abs(q[0]-xl)<1e-6]
    assert len(hit)==2,("clip hits",hit)
    i,j=hit
    if (j-i)%n==1: start=j      # chord edge i->j ; arc runs j ... i
    elif (i-j)%n==1: start=i
    else: raise SystemExit("chord not adjacent %s"%hit)
    arc=[c[(start+k)%n] for k in range(n)]   # arc[0]=chord end, arc[-1]=other chord end
    sa=list(LineString(arc).simplify(0.06).coords)
    return [bw(q) for q in sa]
ER,WR=ring(east),ring(west)
def snap(r):
    ys=[r[0][1],r[-1][1]]; lo,hi=PAIR; print("raw chord y",sorted(ys)," chord km %.2f"%(abs(ys[0]-ys[1])*KY))
    out=[(round(q[0],4),round(q[1],4)) for q in r]
    for idx in (0,-1): out[idx]=(10.0,hi if r[idx][1]>sum(ys)/2 else lo)
    return out
ER,WR=snap(ER),snap(WR)
fin=lambda r:Polygon([fw(q) for q in r])
print("east pts",len(ER),"west pts",len(WR),"east area %.1f west area %.1f km2"%(fin(ER).area,fin(WR).area), "valid",fin(ER).is_valid,fin(WR).is_valid)
print("final lake overlap km2 %.2f"%(fin(ER).union(fin(WR)).intersection(LAK).area))
import pickle; pickle.dump({"ER":ER,"WR":WR},open(os.environ["TMPD"]+"/mathos_rings.pkl","wb"))
