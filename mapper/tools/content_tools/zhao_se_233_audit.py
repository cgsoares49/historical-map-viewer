import sys, os, shutil, math, pickle
HERE = os.path.dirname(os.path.abspath(__file__)); MP = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, MP); sys.stdout.reconfigure(encoding='utf-8')
import export_polity_polygons as X
from shapely.ops import unary_union
from shapely.geometry import box, Point
ST = os.path.join(os.environ.get('TEMP', '.'), 'zs_stage'); shutil.rmtree(ST, ignore_errors=True)
TL = (('125', '110'), ('125', '115'))
for la, lo in TL:
    for d in ('polareas', 'pols', 'coasts'): os.makedirs('%s/%s/%s' % (ST, d, la), exist_ok=True)
    shutil.copy(MP + '/exports/PAR%s_%s_zhao233_draft.ASC' % (lo, la), '%s/polareas/%s/PAR%s.ASC' % (ST, la, lo)); shutil.copy(MP + '/exports/POL%s_%s_zhao233_draft.PRN' % (lo, la), '%s/pols/%s/POL%s.PRN' % (ST, la, lo))
    for f in os.listdir('C:/My stuff/mapper/coasts/%s' % la):
        if f.upper().startswith('CST%s' % lo): shutil.copy('C:/My stuff/mapper/coasts/%s/%s' % (la, f), '%s/coasts/%s/%s' % (ST, la, f))
def polys(dd, year):
    X.DATA_DIR = dd; out = []
    for la, lo in TL:
        T = X.load_tile(la, lo)
        for e in T['par_entries']:
            if e['areaType'] not in (1, 2) or e['dotPoint'] or not e['polyRefs']: continue
            dr = X.match_date(e['dateRanges'], year)
            if not dr or X.is_transient(e['polyRefs'], T['pol_by_index']) or dr['name'] == 'UNKNOWN': continue
            ring, _ = X.build_combined_ring(e['polyRefs'], T['cst_by_index'], T['pol_by_index']); g = X.ring_to_polygon(ring, [0])
            if g is None: continue
            out.append((dr['name'], g.buffer(0), g.is_valid, (la, lo, e['entryIndex'])))
    return out
km = lambda g: g.area*9800
res = {}
for y in (-233.7, -233.3):
    for nm, dd in (('canon', 'C:/My stuff/mapper'), ('draft', ST)): res[(y, nm)] = polys(dd, y)
    for nm in ('canon', 'draft'):
        L = res[(y, nm)]; inv = [k for n, g, v, k in L if not v]
        print(y, nm, 'entries', len(L), 'invalid', inv, '| ' + ', '.join('%s %.0f' % (n, km(unary_union([g for m, g, v, k in L if m == n]))) for n in ('Zhao', 'Qin')))
    # overlaps among draft polygons of different polities (>20 km2)
    L = res[(y, 'draft')]; bad = []
    for i in range(len(L)):
        for j in range(i+1, len(L)):
            if L[i][1].intersects(L[j][1]):
                ov = L[i][1].intersection(L[j][1]).area*9800
                if ov > 20: bad.append((L[i][3], L[j][3], round(ov)))
    print('   overlaps >20 km2:', bad)
names = sorted({n for n, g, v, k in res[(-233.7, 'canon')]})
a = unary_union([g for n, g, v, k in res[(-233.7, 'canon')]]); b = unary_union([g for n, g, v, k in res[(-233.3, 'draft')]])
print('all-polity footprint before %.0f after %.0f; lost %.0f gained %.0f km2' % (km(a), km(b), km(a.difference(b)), km(b.difference(a))))
for n in ('Zhao', 'Qin', 'Tian Qi'):
    za = unary_union([g for m, g, v, k in res[(-233.7, 'canon')] if m == n]); zb = unary_union([g for m, g, v, k in res[(-233.3, 'draft')] if m == n])
    print(n, 'gained %.0f lost %.0f' % (km(zb.difference(za)), km(za.difference(zb))))
pickle.dump({k: [(n, g) for n, g, v, kk in L] for k, L in res.items()}, open(MP + '/exports/zs_audit.pkl', 'wb'))
