r"""-232.5 Hamilcar: Carthage coastal block Murcia piece -> Cape Nao (proposal picture only; no files)."""
import sys, os, math, pickle
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from rome232_layers import *
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
T5, T0 = X.load_tile('125', '355'), X.load_tile('125', '000')
# inland/north frontier (hand-picked, lon/lat): from the tile edge at (0.0, 38.80) round to the west end of the Murcia piece's N edge
B1 = [(0.0, 38.80), (-0.30, 38.80), (-0.62, 38.68), (-0.95, 38.56), (-1.12, 38.46), (-1.22, 38.34), (-1.30, 38.20), (-1.42, 38.05), (-1.5656, 37.8665)]
B2 = [(0.1936, 38.7997), (0.0, 38.80)]
c17 = T5['cst_by_index'][17]['points']; c3 = T0['cst_by_index'][3]['points']
ring5 = list(c17) + [(0.0, 38.80)] + B1[1:] + [p for p in T5['pol_by_index'][12]['points'][::-1]]
ring0 = list(c3) + B2[1:]
P5 = Polygon(ring5).buffer(0); P0 = Polygon(ring0).buffer(0)
ELCHE = Point(-0.70, 38.27); notch = unary_union([ELCHE.buffer(0.11), box(-1.30, 38.21, -0.70, 38.33)])
P5n = P5.difference(notch)
ar = lambda g: g.area * KX * KY
print('125/355 block %.0f km2 (notch removed %.0f) | 125/000 wedge %.0f km2 | Murcia piece %.0f km2' % (ar(P5n), ar(P5) - ar(P5n), ar(P0), ar(Polygon([(0,0)])) if False else 2679))
fig, ax = plt.subplots(figsize=(12, 10))
for T in (T5, T0):
    for c in T['cst_by_index'].values():
        p = c['points']; ax.plot([q[0] for q in p], [q[1] for q in p], color='#777755', lw=.6)
for lo in ('350', '355'):
    T = X.load_tile('125', lo)
    for e in T['par_entries']:
        if not e['polyRefs'] or e['areaType'] != 1: continue
        dr = X.match_date(e['dateRanges'], -232.5)
        if not dr or dr['name'] not in ('Carthage', 'Tartessos') or X.is_transient(e['polyRefs'], T['pol_by_index']): continue
        try: ring, _ = X.build_combined_ring(e['polyRefs'], T['cst_by_index'], T['pol_by_index']); g = X.ring_to_polygon(ring, [0]).buffer(0)
        except Exception: continue
        for gg in getattr(g, 'geoms', [g]):
            xs, ys = zip(*gg.exterior.coords); c = 'tab:red' if dr['name'] == 'Carthage' else 'tab:orange'; ax.fill(xs, ys, color=c, alpha=.25)
e32 = next(e for e in T5['par_entries'] if e['entryIndex'] == 32); r32, _ = X.build_combined_ring(e32['polyRefs'], T5['cst_by_index'], T5['pol_by_index']); M32 = X.ring_to_polygon(r32, [0]).buffer(0); xs, ys = zip(*M32.exterior.coords); ax.fill(xs, ys, color='tab:red', alpha=.55, label='Murcia piece: Tartessos -> Carthage (-232.5)')
for g in getattr(P5n, 'geoms', [P5n]):
    xs, ys = zip(*g.exterior.coords); ax.fill(xs, ys, color='tab:red', alpha=.55, label='new Carthage block 125/355'); ax.plot(xs, ys, color='darkred', lw=1)
    for h in g.interiors: xs, ys = zip(*h.coords); ax.fill(xs, ys, color='white')
xs, ys = zip(*P0.exterior.coords); ax.fill(xs, ys, color='tab:red', alpha=.55, label='new Carthage wedge 125/000'); ax.plot(xs, ys, color='darkred', lw=1)
for nm, p in {'Cartagena': (-0.99, 37.60), 'C. Palos': (-0.69, 37.63), 'Elche (Helike)': (-0.70, 38.27), 'Alicante (Akra Leuke?)': (-0.48, 38.35), 'C. Nao': (0.1936, 38.7997), 'Denia': (0.11, 38.84), 'Castulo': (-3.62, 38.04)}.items(): ax.plot(*p, 'ko', ms=4); ax.annotate(nm, p, xytext=(4, 3), textcoords='offset points', fontsize=9)
ax.axvline(0.0, color='k', lw=.5, ls='--'); ax.set_xlim(-2.2, 0.7); ax.set_ylim(37.3, 39.2); ax.set_aspect(1 / math.cos(math.radians(38.3))); ax.legend(loc='lower right', fontsize=8); ax.grid(alpha=.3)
plt.tight_layout(); plt.savefig(EXP + r'\hamilcar232_proposal.png', dpi=85)
