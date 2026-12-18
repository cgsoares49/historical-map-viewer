import sys, os, math, numpy as np, pickle
HERE = os.path.dirname(os.path.abspath(__file__)); MP = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, MP); sys.path.insert(0, HERE)
import export_polity_polygons as X
from zq_nw_view import Z234, Q234, Z236, A, t, H
from shapely.geometry import box, Polygon
from shapely.ops import unary_union
from PIL import Image, ImageDraw, ImageFont
X.DATA_DIR = r"C:\My stuff\mapper"; YEAR = -234.5; a2 = lambda g: g.area*9800
smooth = lambda g: g.buffer(0.10).buffer(-0.20).buffer(0.10)
WEST = box(104.0, 38.0, 114.0, 43.5)                       # scope: tiles up to lon 114 (130/108 and west; 125/105, 125/110)
Zr = smooth(Z234).intersection(box(112.5, 38.0, 114.0, 43.5))   # Zhao east strip kept
Qg = smooth(Q234).intersection(WEST)
mz = []
for la, los in (('125', ('105', '110')), ('130', ('102', '108'))):
    for lo in los:
        T = X.load_tile(la, lo)
        for e in T['par_entries']:
            if e['areaType'] not in (1, 2) or not e['polyRefs']: continue
            dr = X.match_date(e['dateRanges'], YEAR)
            if not dr or X.is_transient(e['polyRefs'], T['pol_by_index']) or dr['name'] != 'Zhao': continue
            try: ring, _ = X.build_combined_ring(e['polyRefs'], T['cst_by_index'], T['pol_by_index']); g = X.ring_to_polygon(ring, [0])
            except Exception: continue
            mz.append(g.buffer(0))
MZ = unary_union(mz).intersection(WEST)
def drop_small(g, mn=400):
    ps = [q for q in getattr(g, 'geoms', [g]) if q.area*9800 >= mn]; return unary_union(ps) if ps else Polygon()
Qg2 = drop_small(Qg.buffer(0.07).buffer(-0.07).buffer(-0.12).buffer(0.12), 800)       # close slivers, open away thin tails
Zr2 = drop_small(Zr.buffer(0.07).buffer(-0.07), 800)
U = Zr2.union(Qg2).buffer(0.12).buffer(-0.12)                               # join the thin gaps between the two Histodome outlines
ZHAO_KEEP = drop_small(MZ.intersection(Zr2).difference(Qg2), 400)
UNK = drop_small(MZ.difference(U), 300)
QIN_GAIN = drop_small(MZ.difference(ZHAO_KEEP).difference(UNK), 300)
UNK = MZ.difference(ZHAO_KEEP).difference(QIN_GAIN)
print('MAPPER Zhao (lon<114) %.0f km2 -> Qin gain %.0f, Zhao keeps %.0f, becomes unowned %.0f' % (a2(MZ), a2(QIN_GAIN), a2(ZHAO_KEEP), a2(UNK)))
lon0, lon1, lat0, lat1 = 106.0, 115.0, 38.8, 42.6; S = 1500/(lon1-lon0); k = math.cos(math.radians(40.5)); W, Hh = 1500, int((lat1-lat0)*S/k)
xy = lambda p: ((p[0]-lon0)*S, (lat1-p[1])*S/k); im = Image.new('RGB', (W, Hh), (232, 240, 248)); d = ImageDraw.Draw(im, 'RGBA'); f = ImageFont.truetype('arial.ttf', 20)
def poly(g, fill=None, line=None, w=3):
    for p in getattr(g, 'geoms', [g]):
        if p.is_empty: continue
        if fill: d.polygon([xy(q) for q in p.exterior.coords], fill=fill)
        if line: d.line([xy(q) for q in p.exterior.coords], fill=line, width=w)
poly(UNK, fill=(205, 205, 205, 255)); poly(ZHAO_KEEP, fill=(60, 170, 90, 255)); poly(QIN_GAIN, fill=(200, 150, 110, 255))
poly(QIN_GAIN, line=(0, 0, 0, 255), w=2); poly(ZHAO_KEEP, line=(0, 0, 0, 255), w=2)
for c, p in {'Yunzhong': (111.7, 40.8), 'Yanmen': (112.9, 39.2), 'Datong': (113.3, 40.1)}.items():
    x, y = xy(p); d.ellipse([x-5, y-5, x+5, y+5], fill='black'); d.text((x+8, y), c, fill='black', font=f, anchor='lm')
d.text((8, 6), 'PROPOSED after -234.5 (lon<114): tan = Zhao->Qin, green = Zhao kept, grey = Zhao->unowned (Histodome-shaped)', fill='black', font=f)
im.save(MP + '/exports/histodome_zhao_nw_234_proposal.png')
pickle.dump({'QIN_GAIN': QIN_GAIN, 'ZHAO_KEEP': ZHAO_KEEP, 'UNK': UNK}, open(MP + '/exports/zq_nw_proposal.pkl', 'wb'))
