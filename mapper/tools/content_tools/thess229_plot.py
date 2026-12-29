# -229 candidate reuse shapes for the Dardanian / Thessaly / Arcadia transients (look only, writes one PNG)
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from agron232_layers import *
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
M = r"C:\My stuff\mapper"
cache = {}
def pts(tile, num):
    b, l = tile.split("/"); k = (b, "%03d" % int(l))
    if k not in cache: cache[k] = X.parse_cst_pol_full(X.read_lines(M + r"\pols\%s\POL%s.PRN" % k))
    return [tuple(q) for q in cache[k][num]["points"]]
BASE = []
for T in TL.values():
    for e in T["par_entries"]:
        if e["areaType"] not in (1, 2) or e["dotPoint"] or not e["polyRefs"] or X.is_transient(e["polyRefs"], T["pol_by_index"]): continue
        dr = X.match_date(e["dateRanges"], -229.9)
        if not dr: continue
        ring, _ = X.build_combined_ring(e["polyRefs"], T["cst_by_index"], T["pol_by_index"]); g = X.ring_to_polygon(ring, [0])
        if g is not None and not g.is_empty:
            d = dr[0] if isinstance(dr, (list, tuple)) else dr
            BASE.append((d["name"] if isinstance(d, dict) else str(d), g.buffer(0)))
def col(n):
    if "Thessaly" in n: return "#c9b3e8"
    if "Aetol" in n: return "#a8d8a0"
    if "Achae" in n: return "#f2c6a0"
    if "Macedon" in n: return "#e8e4a8"
    return "#e4e4dc"
def base(a, x0, x1, y0, y1, towns):
    for n, g in BASE:
        for p in getattr(g, "geoms", [g]):
            x, y = zip(*p.exterior.coords); a.fill(x, y, color=col(n)); a.plot(x, y, color="#777766", lw=.3)
    for k, (x, y) in towns.items():
        a.plot(x, y, "ko", ms=2); a.annotate(k, (x, y), fontsize=7)
    a.set_xlim(x0, x1); a.set_ylim(y0, y1); a.set_aspect(1.3)
N = {"Pella": (22.52, 40.76), "Stobi": (21.97, 41.55), "Demir Kapu": (22.24, 41.41), "Bylazora": (21.78, 41.78), "Scupi": (21.45, 42.0)}
TH = {"Lamia": (22.43, 38.9), "Pharsalus": (22.38, 39.29), "Larissa": (22.42, 39.64), "Trikka": (21.77, 39.55), "Th.Thebes": (22.8, 39.27), "Pella": (22.52, 40.76), "Demetrias": (22.92, 39.35)}
AR = {"Sparta": (22.43, 37.08), "Tegea": (22.42, 37.46), "Mantinea": (22.39, 37.62), "Orchomenus": (22.31, 37.73), "Caphyae": (22.26, 37.77), "Megalopolis": (22.13, 37.4), "Argos": (22.72, 37.63)}
P = [("Dardanians: celts0280_1", [("130/18", 326)], (20.8, 23.6, 40.2, 42.4, N)),
     ("Antigonus north: lysimakhos0284_1 (red) _2 (blue)", [("130/18", 323), ("130/18", 324)], (20.8, 23.6, 40.2, 42.4, N)),
     ("Aetolians: macedon0323_2 (run in reverse)", [("125/20", 765), ("125/20", 829)], (21.0, 23.6, 38.5, 41.0, TH)),
     ("Antigonus south: macedon0344", [("125/20", 792)], (21.0, 23.6, 38.5, 41.0, TH)),
     ("Sparta: sparta0472 (red) to Tegea", [("125/20", 260)], (21.6, 23.2, 36.8, 38.2, AR)),
     ("Sparta: pelop0370 to Mantinea", [("125/20", 674)], (21.6, 23.2, 36.8, 38.2, AR))]
fig, ax = plt.subplots(2, 3, figsize=(18, 11))
for a, (title, parts, view) in zip(ax.flat, P):
    base(a, *view)
    for i, (t, n) in enumerate(parts):
        q = pts(t, n); x, y = zip(*(q + [q[0]])); a.fill(x, y, color=["red", "blue"][i], alpha=.55)
    a.set_title(title, fontsize=10)
plt.tight_layout(); plt.savefig(EXP + r"\thess229_candidates.png", dpi=85)
print("ok", len(BASE))
