r"""PNG-only draft v2: simple Han partition. Remaining Han = Han #491 ∩ (Han colour region of the Histodome 231 frame), coarsely simplified. Cut = Han - remaining."""
import sys, os, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); MP = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, MP); sys.path.insert(0, HERE); sys.stdout.reconfigure(encoding="utf-8")
import export_polity_polygons as X, histodome_new_register as R
from shapely.geometry import Point, MultiPolygon
from shapely.ops import unary_union
from PIL import Image, ImageDraw, ImageFont, ImageFilter
X.DATA_DIR = r"C:\My stuff\mapper"
J = os.environ["CLAUDE_JOB_DIR"] + r"\tmp"; At = np.load(J + r"\q231_At.npy"); A = At[:4].reshape(2, 2); t = At[4:]
m = np.load(os.path.join(HERE, "histodome_model.npy")); n, l0 = m[0], m[1]; Mm = m[2:].reshape(3, 2)
def inv(P):
    Xy = (P - Mm[2]) @ np.linalg.inv(Mm[:2]); r = np.hypot(Xy[:, 0], Xy[:, 1]); th = np.arctan2(Xy[:, 0], -Xy[:, 1])
    return np.c_[l0 + np.degrees(th / n), np.degrees(np.pi / 2 - 2 * np.arctan((r * n) ** (1 / n)))]
a = np.array(Image.open("C:/My stuff/HISTORY/downloaded maps/new Histodome pre_Qin China/231.png").convert("RGB"), int)
mk = np.abs(a - (108, 145, 194)).sum(2) < 45; mk[:, :780] = False; mk[:int(a.shape[0] * .05)] = False
box = np.zeros_like(mk); box[760:940, 1380:1640] = True; mk &= box
mk = np.array(Image.fromarray((mk * 255).astype("uint8")).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MinFilter(5))) > 0
ys, xs = np.where(mk); sel = np.arange(0, len(xs), 4); G = inv(np.c_[xs[sel], ys[sel]].astype(float) @ A.T + t)
print("Han-colour px in 231 frame:", int(mk.sum()), "| geo bbox", [round(v, 2) for v in (G[:, 0].min(), G[:, 1].min(), G[:, 0].max(), G[:, 1].max())])
reg = unary_union([Point(p).buffer(0.04) for p in G]).buffer(0.06).buffer(-0.06)
T = X.load_tile("120", "110"); e = next(e for e in T["par_entries"] if e["entryIndex"] == 491)
r, _ = X.build_combined_ring(e["polyRefs"], T["cst_by_index"], T["pol_by_index"]); han = X.ring_to_polygon(r, [0]).buffer(0)
lo_, hi_ = 0.0, 0.8
for _ in range(25):
    b_ = (lo_ + hi_) / 2; cand = han.intersection(reg.buffer(b_))
    if area(cand) if False else cand.area * 111.32 * np.cos(np.radians(34)) * 110.57 < 4200: lo_ = b_
    else: hi_ = b_
reg = reg.buffer(hi_); print("widened Histodome Han strip by %.2f deg to reach ~4,200 km2" % hi_)
rem = han.intersection(reg); rem = max(rem.geoms, key=lambda g: g.area) if isinstance(rem, MultiPolygon) else rem
rem = rem.buffer(0.05).buffer(-0.05).simplify(0.07); cut = han.difference(rem); cut = max(cut.geoms, key=lambda g: g.area) if isinstance(cut, MultiPolygon) else cut
k = np.cos(np.radians(34)); area = lambda g: g.area * 111.32 * k * 110.57
print("Han %.0f | remaining Han %.0f | cut to Qin %.0f km2 (cut %d pts)" % (area(han), area(rem), area(cut), len(cut.exterior.coords)))
lon0, lon1, lat0, lat1 = 111.3, 115.0, 33.0, 35.4; W = 1500; S = W / (lon1 - lon0); H = int((lat1 - lat0) * S / k)
xy = lambda p: ((p[0] - lon0) * S, (lat1 - p[1]) * S / k)
im = Image.new("RGB", (W, H), (232, 240, 248)); d = ImageDraw.Draw(im, "RGBA"); fs = ImageFont.truetype("arial.ttf", 16)
cols = {"Qin": (200, 150, 110), "Wei": (150, 90, 160), "Chu": (150, 40, 40)}
for la, los in (("120", ("105", "110", "115")), ("125", ("105", "110", "115"))):
    for lo in los:
        try: TT = X.load_tile(la, lo)
        except Exception: continue
        for en in TT["par_entries"]:
            if en["areaType"] not in (1, 2) or en["dotPoint"] or not en["polyRefs"]: continue
            dr = X.match_date(en["dateRanges"], -231.4)
            if not dr or X.is_transient(en["polyRefs"], TT["pol_by_index"]) or dr["name"] == "UNKNOWN": continue
            root = dr["name"].split(" - ")[0].replace("Kingdom of ", "").replace("State of ", "")
            c = (170, 190, 215) if root == "Hann" else cols.get(root, (215, 215, 205))
            try: rr, _ = X.build_combined_ring(en["polyRefs"], TT["cst_by_index"], TT["pol_by_index"]); g = X.ring_to_polygon(rr, [0])
            except Exception: continue
            for p in getattr(g, "geoms", [g]): d.polygon([xy(q) for q in p.exterior.coords], fill=c + (255,), outline=(60, 60, 60, 255))
d.polygon([xy(q) for q in han.exterior.coords], fill=(200, 150, 110, 255))
d.polygon([xy(q) for q in rem.exterior.coords], fill=(170, 190, 215, 255), outline=(220, 0, 0, 255), width=4)
for q in G[::6]: x, y = xy(q); d.rectangle([x - 1, y - 1, x + 1, y + 1], fill=(0, 60, 200, 110))
for c, p in {"Luoyang": (112.45, 34.62), "Xinzheng": (113.72, 34.40), "Yangzhai": (113.47, 34.17), "Daliang": (114.35, 34.80)}.items():
    x, y = xy(p); d.ellipse([x - 4, y - 4, x + 4, y + 4], fill="black"); d.text((x + 8, y), c, fill="black", font=fs, anchor="lm")
d.text((10, 8), "PROPOSED simple Han partition (-231.3): red = %d km2 goes to Qin; blue-gray = Han that remains (%d km2); blue dots = Han as drawn in Histodome 231" % (area(cut), area(rem)), fill="black", font=fs)
for out in (MP + "/exports/histodome_qin231_han_cut_draft2.png", r"C:\My stuff\ClaudeTest\mapper\exports\histodome_qin231_han_cut_draft2.png"): im.save(out)
print("saved")
