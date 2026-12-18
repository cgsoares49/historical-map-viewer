# Geographic polygons (lon/lat) of the Histodome-new-series Zhao changes: NW strip (236->234) and SE lobe(s) (234->233). Read-only.
import sys, os, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import histodome_new_register as R
from PIL import Image, ImageFilter
from shapely.geometry import Polygon
from shapely.ops import unary_union
NEWD = "C:/My stuff/HISTORY/downloaded maps/new Histodome pre_Qin China/"; OLD233 = "C:/My stuff/HISTORY/downloaded maps/03C BC/China/histodome 233 BC.png"
m = np.load(os.path.join(HERE, 'histodome_model.npy')); n, l0 = m[0], m[1]; M = m[2:].reshape(3, 2)
def inv(P):
    Xy = (P - M[2]) @ np.linalg.inv(M[:2]); r = np.hypot(Xy[:, 0], Xy[:, 1]); th = np.arctan2(Xy[:, 0], -Xy[:, 1])
    return np.c_[l0 + np.degrees(th/n), np.degrees(np.pi/2 - 2*np.arctan((r*n)**(1/n)))]
def zmask(fn):
    a = np.array(Image.open(NEWD + fn + '.png').convert('RGB'), int); k = np.abs(a - R.PAL['new'][3]).sum(2) < 60
    k = np.array(Image.fromarray((k*255).astype('uint8')).filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.MinFilter(7))) > 0; k[:, :780] = False; return k
def clean(mk): return np.array(Image.fromarray((mk*255).astype('uint8')).filter(ImageFilter.MinFilter(5)).filter(ImageFilter.MaxFilter(5))) > 0
def to_poly(mk, A, t, s=4):
    H, W = mk.shape; cells = []
    ys, xs = np.where(mk[::s, ::s]); 
    for y, x in zip(ys*s, xs*s):
        c = np.array([[x, y], [x+s, y], [x+s, y+s], [x, y+s]], float) @ A.T + t; cells.append(Polygon(inv(c)))
    return unary_union(cells).buffer(0.01).buffer(-0.01)
def regions():
    A, t = R.register(NEWD + '233.png', OLD233); Z = {y: zmask(y) for y in ('236', '234', '233')}
    return to_poly(clean(Z['236'] & ~Z['234']), A, t), to_poly(clean(Z['234'] & ~Z['233']), A, t)
if __name__ == '__main__':
    nw, lobe = regions()
    for nm, g in (('NW', nw), ('LOBE', lobe)):
        print(nm, g.geom_type, 'area deg2 %.2f' % g.area, 'bounds', [round(v, 2) for v in g.bounds], [round(p.area, 3) for p in getattr(g, 'geoms', [g])])
