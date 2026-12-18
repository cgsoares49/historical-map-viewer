import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); MP = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, MP); sys.path.insert(0, HERE); sys.stdout.reconfigure(encoding='utf-8')
import export_polity_polygons as X
from zq_se_shapes import shapes
from shapely.geometry import box
X.DATA_DIR = r"C:\My stuff\mapper"; lobe, big = shapes()
for la, lo in (('125', '110'), ('125', '115'), ('125', '120')):
    T = X.load_tile(la, lo)
    for e in T['par_entries']:
        if e['areaType'] not in (1, 2) or not e['polyRefs']: continue
        dr = X.match_date(e['dateRanges'], -233.6)
        if not dr or dr['name'] != 'Zhao' or X.is_transient(e['polyRefs'], T['pol_by_index']): continue
        try: ring, _ = X.build_combined_ring(e['polyRefs'], T['cst_by_index'], T['pol_by_index']); g = X.ring_to_polygon(ring, [0]).buffer(0)
        except Exception as ex: print('ERR', la, lo, e['entryIndex'], ex); continue
        a = g.intersection(lobe).area*9800
        print(la, lo, '#%d' % e['entryIndex'], 'type', e['areaType'], 'area %.0f' % (g.area*9800), 'in lobe %.0f' % a, 'ranges', [(r['from'], r['to'], r['name']) for r in e['dateRanges']], 'bounds', [round(v, 2) for v in g.bounds])
