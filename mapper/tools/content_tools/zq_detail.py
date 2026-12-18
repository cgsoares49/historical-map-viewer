import sys, os, math, pickle
HERE = os.path.dirname(os.path.abspath(__file__)); MP = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, MP); sys.path.insert(0, HERE); sys.stdout.reconfigure(encoding='utf-8')
import export_polity_polygons as X
from PIL import Image, ImageDraw, ImageFont
X.DATA_DIR = r"C:\My stuff\mapper"; YEAR = -234.5
PK = pickle.load(open(MP + '/exports/zq_nw_proposal.pkl', 'rb'))
lon0, lon1, lat0, lat1 = 108.0, 114.5, 39.0, 41.8; S = 2200/(lon1-lon0); k = math.cos(math.radians(40.4)); W, Hh = 2200, int((lat1-lat0)*S/k)
xy = lambda p: ((p[0]-lon0)*S, (lat1-p[1])*S/k); im = Image.new('RGB', (W, Hh), (240, 244, 250)); d = ImageDraw.Draw(im, 'RGBA'); f = ImageFont.truetype('arial.ttf', 17)
col = {'Zhao': (60, 170, 90, 120), 'Qin': (200, 150, 110, 150), 'Linhu': (170, 100, 200, 120), 'UNKNOWN': (230, 230, 230, 0)}
rows = []
for la, lo in (('125', '105'), ('125', '110'), ('130', '102'), ('130', '108')):
    T = X.load_tile(la, lo); P = T['pol_by_index']
    for e in T['par_entries']:
        if e['areaType'] not in (1, 2) or not e['polyRefs']: continue
        dr = X.match_date(e['dateRanges'], YEAR)
        if not dr or X.is_transient(e['polyRefs'], P) or dr['name'] == 'UNKNOWN': continue
        try: ring, _ = X.build_combined_ring(e['polyRefs'], T['cst_by_index'], T['pol_by_index']); g = X.ring_to_polygon(ring, [0])
        except Exception: continue
        if g is None or g.is_empty or not g.intersects(__import__('shapely.geometry', fromlist=['box']).box(lon0, lat0, lon1, lat1)): continue
        for p in getattr(g, 'geoms', [g]): d.polygon([xy(q) for q in p.exterior.coords], fill=col.get(dr['name'], (150, 150, 255, 90)))
        rows.append((la + '/' + lo, e['entryIndex'], dr['name'], e['polyRefs'], round(g.area*9800)))
    for i, b in P.items():
        if not any(a <= YEAR <= c for a, c in b['dateRanges'] if a > -9000): continue
        pts = b['points']
        if not any(lon0 <= q[0] <= lon1 and lat0 <= q[1] <= lat1 for q in pts): continue
        d.line([xy(q) for q in pts], fill=(0, 0, 0, 255), width=2)
        m = pts[len(pts)//2]; d.text(xy(m), '%s/%d' % (lo, i), fill=(160, 0, 0, 255), font=f)
for key, c in (('QIN_GAIN', (0, 0, 255, 255)), ('ZHAO_KEEP', (255, 0, 255, 255))):
    for p in getattr(PK[key], 'geoms', [PK[key]]): d.line([xy(q) for q in p.exterior.coords], fill=c, width=3)
for x in (108, 110, 112, 114): d.line([xy((x, lat0)), xy((x, lat1))], fill=(120, 120, 120, 255), width=1)
d.line([xy((lon0, 40)), xy((lon1, 40))], fill=(120, 120, 120, 255), width=1)
im.save(MP + '/exports/zq_nw_detail.png')
for r in rows: print(r)
