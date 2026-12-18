# Register a NEW-series Histodome frame (2560x1600) to the OLD-series frame (3840x2160) the saved model was fitted to.
# Territory outlines (non-white, non-sea colour) are matched by trimmed ICP with an affine map new->old. Usage: python histodome_new_register.py <new.png> <old.png>
import sys, os, numpy as np
from PIL import Image, ImageDraw, ImageFilter
PAL = {'old': [(194,128,79),(130,23,13),(54,83,211),(11,138,70),(144,81,136)], 'new': [(187,126,86),(147,15,19),(61,78,208),(24,156,74),(169,86,164)]}
def territory(path, xmin, kind=None):
    kind = kind or ('old' if Image.open(path).size[0] > 3000 else 'new')
    a = np.array(Image.open(path).convert('RGB'), int); m = np.zeros(a.shape[:2], bool)
    for c in PAL[kind]: m |= np.abs(a - c).sum(2) < 60
    mi = Image.fromarray((m*255).astype('uint8')).filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.MinFilter(7)); m = np.array(mi) > 0
    H = m.shape[0]; m[:, :xmin] = False; m[:int(H*0.05)] = False; m[int(H*0.93):] = False
    return m
def edge(m): return m & ~(np.roll(m,1,0) & np.roll(m,-1,0) & np.roll(m,1,1) & np.roll(m,-1,1))
def pts(m, n=3000, seed=0):
    ys, xs = np.where(edge(m)); Q = np.c_[xs, ys].astype(float); r = np.random.default_rng(seed)
    return Q[r.choice(len(Q), min(n, len(Q)), replace=False)]
def register(newp, oldp, init=((1.5, 0), (0, 1.4), (96, -36))):
    mn, mo = territory(newp, 780), territory(oldp, 1200)
    Qn, Qo = pts(mn, 5000), pts(mo, 9000)
    Ho = mo.shape[0]; Qo = Qo[(Qo[:, 1] > 0.08*Ho) & (Qo[:, 1] < 0.88*Ho)]   # old frame is cut at top/bottom by the video UI
    A = np.array(init[:2], float); t = np.array(init[2], float)
    for it, trim in enumerate([150, 100, 70, 50, 35, 25, 18, 14, 12, 10, 10, 10]):
        P = Qn @ A.T + t; ok0 = (P[:, 1] > 0.1*Ho) & (P[:, 1] < 0.86*Ho); idx = np.zeros(len(P), int); d = np.full(len(P), 1e9)
        for s in range(0, len(P), 300):
            D = ((P[s:s+300, None, :] - Qo[None, :, :])**2).sum(2); idx[s:s+300] = D.argmin(1); d[s:s+300] = np.sqrt(D.min(1))
        k = (d < trim) & ok0; X1 = np.c_[Qn[k], np.ones(k.sum())]; sol, *_ = np.linalg.lstsq(X1, Qo[idx[k]], rcond=None); A = sol[:2].T; t = sol[2]
    print('matched %d/%d, median residual %.1f px, 90th %.1f px (old-frame px); scale x %.3f y %.3f' % (k.sum(), ok0.sum(), np.median(d[k]), np.percentile(d[k], 90), A[0,0], A[1,1]))
    return A, t
if __name__ == '__main__':
    A, t = register(sys.argv[1], sys.argv[2]); print(A, t)
