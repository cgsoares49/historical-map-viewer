import sys,math,pickle
sys.path.insert(0,r"C:\my stuff\claudetest\mapper")
import export_polity_polygons as X
from shapely.geometry import Polygon,Point,LineString
from shapely.ops import unary_union
M=r"C:\My stuff\mapper"
KX=111.32*math.cos(math.radians(37.0)); KY=110.57
fw=lambda p:((p[0])*KX,(p[1]-35.0)*KY); bw=lambda p:(p[0]/KX,p[1]/KY+35.0)
pcs=[]
for t,po in (('010',20),('005',9),('000',3)):
    P=X.parse_cst_pol_full(X.read_lines(M+r"\pols\125\POL%s.PRN"%t))[po]['points']
    pcs.append(Polygon([fw(p) for p in P]).buffer(0)); print(t,len(P),pcs[-1].area,pcs[-1].is_valid)
U=unary_union(pcs); print('union area',U.area,'len/width est',U.area/ (U.length/2))
P0=pcs[2]
print([tuple(round(v,4) for v in p) for p in X.parse_cst_pol_full(X.read_lines(M+r"\pols\125\POL000.PRN"))[3]['points']])
pickle.dump({'U':U,'P0':P0},open('old.pkl','wb'))
