import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); MP = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, MP); sys.path.insert(0, HERE); sys.stdout.reconfigure(encoding='utf-8')
import export_polity_polygons as X
from zq_shapes import shapes
from shapely.geometry import box, Polygon
from shapely.ops import unary_union
X.DATA_DIR = r"C:\My stuff\mapper"
ZKR, UH = shapes()
SOUTH = float(sys.argv[1]) if len(sys.argv) > 1 else 39.5
ZK2 = unary_union([ZKR, box(114.0, 30, 125, 46), box(100, 30, 125, SOUTH)])
parents = {('125', '110', 456), ('125', '110', 381), ('130', '108', 33), ('125', '105', 106), ('130', '102', 17)}
for la, lo, en in sorted(parents):
    T = X.load_tile(la, lo); e = next(x for x in T['par_entries'] if x['entryIndex'] == en)
    ring, _ = X.build_combined_ring(e['polyRefs'], T['cst_by_index'], T['pol_by_index']); P = X.ring_to_polygon(ring, [0]).buffer(0)
    q = P.intersection(UH).difference(ZK2); z = P.intersection(ZK2); u = P.difference(UH).difference(ZK2)
    f = lambda g: [(round(p.area*9800), [round(v, 2) for v in p.bounds]) for p in getattr(g, 'geoms', [g]) if p.area*9800 > 20]
    print('%s/%s #%d total %.0f | QIN %s | ZHAO %s | UNOWNED %s' % (la, lo, en, P.area*9800, f(q), f(z), f(u)))
