import sys, os, math, pickle
HERE = os.path.dirname(os.path.abspath(__file__)); MP = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, MP); sys.path.insert(0, HERE)
from PIL import Image, ImageDraw, ImageFont
d0 = pickle.load(open(MP + '/exports/zs_audit.pkl', 'rb'))
lon0, lon1, lat0, lat1 = 113.8, 117.4, 35.8, 39.0; S = 1500/(lon1-lon0); k = math.cos(math.radians(37.3)); W, H = 1500, int((lat1-lat0)*S/k)
xy = lambda p: ((p[0]-lon0)*S, (lat1-p[1])*S/k); f = ImageFont.truetype('arial.ttf', 18)
col = {'Zhao': (60, 170, 90), 'Qin': (200, 150, 110), 'Tian Qi': (80, 100, 210), 'Wei': (150, 90, 160), 'Yan': (170, 100, 170), 'Chu': (150, 40, 40), 'Hann': (110, 140, 190)}
im = Image.new('RGB', (W*2+10, H), (255, 255, 255))
for off, key, ttl in ((0, (-233.7, 'canon'), 'BEFORE -233.7'), (W+10, (-233.3, 'draft'), 'DRAFT -233.3')):
    sub = Image.new('RGB', (W, H), (232, 240, 248)); d = ImageDraw.Draw(sub)
    for n, g in d0[key]:
        for p in getattr(g, 'geoms', [g]):
            if p.geom_type == 'Polygon': d.polygon([xy(q) for q in p.exterior.coords], fill=col.get(n, (215, 215, 205)), outline=(40, 40, 40))
    d.text((8, 6), ttl + ' (green Zhao, tan Qin, blue Qi)', fill='black', font=f); im.paste(sub, (off, 0))
im.resize((im.width//2, im.height//2)).save(MP + '/exports/zhao233_after.png')
