import sys, os, numpy as np, pickle
sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper\tools\content_tools"); sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper"); sys.stdout.reconfigure(encoding='utf-8')
import zhao232_geom as Z, histodome_new_register as R, export_polity_polygons as X
from PIL import Image
from shapely.ops import unary_union
from shapely.geometry import box
X.DATA_DIR = r"C:\My stuff\mapper"; YEAR = -232.4
km = lambda g: g.area * 111.32 * 110.57 * np.cos(np.radians(37))
T = X.load_tile("125", "110"); P = {"Qin": [], "Zhao": [], "other": []}
for e in T["par_entries"]:
    if e["areaType"] not in (1,) or e.get("dotPoint") or not e["polyRefs"]: continue
    d = X.match_date(e["dateRanges"], YEAR)
    if not d or X.is_transient(e["polyRefs"], T["pol_by_index"]): continue
    try: ring, _ = X.build_combined_ring(e["polyRefs"], T["cst_by_index"], T["pol_by_index"]); g = X.ring_to_polygon(ring, [0]).buffer(0)
    except Exception: continue
    root = d["name"].split(" - ")[0]; P[root if root in P else "other"].append(g)
U = {k: unary_union(v) if v else None for k, v in P.items()}
print("125/110 @-232.4: Qin %.0f km2, Zhao %.0f km2" % (km(U["Qin"]), km(U["Zhao"])))
gain = Z.opened(Z.mask('232', 3) & Z.mask('233', 0) & ~Z.mask('233', 3), 2); lab, nb = Z.label(gain)
out = {}
for i in range(1, nb+1):
    mk = lab == i
    if mk.sum() < 150: continue
    g = Z.to_poly(mk); out["W"] = g
    print("W wedge %.0f km2: in Qin %.0f | in Zhao %.0f | in neither %.0f" % (km(g), km(g.intersection(U["Qin"])), km(g.intersection(U["Zhao"])), km(g.difference(unary_union([U["Qin"], U["Zhao"]])))))
# S bump from the OLD frame
OLD = "C:/My stuff/HISTORY/downloaded maps/03C BC/China/histodome %s BC.png"
def omask(y, c):
    a = np.array(Image.open(OLD % y).convert('RGB'), int); k = np.abs(a - R.PAL['old'][c]).sum(2) < 50
    k = Z.opened(k, 1); k[:, :1100] = False; k[:150] = False; k[-150:] = False; return k
og = Z.opened(omask('232', 3) & omask('233', 0) & ~omask('233', 3), 2); lab, nb = Z.label(og)
from shapely.geometry import Polygon
for i in range(1, nb+1):
    mk = lab == i; ys, xs = np.nonzero(mk); cells = []; seen = set()
    for y, x in zip(ys, xs):
        k = (y//4, x//4)
        if k in seen: continue
        seen.add(k); y0, x0 = k[0]*4, k[1]*4; cells.append(Polygon(Z.inv(np.array([[x0, y0], [x0+4, y0], [x0+4, y0+4], [x0, y0+4]], float))))
    g = unary_union(cells).buffer(0.01).buffer(-0.01)
    if g.centroid.y < 37: out["S"] = g; print("S bump %.0f km2: in Qin %.0f | in Zhao %.0f | neither %.0f | gap to Zhao %.1f km" % (km(g), km(g.intersection(U["Qin"])), km(g.intersection(U["Zhao"])), km(g.difference(unary_union([U["Qin"], U["Zhao"]]))), g.distance(U["Zhao"])*111))
    else: out["W_old"] = g; print("old W wedge %.0f km2: in Qin %.0f | in Zhao %.0f" % (km(g), km(g.intersection(U["Qin"])), km(g.intersection(U["Zhao"]))))
pickle.dump({"W": out.get("W"), "W_old": out.get("W_old"), "S": out.get("S")}, open(os.path.join(os.environ.get("CLAUDE_JOB_DIR", "."), "tmp", "zhao232_blobs.pkl"), "wb"))
for nme in ("W", "S"):
    g = out.get(nme)
    if g is not None: print(nme, "gap to Zhao entry %.1f km, to Qin %.1f km" % (g.distance(U["Zhao"])*111, g.distance(U["Qin"])*111))
