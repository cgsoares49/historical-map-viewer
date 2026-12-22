r"""PNG-only draft v3: Hann #491 keeps its N/NW/E borders; an organic many-vertex cut across the S/SW (Yangzhai stays Hann) gives ~8,000 km2 to Qin."""
import sys, os, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); MP = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, MP); sys.stdout.reconfigure(encoding="utf-8")
import export_polity_polygons as X
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from PIL import Image, ImageDraw, ImageFont
X.DATA_DIR = r"C:\My stuff\mapper"
T = X.load_tile("120", "110"); e = next(e for e in T["par_entries"] if e["entryIndex"] == 491)
r, _ = X.build_combined_ring(e["polyRefs"], T["cst_by_index"], T["pol_by_index"]); han = X.ring_to_polygon(r, [0]).buffer(0)
k = np.cos(np.radians(34)); area = lambda g: g.area * 111.32 * k * 110.57
BASE = [(112.55, 34.62), (112.85, 34.42), (113.05, 34.26), (113.22, 34.08), (113.42, 33.99), (113.62, 33.97), (113.80, 33.86), (113.98, 33.80), (114.30, 33.86)]
def chaikin(P, n=3):
    P = np.array(P)
    for _ in range(n): Q = np.empty((2 * len(P) - 2, 2)); Q[0::2] = 0.75 * P[:-1] + 0.25 * P[1:]; Q[1::2] = 0.25 * P[:-1] + 0.75 * P[1:]; P = np.vstack([P[0], Q, P[-1]])
    return P
def wobble(P, amp=0.02, seed=4):
    rng = np.random.default_rng(seed); P = np.array(P); ph = rng.uniform(0, 6.28, 3)
    s = np.linspace(0, 1, len(P)); d = sum(np.sin(s * f * 6.28 + p) / f for f, p in zip((3, 7, 13), ph)) * amp
    return P + np.c_[np.zeros(len(P)), d]
def parts(dy):
    L = wobble(chaikin([(x, y + dy) for x, y in BASE]))
    south = Polygon(list(map(tuple, L)) + [(L[-1][0], 31.0), (L[0][0], 31.0)]).buffer(0)       # everything south of the line
    q = han.intersection(south); q = max(q.geoms, key=lambda g: g.area) if isinstance(q, MultiPolygon) else q
    rem = han.difference(south); rem = max(rem.geoms, key=lambda g: g.area) if isinstance(rem, MultiPolygon) else rem
    return L, q, rem
yz = Point(113.47, 34.17); lo, hi = -0.5, 0.5     # largest dy (most Qin) that still keeps Yangzhai (+0.09 deg margin) inside Hann
for _ in range(30):
    mid = (lo + hi) / 2
    if parts(mid)[2].contains(yz.buffer(0.09)): lo = mid
    else: hi = mid
L, q, rem = parts(lo)
print("Hann %.0f | to Qin %.0f | Hann remains %.0f | cut-line vertices inside Hann ~%d | Yangzhai stays Hann: %s" % (area(han), area(q), area(rem), len([p for p in L if han.contains(Point(p))]), rem.contains(yz)))
lon0, lon1, lat0, lat1 = 111.3, 115.0, 33.0, 35.4; W = 1500; S = W / (lon1 - lon0); H = int((lat1 - lat0) * S / k)
xy = lambda p: ((p[0] - lon0) * S, (lat1 - p[1]) * S / k)
im = Image.new("RGB", (W, H), (232, 240, 248)); d = ImageDraw.Draw(im, "RGBA"); fs = ImageFont.truetype("arial.ttf", 16)
cols = {"Qin": (200, 150, 110), "Wei": (150, 90, 160), "Chu": (150, 40, 40)}
for la, los in (("120", ("105", "110", "115")), ("125", ("105", "110", "115"))):
    for lo_ in los:
        try: TT = X.load_tile(la, lo_)
        except Exception: continue
        for en in TT["par_entries"]:
            if en["areaType"] not in (1, 2) or en["dotPoint"] or not en["polyRefs"]: continue
            dr = X.match_date(en["dateRanges"], -231.4)
            if not dr or X.is_transient(en["polyRefs"], TT["pol_by_index"]) or dr["name"] == "UNKNOWN": continue
            root = dr["name"].split(" - ")[0].replace("Kingdom of ", "").replace("State of ", "")
            c = (170, 190, 215) if root == "Hann" else cols.get(root, (215, 215, 205))
            try: rr, _ = X.build_combined_ring(en["polyRefs"], TT["cst_by_index"], TT["pol_by_index"]); g = X.ring_to_polygon(rr, [0])
            except Exception: continue
            for p in getattr(g, "geoms", [g]): d.polygon([xy(q_) for q_ in p.exterior.coords], fill=c + (255,), outline=(60, 60, 60, 255))
d.polygon([xy(p) for p in q.exterior.coords], fill=(200, 150, 110, 255))
cl = [xy(p) for p in L if han.buffer(0.001).contains(Point(p))]
ln = LineString(L).intersection(han); segs = list(getattr(ln, "geoms", [ln]))
for sg in segs: d.line([xy(p) for p in sg.coords], fill=(220, 0, 0, 255), width=4)
for c, p in {"Luoyang": (112.45, 34.62), "Xinzheng": (113.72, 34.40), "Yangzhai": (113.47, 34.17), "Daliang": (114.35, 34.80)}.items():
    x, y = xy(p); d.ellipse([x - 4, y - 4, x + 4, y + 4], fill="black"); d.text((x + 8, y), c, fill="black", font=fs, anchor="lm")
d.text((10, 8), "PROPOSED Hann partition v3 (-231.3): Hann keeps N/NW/E borders; red cut line; Qin color = %d km2 to Qin; blue-gray = Hann remains (%d km2)" % (area(q), area(rem)), fill="black", font=fs)
for out in (MP + "/exports/histodome_qin231_han_cut_draft3.png", r"C:\My stuff\ClaudeTest\mapper\exports\histodome_qin231_han_cut_draft3.png"): im.save(out)
import json; json.dump({"line": [list(map(float, p)) for p in L], "south_extra": [[float(L[-1][0]), 31.0], [float(L[0][0]), 31.0]]}, open(os.path.join(HERE, "hann231_cutline.json"), "w"))
print("saved; line vertices inside Hann:", sum(len(sg.coords) for sg in segs))
