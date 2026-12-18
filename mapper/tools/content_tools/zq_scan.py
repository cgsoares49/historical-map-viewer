import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); MP = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, MP); sys.path.insert(0, HERE)
import export_polity_polygons as X, histodome_zq_regions as H
from shapely.geometry import box
X.DATA_DIR = r"C:\My stuff\mapper"
nw, lobe = H.regions(); K = 111.2*111.2*math.cos(math.radians(38))/111.2
for tag, reg, yr, tiles in (('NW', nw, -234.5, (('125', '105'), ('125', '110'), ('130', '102'), ('130', '108'))), ('LOBE', lobe, -233.5, (('125', '110'), ('125', '115')))):
    print('====', tag, 'at', yr)
    for la, lo in tiles:
        T = X.load_tile(la, lo)
        for e in T['par_entries']:
            if e['areaType'] not in (0, 1, 2) or not e['polyRefs']: continue
            dr = X.match_date(e['dateRanges'], yr)
            if not dr or X.is_transient(e['polyRefs'], T['pol_by_index']): continue
            try: ring, _ = X.build_combined_ring(e['polyRefs'], T['cst_by_index'], T['pol_by_index']); g = X.ring_to_polygon(ring, [0])
            except Exception: continue
            if g is None: continue
            ix = g.intersection(reg)
            if ix.area*9800 < 150: continue
            print('%s/%s #%d type%d "%s" refs=%s range=%s..%s total %.0f km2, inside region %.0f km2' % (la, lo, e['entryIndex'], e['areaType'], dr['name'], [r[0] for r in e['polyRefs']][:8], dr['from'], dr['to'], g.area*9800, ix.area*9800))
