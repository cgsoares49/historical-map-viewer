import pickle,re,os,sys,math
sys.path.insert(0,r"C:\My stuff\ClaudeTest\mapper"); import export_polity_polygons as X
from shapely.geometry import LineString
from shapely.ops import unary_union
S=r'C:\Users\csoar\AppData\Local\Temp\claude\s\817721272675\scratchpad'
ns={}; exec(open(S+'/n.py').read().split('def niw(path):')[0],ns)
E=r'C:\My stuff\ClaudeTest\mapper\exports'
line=pickle.load(open(E+r'\surastra230_v4.pkl','rb'))['line']; ln=LineString(line)
G={(t,i):s for t,i,n,s,sau in pickle.load(open(E+r'\surastra230.pkl','rb'))['ents']}
U=unary_union([G[('110/065',77)],G[('110/070',81)]]).buffer(0.003)
print('share of line inside #77+#81: %.3f'%(ln.intersection(U).length/ln.length))
for lo in ('065','070'):
    p=r'C:\My stuff\mapper\inwaters\110\IWA%s.PRN'%lo
    if not os.path.exists(p): print(lo,'no water file'); continue
    hit=[k for k,v in ns['iwa'](p).items() if len(v)>2 and ln.intersects(__import__('shapely').geometry.Polygon(v).buffer(0))]
    print(lo,'water bodies/islands crossed:',hit)
for p in line: print('  %.5f , %.5f'%p)

# ---- reroute around islands: A* on a fine grid, hugging the original line
import heapq
from shapely.geometry import Polygon, Point
from shapely.prepared import prep
W={lo:ns['iwa'](r'C:\My stuff\ClaudeTest\mapper\..\..\mapper\inwaters\110\IWA%s.PRN'%lo) for lo in ()}
isl=[]
for lo in ('065','070'):
    for k,v in ns['iwa'](r'C:\My stuff\mapper\inwaters\110\IWA%s.PRN'%lo).items():
        if k[1]>=2 and len(v)>2: isl.append(Polygon(v).buffer(0))
blk=unary_union(isl).buffer(0.003); pb=prep(blk)
def clear(a,b): return not pb.intersects(LineString([a,b]))
def astar(a,b,h=0.004,pad=0.12):
    x0,y0=min(a[0],b[0])-pad,min(a[1],b[1])-pad
    node=lambda p:(round((p[0]-x0)/h),round((p[1]-y0)/h)); pt=lambda n:(x0+n[0]*h,y0+n[1]*h)
    s,g=node(a),node(b); base=LineString([a,b])
    Q=[(0,0,s,None)]; came={}; best={s:0}
    nx=int((abs(a[0]-b[0])+2*pad)/h); ny=int((abs(a[1]-b[1])+2*pad)/h)
    while Q:
        _,c,n,par=heapq.heappop(Q)
        if n in came: continue
        came[n]=par
        if n==g: break
        for dx in(-1,0,1):
            for dy in(-1,0,1):
                m=(n[0]+dx,n[1]+dy)
                if (dx,dy)==(0,0) or m in came or not(0<=m[0]<=nx and 0<=m[1]<=ny) or pb.intersects(Point(pt(m))): continue
                nc=c+math.hypot(dx,dy)*(1+8*base.distance(Point(pt(m))))
                if nc<best.get(m,1e18): best[m]=nc; heapq.heappush(Q,(nc+math.hypot(m[0]-g[0],m[1]-g[1]),nc,m,n))
    path=[g]
    while came[path[-1]] is not None: path.append(came[path[-1]])
    P=[a]+[pt(n) for n in path[::-1][1:-1]]+[b]
    out=[P[0]]; i=0
    while i<len(P)-1:
        j=len(P)-1
        while j>i+1 and not(clear(P[i],P[j]) and max(LineString([P[i],P[j]]).distance(Point(q)) for q in P[i:j+1])<0.008): j-=1
        out.append(P[j]); i=j
    return out
from shapely.ops import nearest_points
free=blk.buffer(0.006)
def off(q):
    if not free.contains(Point(q)): return q
    r=nearest_points(free.exterior if hasattr(free,'exterior') else free.boundary,Point(q))[0]; return (round(r.x,4),round(r.y,4))
line2=[off(q) if q[0]!=70.0 else q for q in line]
new=[line2[0]]
for a,b in zip(line2,line2[1:]):
    if pb.intersects(Point(b)): print('vertex inside island',b)
    if clear(a,b): new.append(b)
    else: new+= [(round(x,4),round(y,4)) for x,y in astar(a,b)[1:-1]]+[b]
n2=LineString(new)
print('after: islands cut',sum(n2.intersects(i) for i in isl),'| points',len(new),'| simple',n2.is_simple,'| nearest island km %.2f'%(min(n2.distance(i) for i in isl)*103),'| max shift km %.1f'%(max(ln.distance(Point(p)) for p in new)*108))
pickle.dump(new,open(E+r'\surastra230_line.pkl','wb'))
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
fig,ax=plt.subplots(figsize=(14,5),dpi=110)
for lo in ('065','070'):
    for k,v in ns['iwa'](r'C:\My stuff\mapper\inwaters\110\IWA%s.PRN'%lo).items():
        if len(v)>2: ax.fill(*zip(*v),fc='#e8d8a0' if k[1]>=2 else '#7db3e8',ec='#335577',lw=.3,zorder=2 if k[1]>=2 else 1)
ax.plot(*zip(*line),'r--',lw=1,zorder=3,label='traced'); ax.plot(*zip(*new),c='#0000c0',lw=1.6,zorder=4,label='around islands')
ax.set_xlim(68.4,71.6); ax.set_ylim(22.95,24.0); ax.set_aspect(1.09); ax.legend(); fig.tight_layout(); fig.savefig(E+r'\surastra230_water.png')
