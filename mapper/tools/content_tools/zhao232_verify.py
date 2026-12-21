import sys, os, numpy as np
sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper"); sys.stdout.reconfigure(encoding='utf-8')
import export_polity_polygons as X
from shapely.ops import unary_union
from PIL import Image, ImageDraw
M = r"C:\My stuff\mapper"; EXP = r"C:\My stuff\ClaudeTest\mapper\exports"; X.DATA_DIR = M
km = lambda g: g.area * 111.32 * 110.57 * np.cos(np.radians(37))
T = X.load_tile("125", "110"); cst = T["cst_by_index"]
pol = X.parse_cst_pol_full(X.read_lines(EXP + r"\POL110_125_zhao232_draft.PRN")); par = {e["entryIndex"]: e for e in X.parse_par_full(X.read_lines(EXP + r"\PAR110_125_zhao232_draft.ASC"))}
G = {}
for i in (462, 463):
    e = par[i]; ring, _ = X.build_combined_ring(e["polyRefs"], cst, pol); G[i] = X.ring_to_polygon(ring, [0]).buffer(0)
    print("PAR #%d %s colour %d range %s: %.0f km2, transient POL range %s, %d pts" % (i, e["dateRanges"][0]["name"], e["dateRanges"][0]["colorIndex"], (e["dateRanges"][0]["from"], e["dateRanges"][0]["to"]), km(G[i]), pol[e["polyRefs"][0][0]-1000]["dateRanges"], len(pol[e["polyRefs"][0][0]-1000]["points"])))
P = {"Qin": [], "Zhao": [], "o": []}
for yr in (-232.6, -232.0, -231.4):
    P = {"Qin": [], "Zhao": [], "o": []}
    for e in T["par_entries"]:
        if e["areaType"] != 1 or e.get("dotPoint") or not e["polyRefs"]: continue
        d = X.match_date(e["dateRanges"], yr)
        if not d or X.is_transient(e["polyRefs"], T["pol_by_index"]): continue
        try: ring, _ = X.build_combined_ring(e["polyRefs"], cst, T["pol_by_index"]); g = X.ring_to_polygon(ring, [0]).buffer(0)
        except Exception: continue
        P[d["name"].split(" - ")[0] if d["name"].split(" - ")[0] in P else "o"].append(g)
    Z, Q = unary_union(P["Zhao"]), unary_union(P["Qin"])
    for i, g in G.items():
        act = X.match_date(par[i]["dateRanges"], yr)
        print("  year %.1f #%d active=%s | gap to Zhao %.2f km | overlap Zhao %.2f km2 | outside Qin %.2f km2" % (yr, i, bool(act), g.distance(Z)*111, km(g.intersection(Z)), km(g.difference(Q))))
# picture
lo0, la0, lo1, la1 = 111.8, 35.6, 114.9, 38.7; S = 150; k = np.cos(np.radians(37)); W = int((lo1-lo0)*S); H = int((la1-la0)*S/k)
im = Image.new("RGB", (W, H), (200, 220, 240)); d = ImageDraw.Draw(im, "RGBA"); xy = lambda p: ((p[0]-lo0)*S, (la1-p[1])*S/k)
cols = {"Qin": (200, 150, 110), "Zhao": (60, 170, 90), "o": (225, 225, 215)}
for r in ("o", "Qin", "Zhao"):
    for g in P[r]:
        for q in (g.geoms if hasattr(g, "geoms") else [g]):
            if q.geom_type == "Polygon": d.polygon([xy(p) for p in q.exterior.coords], fill=cols[r] + (255,), outline=(90, 90, 90, 255))
for g in G.values(): d.polygon([xy(p) for p in g.exterior.coords], fill=(20, 110, 50, 255), outline=(255, 255, 0, 255))
im.save(EXP + r"\zhao232_transients.png"); print(im.size)
