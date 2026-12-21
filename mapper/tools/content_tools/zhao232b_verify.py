import sys, numpy as np
sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper"); sys.stdout.reconfigure(encoding='utf-8')
import export_polity_polygons as X
from shapely.geometry import Point
from PIL import Image, ImageDraw
M = r"C:\My stuff\mapper"; EXP = r"C:\My stuff\ClaudeTest\mapper\exports"; X.DATA_DIR = M
pol = X.parse_cst_pol_full(X.read_lines(EXP + r"\POL110_125_zhao232b_draft.PRN")); par = X.parse_par_full(X.read_lines(EXP + r"\PAR110_125_zhao232b_draft.ASC"))
order = [e["entryIndex"] for e in par]; print("entries", len(order), "header ok:", len(order) == 463, "| last physical:", order[-3:], "| positions 462,463:", order.index(462)+1, order.index(463)+1)
polys = {}
for e in par:
    try: ring, _ = X.build_combined_ring(e["polyRefs"], {}, pol); polys[e["entryIndex"]] = X.ring_to_polygon(ring, [0]).buffer(0)
    except Exception: pass
km = lambda g: g.area * 111.32 * 110.57 * np.cos(np.radians(37))
for yr in (-232.4, -231.6, -232.6, -231.4):
    # legacy painter: file order, last active entry covering the probe wins
    res = []
    for pt in (Point(112.9, 37.95), Point(113.1, 37.9), Point(114.55, 36.12)):
        last = None
        for e in par:
            if e["areaType"] < 1 or e["entryIndex"] not in polys: continue
            d = X.match_date(e["dateRanges"], yr)
            if d and polys[e["entryIndex"]].contains(pt): last = (e["entryIndex"], d["name"][:14])
        res.append(last)
    print("year %.1f painter winner at W1, W2, S:" % yr, res)
for i in (462, 463): print("#%d %.0f km2" % (i, km(polys[i])), pol[par[order.index(i)]["polyRefs"][0][0]-1000]["dateRanges"], len(pol[par[order.index(i)]["polyRefs"][0][0]-1000]["points"]), "pts")
# picture
lo0, la0, lo1, la1 = 112.0, 35.8, 114.9, 38.5; S = 160; k = np.cos(np.radians(37)); W = int((lo1-lo0)*S); H = int((la1-la0)*S/k)
im = Image.new("RGB", (W, H), (200, 220, 240)); d = ImageDraw.Draw(im, "RGBA"); xy = lambda p: ((p[0]-lo0)*S, (la1-p[1])*S/k)
cols = {"Qin": (200, 150, 110), "Zhao": (60, 170, 90)}
for e in par:
    if e["areaType"] < 1 or e["entryIndex"] not in polys: continue
    dd = X.match_date(e["dateRanges"], -232.4)
    if not dd: continue
    c = (20, 224, 193) if e["entryIndex"] in (462, 463) else cols.get(dd["name"].split(" - ")[0], (225, 225, 215))
    for q in (polys[e["entryIndex"]].geoms if hasattr(polys[e["entryIndex"]], "geoms") else [polys[e["entryIndex"]]]):
        if q.geom_type == "Polygon": d.polygon([xy(p) for p in q.exterior.coords], fill=c + (255,), outline=(90, 90, 90, 255))
im.save(EXP + r"\zhao232b_transients.png"); print(im.size)
