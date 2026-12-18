import sys, os, math, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); MP = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, MP); sys.path.insert(0, HERE)
import export_polity_polygons as X, histodome_zq_regions as H, histodome_new_register as R
from zq_nw_view import cmask, A, t, Z234, Q234, Z236
YEAR = -234.5; a2 = lambda g: g.area*9800
Zb = Z234.buffer(0.06)
for la, lo in (('125', '105'), ('125', '110'), ('125', '115'), ('130', '102'), ('130', '108'), ('130', '114'), ('130', '120')):
    try: T = X.load_tile(la, lo)
    except Exception as e: print('skip', la, lo); continue
    for e in T['par_entries']:
        if e['areaType'] not in (1, 2) or not e['polyRefs']: continue
        dr = X.match_date(e['dateRanges'], YEAR)
        if not dr or X.is_transient(e['polyRefs'], T['pol_by_index']) or dr['name'] != 'Zhao': continue
        try: ring, _ = X.build_combined_ring(e['polyRefs'], T['cst_by_index'], T['pol_by_index']); g = X.ring_to_polygon(ring, [0])
        except Exception: continue
        if g is None: continue
        out = g.difference(Zb)
        print('%s/%s #%d Zhao %s..%s total %.0f km2 bounds %s | outside Hist-Zhao %.0f (in Hist-Qin %.0f)' % (la, lo, e['entryIndex'], dr['from'], dr['to'], a2(g), [round(v, 1) for v in g.bounds], a2(out), a2(out.intersection(Q234))))
