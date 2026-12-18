import sys, os, math, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); MP = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, MP); sys.path.insert(0, HERE)
import export_polity_polygons as X, histodome_zq_regions as H, histodome_new_register as R
from shapely.geometry import box
from shapely.ops import unary_union
from PIL import Image, ImageDraw, ImageFont, ImageFilter
X.DATA_DIR = r"C:\My stuff\mapper"; YEAR = -234.5
A, t = R.register(H.NEWD + '233.png', H.OLD233)
def cmask(fn, idx):
    a = np.array(Image.open(H.NEWD + fn + '.png').convert('RGB'), int); k = np.abs(a - R.PAL['new'][idx]).sum(2) < 60
    k = np.array(Image.fromarray((k*255).astype('uint8')).filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.MinFilter(7))) > 0; k[:, :780] = False; return H.clean(k)
Z234 = H.to_poly(cmask('234', 3), A, t); Q234 = H.to_poly(cmask('234', 0), A, t); Z236 = H.to_poly(cmask('236', 3), A, t)
win = box(104.5, 38.0, 117.0, 43.5); mz = []; mq = []
for la, los in (('125', ('105', '110')), ('130', ('102', '108', '114'))):
    for lo in los:
        T = X.load_tile(la, lo)
        for e in T['par_entries']:
            if e['areaType'] not in (1, 2) or not e['polyRefs']: continue
            dr = X.match_date(e['dateRanges'], YEAR)
            if not dr or X.is_transient(e['polyRefs'], T['pol_by_index']) or dr['name'] not in ('Zhao', 'Qin'): continue
            try: ring, _ = X.build_combined_ring(e['polyRefs'], T['cst_by_index'], T['pol_by_index']); g = X.ring_to_polygon(ring, [0])
            except Exception: continue
            (mz if dr['name'] == 'Zhao' else mq).append(g.buffer(0))
MZ = unary_union(mz).intersection(win); MQ = unary_union(mq).intersection(win); a2 = lambda g: g.area*9800
print('MAPPER Zhao in window %.0f km2 | Histodome Zhao-234 in window %.0f | MAPPER Zhao NOT in Histodome-234 Zhao: %.0f km2' % (a2(MZ), a2(Z234.intersection(win)), a2(MZ.difference(Z234))))
loss = MZ.difference(Z234.buffer(0.05)); print('  of which inside Histodome Qin-234 area: %.0f km2; outside any Histodome polity: %.0f km2' % (a2(loss.intersection(Q234)), a2(loss.difference(Q234.buffer(0.05)))))
print('  loss inside the NW strip polygon: %.0f' % a2(loss.intersection(H.regions()[0])))
lon0, lon1, lat0, lat1 = 104.5, 117.0, 38.0, 43.5; S = 1500/(lon1-lon0); k = np.cos(np.radians(41)); W, Hh = 1500, int((lat1-lat0)*S/k)
xy = lambda p: ((p[0]-lon0)*S, (lat1-p[1])*S/k); im = Image.new('RGB', (W, Hh), (232, 240, 248)); d = ImageDraw.Draw(im, 'RGBA'); f = ImageFont.truetype('arial.ttf', 20)
def poly(g, fill=None, line=None, w=2):
    for p in getattr(g, 'geoms', [g]):
        if p.is_empty: continue
        if fill: d.polygon([xy(q) for q in p.exterior.coords], fill=fill)
        if line: d.line([xy(q) for q in p.exterior.coords], fill=line, width=w)
poly(MQ, fill=(200, 150, 110, 255)); poly(MZ, fill=(60, 170, 90, 255)); poly(loss, fill=(255, 0, 255, 150))
poly(Z236, line=(0, 0, 160, 255), w=3); poly(Z234, line=(255, 255, 255, 255), w=3); poly(Q234, line=(120, 60, 0, 255), w=3)
for c, p in {'Yunzhong': (111.7, 40.8), 'Yanmen': (112.4, 39.5), 'Hohhot': (111.67, 40.84), 'Datong': (113.3, 40.1)}.items():
    x, y = xy(p); d.ellipse([x-5, y-5, x+5, y+5], fill='black'); d.text((x+8, y), c, fill='black', font=f, anchor='lm')
d.text((8, 6), 'MAPPER %.1f: green Zhao, tan Qin | pink = MAPPER Zhao outside Histodome-234 Zhao | blue line Histodome Zhao 236, white = 234, brown = Qin 234' % YEAR, fill='black', font=f)
im.save(MP + '/exports/histodome_zhao_nw_234_view.png')
