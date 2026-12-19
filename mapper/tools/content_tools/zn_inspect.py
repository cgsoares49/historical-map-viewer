import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); MP = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, MP); sys.stdout.reconfigure(encoding='utf-8')
import export_polity_polygons as X
from PIL import Image, ImageDraw, ImageFont
X.DATA_DIR = os.environ.get("ZN_DATA", r"C:\My stuff\mapper"); YEAR = float(sys.argv[1]) if len(sys.argv) > 1 else -234.3
lon0, lon1, lat0, lat1 = [float(v) for v in (sys.argv[2:6] if len(sys.argv) > 5 else (109.5, 116.5, 38.8, 42.8))]
S = 1500/(lon1-lon0); k = math.cos(math.radians((lat0+lat1)/2)); W, H = 1500, int((lat1-lat0)*S/k)
xy = lambda p: ((p[0]-lon0)*S, (lat1-p[1])*S/k); im = Image.new('RGB', (W, H), (232, 240, 248)); d = ImageDraw.Draw(im, 'RGBA'); f = ImageFont.truetype('arial.ttf', 15)
col = {'Zhao': (60, 170, 90, 150), 'Qin': (200, 150, 110, 170), 'Yan': (170, 100, 170, 150), 'Wei': (150, 90, 160, 150)}
lines = []
for la, lo in (('130', '102'), ('130', '108'), ('130', '114'), ('125', '105'), ('125', '110'), ('125', '115')):
    T = X.load_tile(la, lo)
    for e in T['par_entries']:
        if e['areaType'] not in (1, 2) or not e['polyRefs']: continue
        dr = X.match_date(e['dateRanges'], YEAR)
        if not dr or X.is_transient(e['polyRefs'], T['pol_by_index']) or dr['name'] == 'UNKNOWN': continue
        try: ring, _ = X.build_combined_ring(e['polyRefs'], T['cst_by_index'], T['pol_by_index']); g = X.ring_to_polygon(ring, [0])
        except Exception as ex: print('ERR', la, lo, e['entryIndex'], ex); continue
        if g is None: continue
        for p in getattr(g, 'geoms', [g]):
            if p.geom_type == 'Polygon':
                d.polygon([xy(q) for q in p.exterior.coords], fill=col.get(dr['name'], (210, 210, 200, 150)))
        c = g.representative_point()
        if lon0 < c.x < lon1 and lat0 < c.y < lat1: d.text(xy((c.x, c.y)), '%s/%s#%d %s' % (la, lo, e['entryIndex'], dr['name']), fill='black', font=f)
    for idx, b in T['pol_by_index'].items():
        if not any(a <= YEAR <= bb for a, bb in b['dateRanges'] if a > -9000): continue
        if not b['dateRanges'] or b['dateRanges'][0][0] != -9998.0: continue
        pts = b['points']
        if any(lon0 <= q[0] <= lon1 and lat0 <= q[1] <= lat1 for q in pts):
            d.line([xy(q) for q in pts], fill=(0, 0, 255, 255), width=2); m = pts[len(pts)//2]; d.text(xy(m), 'P%s/%s:%d' % (la[1:], lo, idx), fill=(0, 0, 200), font=f)
            for q in (pts[0], pts[-1]): x, y = xy(q); d.ellipse([x-3, y-3, x+3, y+3], fill=(255, 0, 0))
im.save(MP + '/exports/zn_inspect.png')
