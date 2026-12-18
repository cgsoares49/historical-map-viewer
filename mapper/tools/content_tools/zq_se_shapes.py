# Histodome-derived SE lobe (-233.5): Zhao 234 minus Zhao 233 (new series), smoothed; plus the Yi'an patch.  LOBE = land Zhao -> Qin.
import sys, os, pickle, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); MP = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, MP); sys.path.insert(0, HERE)
import histodome_zq_regions as H, histodome_new_register as R
from PIL import Image, ImageFilter
from shapely.geometry import box
from shapely.ops import unary_union
CACHE = MP + '/exports/zq_se_lobe.pkl'
def shapes(simplify=0.012, force=False):
    if os.path.exists(CACHE) and not force: return pickle.load(open(CACHE, 'rb'))
    A, t = R.register(H.NEWD + '233.png', H.OLD233)
    def cm(fn):
        a = np.array(Image.open(H.NEWD + fn + '.png').convert('RGB'), int); k = np.abs(a - R.PAL['new'][3]).sum(2) < 60
        k = np.array(Image.fromarray((k*255).astype('uint8')).filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.MinFilter(7))) > 0; k[:, :780] = False; return H.clean(k)
    Z234 = H.to_poly(cm('234'), A, t); Z233 = H.to_poly(cm('233'), A, t)
    d = Z234.difference(Z233.buffer(0.0)); win = box(114.3, 35.8, 116.8, 38.7)
    parts = [q for q in getattr(d.intersection(win), 'geoms', [d.intersection(win)]) if q.geom_type == 'Polygon' and q.area*9800 > 800 and q.bounds[1] < 37.9]   # Yi'an patch (38.0-38.5N) dropped: disconnected island, on no reference map
    g = unary_union(parts).buffer(0.06).buffer(-0.12).buffer(0.06)                  # drop stair-step noise
    g = unary_union([q for q in getattr(g, 'geoms', [g]) if q.area*9800 > 800]).buffer(0.01)
    big = g.union(box(116.3, 35.8, 117.9, 37.6).intersection(g.buffer(1.0)))   # east edge: reach MAPPER's Zhao/Qi border below the 233 line
    out = g.simplify(simplify, preserve_topology=True), big.simplify(simplify, preserve_topology=True)
    pickle.dump(out, open(CACHE, 'wb')); return out
if __name__ == '__main__':
    g, big = shapes(force=True)
    for nm, x in (('lobe', g), ('lobe+east', big)): print(nm, [(round(p.area*9800), [round(v, 2) for v in p.bounds]) for p in getattr(x, 'geoms', [x])])
