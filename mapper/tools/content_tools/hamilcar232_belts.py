r"""-232.5 Hamilcar: two Carthage coastal belts (Abdera-Murcia gap strip, Murcia piece-Cape Nao belt). Proposal picture; no files."""
import sys, os, math, pickle
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from rome232_layers import *
from shapely.geometry import MultiPolygon
from shapely import affinity
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
LAT0 = 38.0; KXs = 111.32 * math.cos(math.radians(LAT0)); KYs = 110.57
k = lambda g: affinity.scale(g, KXs, KYs, origin=(0, 0)); unk = lambda g: affinity.scale(g, 1 / KXs, 1 / KYs, origin=(0, 0))
T = {lo: X.load_tile('125', lo) for lo in ('350', '355', '000')}
def ent(lo, i):
    t = T[lo]; e = next(e for e in t['par_entries'] if e['entryIndex'] == i); r, _ = X.build_combined_ring(e['polyRefs'], t['cst_by_index'], t['pol_by_index']); return X.ring_to_polygon(r, [0]).buffer(0)
M32, B36, C35, C42, C33 = ent('355', 32), ent('355', 36), ent('355', 35), ent('355', 42), ent('355', 33)
def land_union():
    out = []
    for lo, t in T.items():
        for e in t['par_entries']:
            if e['areaType'] not in (1, 2) or not e['polyRefs']: continue
            dr = X.match_date(e['dateRanges'], -232.5)
            if not dr or X.is_transient(e['polyRefs'], t['pol_by_index']): continue
            try: r, _ = X.build_combined_ring(e['polyRefs'], t['cst_by_index'], t['pol_by_index']); g = X.ring_to_polygon(r, [0])
            except Exception: continue
            if g is not None and not g.is_empty: out.append(g.buffer(0))
    return unary_union(out)
LAND = land_union(); LANDk = k(LAND)
DEPTH_B, DEPTH_A = 17.0, 15.0
cB = LineString(list(T['355']['cst_by_index'][23]['points']) + list(T['355']['cst_by_index'][7]['points'])[1:])
cA = LineString(list(T['355']['cst_by_index'][17]['points']) + list(T['000']['cst_by_index'][3]['points'])[1:])
OLD = unary_union([k(M32), k(B36), k(C35), k(C42), k(C33)])
def belt(coast, depth, clip):
    g = k(coast).buffer(depth, cap_style=2).intersection(LANDk).difference(OLD).intersection(k(clip)); g = max(getattr(g, 'geoms', [g]), key=lambda p: p.area); return g
clipB = box(-2.8885, 36.6, -1.45, 37.7); clipA = box(-1.2, 37.85, 0.3, 38.80)
BB = belt(cB, DEPTH_B, clipB); AA = belt(cA, DEPTH_A, clipA)
# Elche bite out of the Alicante belt (open to the inland side, not a keyhole)
ELCHE = k(Point(-0.70, 38.27)).buffer(9.0); AA = AA.difference(ELCHE); AA = max(getattr(AA, 'geoms', [AA]), key=lambda p: p.area) if AA.geom_type != 'Polygon' else AA
BBs, AAs = BB.simplify(1.2), AA.simplify(1.2)
print('gap strip %.0f km2 (%d verts) | Alicante belt %.0f km2 (%d verts)' % (BB.area, len(BBs.exterior.coords), AA.area, len(AAs.exterior.coords)))
fig, ax = plt.subplots(figsize=(13, 10))
for t in T.values():
    for c in t['cst_by_index'].values(): p = c['points']; ax.plot([q[0] for q in p], [q[1] for q in p], color='#777755', lw=.6)
for g, c, a in ((C35, 'tab:red', .25), (C42, 'tab:red', .25), (C33, 'tab:red', .25), (B36, 'tab:red', .6), (M32, 'tab:red', .6)):
    for gg in getattr(g, 'geoms', [g]): xs, ys = zip(*gg.exterior.coords); ax.fill(xs, ys, color=c, alpha=a)
for g, lab in ((BBs, 'gap strip'), (AAs, 'Alicante belt')):
    gl = unk(g); xs, ys = zip(*gl.exterior.coords); ax.fill(xs, ys, color='tab:red', alpha=.6); ax.plot(xs, ys, color='darkred', lw=1.2)
    ax.annotate(lab, (gl.centroid.x, gl.centroid.y), fontsize=8)
for nm, p in {'Abdera': (-3.02, 36.75), 'Almeria': (-2.46, 36.84), 'Mastia/Cartagena': (-0.99, 37.60), 'C. Palos': (-0.69, 37.63), 'Elche (Helike)': (-0.70, 38.27), 'Alicante': (-0.48, 38.35), 'C. Nao': (0.1936, 38.7997), 'Denia': (0.11, 38.84)}.items(): ax.plot(*p, 'ko', ms=4); ax.annotate(nm, p, xytext=(4, 3), textcoords='offset points', fontsize=9)
ax.axvline(0.0, color='k', lw=.5, ls='--'); ax.set_xlim(-3.7, 0.5); ax.set_ylim(36.5, 39.0); ax.set_aspect(1 / math.cos(math.radians(37.8))); ax.grid(alpha=.3)
plt.tight_layout(); plt.savefig(EXP + r'\hamilcar232_belts.png', dpi=80)
pickle.dump((BBs, AAs), open(HERE + r'\hamilcar232_belts.pkl', 'wb'))
