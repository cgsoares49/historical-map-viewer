import sys,math,os,pickle
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
LAT0=36.9; KX=111.32*math.cos(math.radians(LAT0)); KY=110.57
fw=lambda p:((p[0]-10.0)*KX,(p[1]-36.9)*KY); bw=lambda p:(p[0]/KX+10.0,p[1]/KY+36.9)
S=(10.12,37.11); PAIR=(37.0228,37.1007); UT=Point(fw((10.061305,37.055611))); CLR=float(os.environ.get("CLR","3.0"))
xl=fw((10.0,0))[0]
def make(w1,xlat,rx,rw):
    way=[fw(S),fw(w1),fw((10.0,xlat)),fw((9.93,xlat-0.03))]   # extend a bit west so clip at lon 10.0 is clean
    rr=[3.3,rw,rx,rx]
    pts=[];rad=[]
    for (a,b,ra,rb) in zip(way,way[1:],rr,rr[1:]):
        s=math.dist(a,b); n=max(1,int(s/0.4))
        for k in range(0 if not pts else 1,n+1):
            t=k/n; pts.append((a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t)); rad.append(ra+(rb-ra)*t)
    c=[Point(p).buffer(r,resolution=10) for p,r in zip(pts,rad)]
    poly=unary_union([unary_union([c[i],c[i+1]]).convex_hull for i in range(len(c)-1)])
    return poly.intersection(box(xl,-1000,1000,1000))
def chord(poly):
    ln=LineString([(xl,-500),(xl,500)]).intersection(poly); b=ln.bounds; return bw((xl,b[1]))[1],bw((xl,b[3]))[1]
best=None
for w1lon in [10.04+0.02*i for i in range(0,4)]:
  for w1lat in [37.11+0.02*i for i in range(0,4)]:
    for xlat in (37.06,37.07):
      for rx in [3.4,3.8,4.2,4.5]:
        for rw in (3.2,4.0):
          poly=make((w1lon,w1lat),xlat,rx,rw)
          if poly.is_empty or poly.geom_type!="Polygon": continue
          d=poly.distance(UT)
          if d<CLR: continue
          lo,hi=chord(poly); err=abs(lo-PAIR[0])+abs(hi-PAIR[1])
          if best is None or err<best[0]: best=(err,(w1lon,w1lat),xlat,rx,rw,lo,hi,d,poly.area)
print("best",best)
err,w1,xlat,rx,rw,lo,hi,d,area=best
poly=make(w1,xlat,rx,rw)
c=list(poly.exterior.coords)[:-1]; n=len(c)
hit=[i for i,q in enumerate(c) if abs(q[0]-xl)<1e-6]; assert len(hit)==2,hit
i,j=hit; start=j if (j-i)%n==1 else i if (i-j)%n==1 else None; assert start is not None
arc=[c[(start+k)%n] for k in range(n)]
r=[bw(q) for q in LineString(arc).simplify(0.06).coords]
ys=[r[0][1],r[-1][1]]; out=[(round(q[0],4),round(q[1],4)) for q in r]
for idx in (0,-1): out[idx]=(10.0,PAIR[1] if r[idx][1]>sum(ys)/2 else PAIR[0])
ER=out; R=pickle.load(open(os.environ["TMPD"]+"/comb_rings_v1.pkl","rb"))
pol=Polygon([fw(q) for q in ER]); print("east pts",len(ER),"valid",pol.is_valid,"area %.1f km2"%pol.area,"dist to Utica km %.2f"%pol.distance(UT),"chord km %.2f"%((hi-lo)*KY))
pickle.dump({"ER":ER,"WR":R["WR"]},open(os.environ["TMPD"]+"/comb_rings.pkl","wb"))
