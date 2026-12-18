# Histodome-derived region shapes for the -234.5 Zhao N change. ZKR = Zhao keeps (east strip), UH = Zhao-or-Qin hull (Qin gain = UH minus ZKR); outside UH = no owner.
import sys, os, pickle
HERE = os.path.dirname(os.path.abspath(__file__)); MP = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, MP); sys.path.insert(0, HERE)
from shapely.geometry import box, Polygon
from shapely.ops import unary_union
def shapes(simplify=0.012):
    from zq_nw_view import Z234, Q234
    smooth = lambda g: g.buffer(0.10).buffer(-0.20).buffer(0.10)
    big = lambda g, mn: unary_union([q for q in getattr(g, 'geoms', [g]) if q.area*9800 >= mn]) 
    Zr = smooth(Z234).intersection(box(112.5, 38.0, 114.0, 43.5)); Qg = smooth(Q234).intersection(box(104.0, 38.0, 114.0, 43.5))
    Qg2 = big(Qg.buffer(0.07).buffer(-0.07).buffer(-0.12).buffer(0.12), 800); Zr2 = big(Zr.buffer(0.07).buffer(-0.07), 800)
    UH = Zr2.union(Qg2).buffer(0.12).buffer(-0.12)
    ZKR = Zr2.difference(Qg2)
    return ZKR.simplify(simplify, preserve_topology=True), UH.simplify(simplify, preserve_topology=True)
if __name__ == '__main__':
    ZKR, UH = shapes()
    for nm, g in (('ZKR', ZKR), ('UH', UH)):
        print(nm, [(round(p.area*9800), [round(v, 2) for v in p.bounds]) for p in getattr(g, 'geoms', [g])])
