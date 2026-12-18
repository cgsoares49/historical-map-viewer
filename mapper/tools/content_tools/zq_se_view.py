import sys, os, math, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); MP = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, MP); sys.path.insert(0, HERE); sys.stdout.reconfigure(encoding='utf-8')
import export_polity_polygons as X, histodome_zq_regions as H, histodome_new_register as R
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from shapely.geometry import box
from shapely.ops import unary_union
X.DATA_DIR = r"C:\My stuff\mapper"; YEAR = -233.6
A, t = R.register(H.NEWD + '233.png', H.OLD233)
def cm(fn, idx):
    a = np.array(Image.open(H.NEWD + fn + '.png').convert('RGB'), int); k = np.abs(a - R.PAL['new'][idx]).sum(2) < 60
    k = np.array(Image.fromarray((k*255).astype('uint8')).filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.MinFilter(7))) > 0; k[:, :780] = False; return H.clean(k)
Z234 = H.to_poly(cm('234', 3), A, t); Z233 = H.to_poly(cm('233', 3), A, t); Q233 = H.to_poly(cm('233', 0), A, t)
lon0, lon1, lat0, lat1 = 113.3, 117.6, 35.6, 39.0; S = 1500/(lon1-lon0); k = math.cos(math.radians(37.3)); W, Hh = 1500, int((lat1-lat0)*S/k)
xy = lambda p: ((p[0]-lon0)*S, (lat1-p[1])*S/k); im = Image.new('RGB', (W, Hh), (232, 240, 248)); d = ImageDraw.Draw(im, 'RGBA'); f = ImageFont.truetype('arial.ttf', 18)
col = {'Zhao': (60, 170, 90, 255), 'Qin': (200, 150, 110, 255), 'Tian Qi': (80, 100, 210, 255), 'Wei': (150, 90, 160, 255), 'Yan': (170, 100, 170, 255), 'Chu': (150, 40, 40, 255), 'Hann': (110, 140, 190, 255)}
lab = []
for la, lo in (('125', '110'), ('125', '115')):
    T = X.load_tile(la, lo)
    for e in T['par_entries']:
        if e['areaType'] not in (1, 2) or not e['polyRefs']: continue
        dr = X.match_date(e['dateRanges'], YEAR)
        if not dr or X.is_transient(e['polyRefs'], T['pol_by_index']) or dr['name'] == 'UNKNOWN': continue
        try: ring, _ = X.build_combined_ring(e['polyRefs'], T['cst_by_index'], T['pol_by_index']); g = X.ring_to_polygon(ring, [0])
        except Exception: continue
        if g is None or not g.intersects(box(lon0, lat0, lon1, lat1)): continue
        for p in getattr(g, 'geoms', [g]): d.polygon([xy(q) for q in p.exterior.coords], fill=col.get(dr['name'], (215, 215, 205, 255)), outline=(40, 40, 40, 255))
        c = g.representative_point(); lab.append((c, '%s/%s#%d %s' % (la, lo, e['entryIndex'], dr['name'])))
def line(g, c, w=3):
    for p in getattr(g, 'geoms', [g]):
        if not p.is_empty: d.line([xy(q) for q in p.exterior.coords], fill=c, width=w)
line(Z234, (0, 0, 255, 255)); line(Z233, (255, 255, 255, 255), 3)
for c, s in lab:
    if lon0 < c.x < lon1 and lat0 < c.y < lat1: d.text(xy((c.x, c.y)), s, fill='black', font=f)
for nm, p in {'Handan': (114.49, 36.61), 'Wucheng?': (115.8, 36.7), "Yi'an?": (114.9, 38.0)}.items():
    x, y = xy(p); d.ellipse([x-5, y-5, x+5, y+5], fill='black'); d.text((x+8, y), nm, fill='black', font=f, anchor='lm')
d.text((8, 6), 'MAPPER at %.1f | blue line = Histodome Zhao 234, white line = Histodome Zhao 233 (new series)' % YEAR, fill='black', font=f)
im.save(MP + '/exports/zq_se_view.png')
