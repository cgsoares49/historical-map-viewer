"""Project the four regions of the Wikipedia Atintanians map onto lon/lat and overlay on MAPPER #134/#135 (130/018). PNG -> MAIN exports."""
import sys, os, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
from agron232_layers import *
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.path import Path
IMG = np.array(Image.open(r"C:\My stuff\HISTORY\downloaded maps\03C BC\Illyria\Atintanians_-_location_according_to_modern_historians.png").convert("RGB")).astype(int)
CP = {"Epidamnus": (140, 114, 19.4514, 41.3231), "Apollonia": (147, 375, 19.4733, 40.7189), "Orikos": (130, 551, 19.4317, 40.3361), "Butrint": (337, 805, 20.0214, 39.7456),
      "Phoenice": (346, 729, 20.0588, 39.9134), "Berat": (309, 380, 19.9522, 40.7058), "Lychnidus": (601, 198, 20.8010, 41.1172), "Heraclea L.": (793, 247, 21.3394, 41.0033),
      "Byllis": (233, 456, 19.7311, 40.5456), "Himare": (239, 648, 19.7436, 40.1013), "Zgerdhesh": (252, 43, 19.7858, 41.4975)}   # Gorice and Antigonea dropped (my coordinates unsure)
P = np.array([[v[0], v[1], 1] for v in CP.values()], float); LL = np.array([[v[2], v[3]] for v in CP.values()])
cx = np.linalg.lstsq(P, LL[:, 0], rcond=None)[0]; cy = np.linalg.lstsq(P, LL[:, 1], rcond=None)[0]
KX = 111.32 * math.cos(math.radians(40.4)); KY = 110.57
res = np.hypot((P @ cx - LL[:, 0]) * KX, (P @ cy - LL[:, 1]) * KY); print("fit residual median %.1f km max %.1f km" % (np.median(res), res.max()))
A = np.array([[cx[0], cx[1]], [cy[0], cy[1]]]); b = np.array([cx[2], cy[2]]); Ai = np.linalg.inv(A)
def px(lon, lat): v = Ai @ (np.array([lon, lat]) - b); return v
R, G, B = IMG[..., 0], IMG[..., 1], IMG[..., 2]
MASKS = {"Ceka (pink)": (R > 225) & (G > 135) & (G < 185) & (B > 155) & (B < 205) & (R - G > 60),
         "Hammond Epirote (salmon)": (R > 215) & (G > 70) & (G < 135) & (B < 135) & (abs(G - B) < 25),
         "Hammond Illyrian (red)": (R > 200) & (G < 75) & (B < 75)}
STR = Path([(168, 360), (215, 340), (255, 318), (272, 322), (290, 355), (305, 385), (318, 392), (350, 420), (362, 455), (372, 555), (330, 545), (300, 520), (262, 500), (215, 468), (190, 448), (168, 435)])
yy, xx = np.mgrid[0:IMG.shape[0], 0:IMG.shape[1]]
for k in MASKS: MASKS[k] = MASKS[k] & ~((xx > 548) & (yy > 430))   # drop the legend box
MASKS["Ceka/Cabanes/Papazoglou (striped; hand-traced)"] = STR.contains_points(np.c_[xx.ravel(), yy.ravel()]).reshape(xx.shape)
MASKS["Ceka (pink)"] &= ~MASKS["Ceka/Cabanes/Papazoglou (striped; hand-traced)"]
def region(mask):
    cells = []; st = 0.004
    for lon in np.arange(19.3, 21.6, st):
        for lat in np.arange(39.6, 42.0, st):
            x, y = px(lon + st / 2, lat + st / 2); xi, yi = int(round(x)), int(round(y))
            if 0 <= xi < mask.shape[1] and 0 <= yi < mask.shape[0] and mask[yi, xi]: cells.append(box(lon, lat, lon + st, lat + st))
    u = unary_union(cells).buffer(0.003).buffer(-0.003).simplify(0.004) if cells else None
    if u is None: return None
    parts = [g for g in getattr(u, "geoms", [u]) if g.area * KX * KY > 25]
    return unary_union(parts) if parts else None
T = TL[("130", "018")]
def ent(i):
    e = [x for x in T["par_entries"] if x["entryIndex"] == i][0]; r, _ = X.build_combined_ring(e["polyRefs"], T["cst_by_index"], T["pol_by_index"]); return X.ring_to_polygon(r, [0]).buffer(0)
E134, E135 = ent(134), ent(135)
COL = {"Ceka (pink)": "#ff55aa", "Hammond Epirote (salmon)": "#ff7a3d", "Hammond Illyrian (red)": "#d00000", "Ceka/Cabanes/Papazoglou (striped; hand-traced)": "#4a4a4a"}
fig, ax = plt.subplots(figsize=(12, 12)); out = {}
for g, col, lab in ((E134, "#e58aa6", "Epirus #134"), (E135, "#78d6b8", "Macedonia #135")):
    for gg in getattr(g, "geoms", [g]):
        xs, ys = zip(*gg.exterior.coords); ax.fill(xs, ys, color=col, alpha=.30); ax.plot(xs, ys, color=col, lw=1.2)
ar = lambda g: g.area * KX * KY
for nm, m in MASKS.items():
    g = region(m)
    if g is None or g.is_empty: print(nm, "EMPTY"); continue
    out[nm] = [list(map(list, gg.exterior.coords)) for gg in getattr(g, "geoms", [g])]
    print("%-48s %6.0f km2 | in #135 %5.0f | in #134 %5.0f" % (nm, ar(g), ar(g.intersection(E135)), ar(g.intersection(E134))))
    for gg in getattr(g, "geoms", [g]):
        xs, ys = zip(*gg.exterior.coords); ax.plot(xs, ys, color=COL[nm], lw=2.2, label=nm if gg is getattr(g, "geoms", [g])[0] else None); ax.fill(xs, ys, color=COL[nm], alpha=.12)
for nm, (xp, yp, lo, la) in CP.items(): ax.plot(lo, la, "ko", ms=3); ax.annotate(nm, (lo, la), fontsize=7, xytext=(3, 3), textcoords="offset points")
ax.plot(20.16, 40.01, "ko", ms=3); ax.annotate("Antigonea ~ (my coords)", (20.16, 40.01), fontsize=7, xytext=(3, 3), textcoords="offset points")
ax.legend(fontsize=8, loc="upper right"); ax.set_xlim(19.3, 21.3); ax.set_ylim(39.7, 41.1); ax.set_aspect(1 / math.cos(math.radians(40.4))); ax.grid(alpha=.25)
ax.set_title("Article map regions (Wikipedia 'Atintanians', affine fit median %.1f km) over MAPPER Epirus #134 / Macedonia #135" % np.median(res), fontsize=9)
p = r"C:\My stuff\ClaudeTest\mapper\exports\teuta230_artmap_overlay.png"; plt.savefig(p, dpi=70, bbox_inches="tight"); print(p)
json.dump(out, open("teuta230_artmap_regions.json", "w"))

# per-entry overlap at -250 (all non-transient entries, all loaded tiles)
ENT = []
for key, TT in TL.items():
    for e in TT["par_entries"]:
        if e["areaType"] not in (1, 2) or e["dotPoint"] or not e["polyRefs"]: continue
        dr = X.match_date(e["dateRanges"], -250.0)
        if not dr or dr["name"] == "UNKNOWN" or X.is_transient(e["polyRefs"], TT["pol_by_index"]): continue
        try: r_, _ = X.build_combined_ring(e["polyRefs"], TT["cst_by_index"], TT["pol_by_index"]); g_ = X.ring_to_polygon(r_, [0]).buffer(0)
        except Exception: continue
        ENT.append(("%s/%s #%d %s" % (key[0], key[1], e["entryIndex"], dr["name"]), g_))
for nm, rings in out.items():
    reg = unary_union([Polygon(r_) for r_ in rings]); tot = ar(reg); rows = []
    for en, g_ in ENT:
        a = ar(reg.intersection(g_))
        if a > 5: rows.append((a, en))
    rows.sort(reverse=True); print("\n" + nm, "%.0f km2 total; covered by:" % tot); [print("   %5.0f km2  %s" % r_) for r_ in rows[:7]]
