import sys, os, numpy as np, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.stdout.reconfigure(encoding='utf-8')
import histodome_zq_regions as H, histodome_new_register as R
from PIL import Image, ImageFilter
from shapely.geometry import box
OLD = "C:/My stuff/HISTORY/downloaded maps/03C BC/China/"
def zold(fn):
    a = np.array(Image.open(OLD + fn).convert('RGB'), int); k = np.abs(a - R.PAL['old'][3]).sum(2) < 60
    k = np.array(Image.fromarray((k*255).astype('uint8')).filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.MinFilter(7))) > 0; k[:, :1200] = False; return H.clean(k)
I = np.eye(2); t0 = np.zeros(2)
for nm, a, b in (('old 236->233', 'histodome 236 BC.png', 'histodome 233 BC.png'), ('old 233->232', 'histodome 233 BC.png', 'histodome 232 BC.png')):
    d = zold(a) & ~zold(b); g = H.to_poly(d, I, t0)
    print(nm, 'total Zhao loss area %.0f km2' % (g.area*9800), [(round(p.area*9800), [round(v, 2) for v in p.bounds]) for p in getattr(g, 'geoms', [g]) if p.area*9800 > 300])
A, t = R.register(H.NEWD + '233.png', H.OLD233)
Z = {y: H.zmask(y) for y in ('234', '233')}
g = H.to_poly(H.clean(Z['234'] & ~Z['233']), A, t)
print('new 234->233', 'Zhao loss area %.0f km2' % (g.area*9800), [(round(p.area*9800), [round(v, 2) for v in p.bounds]) for p in getattr(g, 'geoms', [g])])
