r"""Zhao 232 BC incursions into Qin (Histodome new series, frame 233 -> 232): georeferenced blobs.  Read-only."""
import sys, os, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
import histodome_new_register as R
from PIL import Image, ImageFilter
from shapely.geometry import Polygon, box
from shapely.ops import unary_union
NEWD = "C:/My stuff/HISTORY/downloaded maps/new Histodome pre_Qin China/"; OLD233 = "C:/My stuff/HISTORY/downloaded maps/03C BC/China/histodome 233 BC.png"
m = np.load(os.path.join(HERE, 'histodome_model.npy')); n, l0 = m[0], m[1]; M = m[2:].reshape(3, 2)
def inv(P):
    Xy = (P - M[2]) @ np.linalg.inv(M[:2]); r = np.hypot(Xy[:, 0], Xy[:, 1]); th = np.arctan2(Xy[:, 0], -Xy[:, 1])
    return np.c_[l0 + np.degrees(th/n), np.degrees(np.pi/2 - 2*np.arctan((r*n)**(1/n)))]
A, t = R.register(NEWD + '233.png', OLD233)
def mask(fn, c):
    a = np.array(Image.open(NEWD + fn + '.png').convert('RGB'), int); k = np.abs(a - R.PAL['new'][c]).sum(2) < 60
    k = np.array(Image.fromarray((k*255).astype('uint8')).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MinFilter(5))) > 0
    k[:, :780] = False; k[:110] = False; k[-110:] = False; return k
def opened(k, r=2): return np.array(Image.fromarray((k*255).astype('uint8')).filter(ImageFilter.MinFilter(2*r+1)).filter(ImageFilter.MaxFilter(2*r+1))) > 0
def label(k):
    lab = np.zeros(k.shape, int); cur = 0
    for y, x in zip(*np.nonzero(k)):
        if lab[y, x]: continue
        cur += 1; st = [(y, x)]; lab[y, x] = cur
        while st:
            cy, cx = st.pop()
            for dy, dx in ((1,0),(-1,0),(0,1),(0,-1)):
                ny, nx = cy+dy, cx+dx
                if 0 <= ny < k.shape[0] and 0 <= nx < k.shape[1] and k[ny, nx] and not lab[ny, nx]: lab[ny, nx] = cur; st.append((ny, nx))
    return lab, cur
def to_poly(mk, cell=3):
    ys, xs = np.nonzero(mk); seen = set(); cells = []
    for y, x in zip(ys, xs):
        key = (y//cell, x//cell)
        if key in seen: continue
        seen.add(key); y0, x0 = key[0]*cell, key[1]*cell
        P = np.array([[x0, y0], [x0+cell, y0], [x0+cell, y0+cell], [x0, y0+cell]], float) @ A.T + t; cells.append(Polygon(inv(P)))
    return unary_union(cells).buffer(0.01).buffer(-0.01)
if __name__ == '__main__':
    gain = opened(mask('232', 3) & mask('233', 0) & ~mask('233', 3), 2)     # Qin in 233 -> Zhao in 232
    lab, nb = label(gain)
    km = lambda g: g.area * 111.32 * 110.57 * np.cos(np.radians(37))
    for i in range(1, nb+1):
        mk = lab == i
        if mk.sum() < 150: continue
        g = to_poly(mk); b = g.bounds
        print("blob %d: %d px, area %.0f km2, lon %.2f-%.2f lat %.2f-%.2f centre (%.2f, %.2f)" % (i, mk.sum(), km(g), b[0], b[2], b[1], b[3], g.centroid.x, g.centroid.y))
    # looser threshold, small S bump (old edition) - list every Qin233->Zhao232 pixel cluster > 40 px
    raw = mask('232', 3) & mask('233', 0) & ~mask('233', 3); lab2, nb2 = label(raw)
    for i in range(1, nb2+1):
        c = (lab2 == i).sum()
        if 40 <= c < 150: ys, xs = np.nonzero(lab2 == i); print("  small cluster", c, "px at x%d-%d y%d-%d" % (xs.min(), xs.max(), ys.min(), ys.max()))
