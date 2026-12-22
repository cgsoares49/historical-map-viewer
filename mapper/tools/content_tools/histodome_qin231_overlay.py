r"""Overlay the Histodome 232->231 changed regions (comp 1 Zhao->Qin, comp 2 Han->Qin) on MAPPER polities at two dates. Read-only."""
import sys, os, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); MP = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, MP); sys.path.insert(0, HERE); sys.stdout.reconfigure(encoding="utf-8")
import export_polity_polygons as X
from PIL import Image, ImageDraw, ImageFont
X.DATA_DIR = r"C:\My stuff\mapper"
J = os.environ["CLAUDE_JOB_DIR"] + r"\tmp"; lab = np.load(J + r"\q231_lab.npy"); At = np.load(J + r"\q231_At.npy"); A = At[:4].reshape(2, 2); t = At[4:]
m = np.load(os.path.join(HERE, "histodome_model.npy")); n, l0 = m[0], m[1]; Mm = m[2:].reshape(3, 2)
def inv(P):
    Xy = (P - Mm[2]) @ np.linalg.inv(Mm[:2]); r = np.hypot(Xy[:, 0], Xy[:, 1]); th = np.arctan2(Xy[:, 0], -Xy[:, 1])
    return np.c_[l0 + np.degrees(th / n), np.degrees(np.pi / 2 - 2 * np.arctan((r * n) ** (1 / n)))]
def comp_geo(c, step=1):
    ys, xs = np.where(lab == c); ys, xs = ys * 2, xs * 2; sel = np.arange(0, len(xs), step); return inv(np.c_[xs[sel], ys[sel]].astype(float) @ A.T + t)
COMPS = {1: ((255, 0, 255, 150), "1 Zhao->Qin"), 2: ((255, 220, 0, 170), "2 Han->Qin")}
cols = {"Zhao": (60, 170, 90), "Qin": (200, 150, 110), "Yan": (170, 100, 170), "Qi": (80, 100, 210), "Wei": (150, 90, 160), "Han": (110, 140, 190), "Chu": (150, 40, 40)}
PLACES = {"Luoyang": (112.45, 34.62), "Xinzheng": (113.72, 34.40), "Yangzhai": (113.47, 34.17), "Nanyang": (112.53, 33.0), "Taiyuan": (112.55, 37.87), "Handan": (114.49, 36.61), "Daliang": (114.35, 34.80)}
f = ImageFont.truetype("arial.ttf", 22); fs = ImageFont.truetype("arial.ttf", 15)
def draw(year, box, W, title, path, show=(1, 2)):
    lon0, lon1, lat0, lat1 = box; S = W / (lon1 - lon0); k = np.cos(np.radians((lat0 + lat1) / 2)); H = int((lat1 - lat0) * S / k)
    xy = lambda p: ((p[0] - lon0) * S, (lat1 - p[1]) * S / k)
    im = Image.new("RGB", (W, H), (232, 240, 248)); d = ImageDraw.Draw(im, "RGBA"); names = {}
    for la, los in (("120", ("105", "110", "115")), ("125", ("105", "110", "115")), ("130", ("102", "108", "114"))):
        for lo in los:
            try: T = X.load_tile(la, lo)
            except Exception: continue
            for e in T["par_entries"]:
                if e["areaType"] not in (1, 2) or e["dotPoint"] or not e["polyRefs"]: continue
                dr = X.match_date(e["dateRanges"], year)
                if not dr: continue
                tr = X.is_transient(e["polyRefs"], T["pol_by_index"])
                root = dr["name"].split(" - ")[0].replace("Kingdom of ", "").replace("State of ", "")
                if tr and root != "Zhao": continue
                c = cols.get(root, (215, 215, 205)) if not tr else (20, 120, 50)
                try: ring, _ = X.build_combined_ring(e["polyRefs"], T["cst_by_index"], T["pol_by_index"]); g = X.ring_to_polygon(ring, [0])
                except Exception: continue
                for p in getattr(g, "geoms", [g]): d.polygon([xy(q) for q in p.exterior.coords], fill=c + (255,), outline=(60, 60, 60, 255))
    for ci in show:
        for lon, lat in comp_geo(ci, 2):
            x, y = xy((lon, lat))
            if 0 <= x < W and 0 <= y < H: d.rectangle([x - 1, y - 1, x + 1, y + 1], fill=COMPS[ci][0])
    for c, p in PLACES.items():
        if lon0 < p[0] < lon1 and lat0 < p[1] < lat1: x, y = xy(p); d.ellipse([x - 4, y - 4, x + 4, y + 4], fill="black"); d.text((x + 8, y), c, fill="black", font=fs, anchor="lm")
    d.text((10, 8), title, fill="black", font=f); im.save(path)
EXP = MP + "/exports/"
draw(-231.6, (109, 118, 32.5, 40), 1500, "MAPPER at -231.6 (Zhao incursion transient dark green) | magenta = Zhao->Qin (232->231), yellow = Han->Qin", EXP + "histodome_qin231_overlay_A.png")
draw(-231.4, (111, 115.5, 33.0, 35.0), 1500, "MAPPER at -231.4 (incursion over): yellow = Han->Qin 232->231 region", EXP + "histodome_qin231_overlay_B_han.png", show=(2,))
draw(-231.4, (111.3, 115.0, 36.9, 39.0), 1500, "MAPPER at -231.4 (incursion over): magenta = Zhao->Qin 232->231 region", EXP + "histodome_qin231_overlay_C_zhao.png", show=(1,))
print("ok")
