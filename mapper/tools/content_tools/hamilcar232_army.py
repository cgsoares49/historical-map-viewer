r"""-232.x Hamilcar's march Gades -> Mastia (T1) and Mastia -> Akra Leuke (Alicante) -> C. Nao (T2).  Rings split at lon -5.0 and 0.0.  -> hamilcar232_army.pkl + preview."""
import sys, os, math, pickle
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper")
import export_polity_polygons as X
X.DATA_DIR = r"C:\My stuff\mapper"
from shapely.geometry import Polygon, LineString, Point, box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
EXP = r"C:\My stuff\ClaudeTest\mapper\exports"
LAT0 = 37.8; KX, KY = 111.32 * math.cos(math.radians(LAT0)), 110.57
fw = lambda p: (p[0] * KX, p[1] * KY); bw = lambda p: (p[0] / KX, p[1] / KY)
T = {lo: X.load_tile('125', lo) for lo in ('350', '355', '000')}
def land():
    out = []
    for t in T.values():
        for e in t['par_entries']:
            if e['areaType'] not in (1, 2) or not e['polyRefs']: continue
            dr = X.match_date(e['dateRanges'], -232.5)
            if not dr or X.is_transient(e['polyRefs'], t['pol_by_index']): continue
            try: r, _ = X.build_combined_ring(e['polyRefs'], t['cst_by_index'], t['pol_by_index']); g = X.ring_to_polygon(r, [0])
            except Exception: continue
            if g is not None and not g.is_empty: out.append(Polygon([fw(q) for q in g.buffer(0).exterior.coords]) if g.buffer(0).geom_type == 'Polygon' else unary_union([Polygon([fw(q) for q in h.exterior.coords]) for h in g.buffer(0).geoms]))
    return unary_union(out)
LAND = land()
def dens(w, step=0.5):
    o = [w[0]]
    for a, b in zip(w, w[1:]):
        n = max(1, int(math.dist(a, b) / step)); o += [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(1, n + 1)]
    return o
def smooth(p, k):
    for _ in range(k): p = [p[0]] + [((p[i-1][0] + 2*p[i][0] + p[i+1][0]) / 4, (p[i-1][1] + 2*p[i][1] + p[i+1][1]) / 4) for i in range(1, len(p)-1)] + [p[-1]]
    return p
def army(via, nsm=30, rad=4.6, wig=1.4):
    pts = smooth(dens([fw(p) for p in via]), nsm); n = len(pts); cum = [0]
    for a, b in zip(pts, pts[1:]): cum.append(cum[-1] + math.dist(a, b))
    L = cum[-1]; out = []
    for i, p in enumerate(pts):
        a, b = pts[max(i-1, 0)], pts[min(i+1, n-1)]; dx, dy = b[0]-a[0], b[1]-a[1]; d = math.hypot(dx, dy) or 1
        off = wig * math.sin(math.pi * cum[i] / L) ** 0.5 * math.sin(2 * math.pi * cum[i] / 34 + 0.6); out.append((p[0] - dy/d*off, p[1] + dx/d*off))
    r = [rad + 0.3 * math.sin(2 * math.pi * 7 * cum[i] / L + 1.1) for i in range(n)]; r[0], r[-1] = rad - .3, rad + .1
    G = unary_union([Point(q).buffer(rr, resolution=10) for q, rr in zip(out, r)]); assert G.geom_type == 'Polygon', G.geom_type
    return orient(Polygon(G.exterior).simplify(0.45), -1.0), L, out
# ---- T1: Gades -> Mastia (guess: the coast road, about 6 km inland)
V1 = [(-6.19, 36.52), (-6.07, 36.40), (-5.84, 36.27), (-5.62, 36.15), (-5.43, 36.22), (-5.22, 36.45), (-4.95, 36.52), (-4.68, 36.60), (-4.45, 36.76), (-4.15, 36.82), (-3.80, 36.80), (-3.45, 36.80), (-3.10, 36.82), (-2.75, 36.97), (-2.48, 37.00),
      (-2.15, 37.12), (-1.95, 37.32), (-1.62, 37.50), (-1.35, 37.58), (-1.05, 37.62)]
# ---- T2: Mastia -> Akra Leuke -> C. Nao
V2 = [(-1.05, 37.62), (-0.92, 37.78), (-0.88, 37.94), (-0.78, 38.08), (-0.66, 38.20), (-0.55, 38.33), (-0.45, 38.43), (-0.33, 38.54), (-0.18, 38.64), (-0.02, 38.72), (0.10, 38.77), (0.17, 38.775)]
res = {}
for nm, via, kw in (('T1', V1, dict(nsm=30)), ('T2', V2, dict(nsm=20))):
    S, L, cl = army(via, **kw); S0 = S; S = S.intersection(LAND); S = max(getattr(S, 'geoms', [S]), key=lambda p: p.area); S = orient(Polygon(S.exterior).simplify(0.3), -1.0); print('  clipped to land: %.0f -> %.0f km2, parts dropped %.1f km2' % (S0.area, S.area, S0.intersection(LAND).area - S.area)); res[nm] = (S, L); lat = [bw(q)[1] for q in S.exterior.coords]
    print('%s: centreline %.0f km (%.1f days at 16.09) area %.0f km2 width %.1f km | sea overlap %.0f km2 (%.0f%%) | valid %s' % (nm, L, L / 16.09, S.area, 2 * S.area / S.length, S.difference(LAND).area, 100 * S.difference(LAND).area / S.area, S.is_valid))
pickle.dump({k: ([bw(q) for q in v[0].exterior.coords][:-1]) for k, v in res.items()}, open(os.path.join(HERE, 'hamilcar232_army.pkl'), 'wb'))
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
fig, ax = plt.subplots(figsize=(14, 7))
for g in getattr(LAND, 'geoms', [LAND]): xs, ys = zip(*[bw(q) for q in g.exterior.coords]); ax.fill(xs, ys, color='#e8e4c8'); ax.plot(xs, ys, color='#888866', lw=.4)
for k_, c in (('T1', 'tab:purple'), ('T2', 'tab:blue')): xs, ys = zip(*[bw(q) for q in res[k_][0].exterior.coords]); ax.fill(xs, ys, color=c, alpha=.7)
for nm, p in {'Gades': (-6.29, 36.53), 'Malaca': (-4.42, 36.72), 'Almeria': (-2.46, 36.84), 'Mastia': (-0.99, 37.60), 'Alicante': (-0.48, 38.35), 'C. Nao': (0.19, 38.80)}.items(): ax.plot(*p, 'ko', ms=3); ax.annotate(nm, p, xytext=(3, 3), textcoords='offset points', fontsize=8)
for xv in (-5.0, 0.0): ax.axvline(xv, color='k', lw=.5, ls='--')
ax.set_xlim(-7, 0.6); ax.set_ylim(35.9, 39.1); ax.set_aspect(1 / math.cos(math.radians(37.5))); ax.grid(alpha=.3); plt.tight_layout(); plt.savefig(EXP + r'\hamilcar232_army.png', dpi=80)
