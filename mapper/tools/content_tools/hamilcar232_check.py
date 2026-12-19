import sys, os, shutil, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper"); sys.stdout.reconfigure(encoding='utf-8')
EXP = r"C:\My stuff\ClaudeTest\mapper\exports"; ST = os.environ['TEMP'] + '/hamilcar232_stage'; shutil.rmtree(ST, ignore_errors=True); M = 'C:/My stuff/mapper'
for lo in ('350', '355', '000'):
    for d in ('polareas', 'pols', 'coasts', 'inwaters'): os.makedirs('%s/%s/125' % (ST, d), exist_ok=True)
    shutil.copy('%s/PAR%s_125_hamilcar232_draft.ASC' % (EXP, lo), '%s/polareas/125/PAR%s.ASC' % (ST, lo)); shutil.copy('%s/POL%s_125_hamilcar232_draft.PRN' % (EXP, lo), '%s/pols/125/POL%s.PRN' % (ST, lo))
    for f in os.listdir('%s/coasts/125' % M):
        if f.upper().startswith('CST%s' % lo): shutil.copy('%s/coasts/125/%s' % (M, f), '%s/coasts/125/' % ST)
import export_polity_polygons as X
from shapely.geometry import Point
from shapely.ops import unary_union
KK = 111.32 * math.cos(math.radians(37.8)) * 110.57
def tiles(dd):
    X.DATA_DIR = dd; return {lo: X.load_tile('125', lo) for lo in ('350', '355', '000')}
OLD, NEW = tiles(r"C:\My stuff\mapper"), tiles(ST)
def poly(T, lo, e):
    r, _ = X.build_combined_ring(e['polyRefs'], T[lo]['cst_by_index'], T[lo]['pol_by_index']); return X.ring_to_polygon(r, [0]).buffer(0)
byl = lambda T, lo: {e['entryIndex']: e for e in T[lo]['par_entries']}
for lo, new in (('355', (32, 36, 44, 45, 46, 47)), ('000', (40, 41)), ('350', (63,))):
    for i in new:
        e = byl(NEW, lo)[i]; g = poly(NEW, lo, e); print('125/%s #%d %-34s %-24s area %6.0f km2 valid %s | refs %s' % (lo, i, e['dateRanges'][-1]['name'], [(r['from'], r['to']) for r in e['dateRanges']][-1], g.area * KK, g.is_valid, e['polyRefs']))
for i in (32, 36):
    a, b = poly(OLD, '355', byl(OLD, '355')[i]), poly(NEW, '355', byl(NEW, '355')[i]); print('#%d shape change vs canonical: %.5f km2' % (i, a.symmetric_difference(b).area * KK))
# overlap of the NEW Carthage areas with everything already static at -232.4
sta = []
for lo in ('350', '355', '000'):
    for e in OLD[lo]['par_entries']:
        if e['areaType'] == 1 and e['polyRefs'] and not X.is_transient(e['polyRefs'], OLD[lo]['pol_by_index']) and X.match_date(e['dateRanges'], -232.4) and e['dateRanges'][-1]['name'] not in ('UNKNOWN',) and not (lo == '355' and e['entryIndex'] in (32, 36)):
            try: sta.append((lo, e['entryIndex'], e['dateRanges'][-1]['name'], poly(OLD, lo, e)))
            except Exception: pass
for lo, i in (('355', 44), ('355', 45), ('000', 40)):
    g = poly(NEW, lo, byl(NEW, lo)[i]); hits = [(l, j, nm, round(g.intersection(o).area * KK, 2)) for l, j, nm, o in sta if g.intersects(o) and g.intersection(o).area * KK > 0.05]; print('new area 125/%s #%d overlaps static areas: %s' % (lo, i, hits))
print('G u A5 u wedge u #32 u #36 adjacency: G touches #32 %s, #36 %s; A5 touches #32 %s' % tuple(poly(NEW, '355', byl(NEW, '355')[a]).buffer(1e-6).intersects(poly(NEW, '355', byl(NEW, '355')[b])) for a, b in ((44, 32), (44, 36), (45, 32))))
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
fig, axs = plt.subplots(1, 3, figsize=(22, 8))
for ax, (t, ttl) in zip(axs, ((-232.7, 'March 1 (-232.8..-232.6)'), (-232.55, 'March 2 (-232.6..-232.5)'), (-232.4, 'after -232.5: Carthage SE coast'))):
    for lo in ('350', '355', '000'):
        T = NEW[lo]
        for c in T['cst_by_index'].values(): p = c['points']; ax.plot([q[0] for q in p], [q[1] for q in p], color='#777755', lw=.5)
        for e in T['par_entries']:
            if not e['polyRefs'] or e['areaType'] != 1: continue
            dr = X.match_date(e['dateRanges'], t)
            if not dr or dr['name'] not in ('Carthage', ARMY if False else 'Carthage - Army of Hamilcar Barca', 'Tartessos'): continue
            try: g = poly(NEW, lo, e)
            except Exception: continue
            if g.bounds[0] > 1 or g.bounds[2] < -7 or g.bounds[1] > 39.2 or g.bounds[3] < 35.8: continue
            col = {'Carthage': 'tab:red', 'Tartessos': 'tab:orange'}.get(dr['name'], 'tab:purple')
            for gg in getattr(g, 'geoms', [g]): xs, ys = zip(*gg.exterior.coords); ax.fill(xs, ys, color=col, alpha=.5 if col != 'tab:purple' else .8)
    ax.set_xlim(-7, 0.6); ax.set_ylim(35.9, 39.1); ax.set_aspect(1 / math.cos(math.radians(37.5))); ax.set_title(ttl); ax.grid(alpha=.3)
plt.tight_layout(); plt.savefig(EXP + r'\hamilcar232_timeline.png', dpi=60)
