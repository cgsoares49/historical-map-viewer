# Overlay new-series Histodome Zhao changes (236->234 NW strip, 234->233 SE lobe) on MAPPER's current Zhao/Qin at a date. Read-only on C:\My stuff\mapper.
import sys, os, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); MP = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, MP); sys.path.insert(0, HERE)
import export_polity_polygons as X, histodome_new_register as R
from PIL import Image, ImageDraw, ImageFont, ImageFilter
X.DATA_DIR = r"C:\My stuff\mapper"
NEWD = "C:/My stuff/HISTORY/downloaded maps/new Histodome pre_Qin China/"; OLD233 = "C:/My stuff/HISTORY/downloaded maps/03C BC/China/histodome 233 BC.png"
YEAR = float(sys.argv[1]) if len(sys.argv) > 1 else -233.9
m = np.load(os.path.join(HERE, 'histodome_model.npy')); n, l0 = m[0], m[1]; M = m[2:].reshape(3, 2)
def inv(P):
    Xy = (P - M[2]) @ np.linalg.inv(M[:2]); r = np.hypot(Xy[:, 0], Xy[:, 1]); th = np.arctan2(Xy[:, 0], -Xy[:, 1])
    return np.c_[l0 + np.degrees(th/n), np.degrees(np.pi/2 - 2*np.arctan((r*n)**(1/n)))]
A, t = R.register(NEWD + '233.png', OLD233)
def zhao_mask(fn):
    a = np.array(Image.open(NEWD + fn + '.png').convert('RGB'), int); k = np.abs(a - R.PAL['new'][3]).sum(2) < 60
    k = np.array(Image.fromarray((k*255).astype('uint8')).filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.MinFilter(7))) > 0
    k[:, :780] = False; return k
Z = {y: zhao_mask(y) for y in ('236', '234', '233')}
def geo_of_mask(mk, step=3):
    ys, xs = np.where(mk); sel = np.arange(0, len(xs), step); P = np.c_[xs[sel], ys[sel]].astype(float) @ A.T + t; return inv(P)
NW = Z['236'] & ~Z['234']; NW = np.array(Image.fromarray((NW*255).astype('uint8')).filter(ImageFilter.MinFilter(5)).filter(ImageFilter.MaxFilter(5))) > 0
LOBE = Z['234'] & ~Z['233']; LOBE = np.array(Image.fromarray((LOBE*255).astype('uint8')).filter(ImageFilter.MinFilter(5)).filter(ImageFilter.MaxFilter(5))) > 0
print('NW strip px', NW.sum(), 'lobe px', LOBE.sum())
lon0, lon1, lat0, lat1 = 106.0, 119.0, 34.0, 42.6; S = 1500/(lon1-lon0); k = np.cos(np.radians(38)); W, H = 1500, int((lat1-lat0)*S/k)
xy = lambda p: ((p[0]-lon0)*S, (lat1-p[1])*S/k)
im = Image.new('RGB', (W, H), (232, 240, 248)); d = ImageDraw.Draw(im, 'RGBA'); f = ImageFont.truetype('arial.ttf', 22); fs = ImageFont.truetype('arial.ttf', 15)
cols = {'Zhao': (60, 170, 90), 'Qin': (200, 150, 110), 'Yan': (170, 100, 170), 'Qi': (80, 100, 210), 'Wei': (150, 90, 160), 'Han': (110, 140, 190), 'Chu': (150, 40, 40)}
names = {}
for la, los in (('120', ('105', '110', '115')), ('125', ('105', '110', '115')), ('130', ('102', '108', '114'))):
    for lo in los:
        try: T = X.load_tile(la, lo)
        except Exception as e: print('skip', la, lo, e); continue
        for e in T['par_entries']:
            if e['areaType'] not in (1, 2) or e['dotPoint'] or not e['polyRefs']: continue
            dr = X.match_date(e['dateRanges'], YEAR)
            if not dr or X.is_transient(e['polyRefs'], T['pol_by_index']): continue
            root = dr['name'].split(' - ')[0].replace('Kingdom of ', '').replace('State of ', '')
            c = cols.get(root, (215, 215, 205)); names[root] = names.get(root, 0) + 1
            try: ring, _ = X.build_combined_ring(e['polyRefs'], T['cst_by_index'], T['pol_by_index']); g = X.ring_to_polygon(ring, [0])
            except Exception: continue
            for p in getattr(g, 'geoms', [g]):
                d.polygon([xy(q) for q in p.exterior.coords], fill=c + (255,), outline=(60, 60, 60, 255))
print('polities drawn at', YEAR, sorted(names.items(), key=lambda kv: -kv[1])[:14])
def dots(G, colr):
    for lon, lat in G:
        x, y = xy((lon, lat))
        if 0 <= x < W and 0 <= y < H: d.rectangle([x-1, y-1, x+1, y+1], fill=colr)
dots(geo_of_mask(NW), (255, 0, 255, 150)); dots(geo_of_mask(LOBE), (255, 230, 0, 170))
for c, p in {'Yanmen (~112.8E 39.5N)': (112.8, 39.5), 'Yunzhong (~111.2E 40.6N)': (111.2, 40.6), 'Handan': (114.49, 36.61), 'Pingyang (guess)': (114.9, 36.3), 'Yi\'an (~115.2E 37.9N)': (115.2, 37.9), 'Wucheng (~115.8E 36.7N)': (115.8, 36.7)}.items():
    x, y = xy(p); d.ellipse([x-5, y-5, x+5, y+5], fill='black'); d.text((x+9, y), c, fill='black', font=fs, anchor='lm')
d.text((10, 8), 'MAPPER at %.1f (fills) | magenta = Zhao NW strip lost 236->234 (new Histodome) | yellow = Zhao lobe lost 234->233' % YEAR, fill='black', font=f)
im.save(MP + '/exports/histodome_zhao_qin_233_overlay.png'); print('saved')
