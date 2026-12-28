import sys
sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper")
import export_polity_polygons as X
X.DATA_DIR = r"C:\My stuff\mapper"
M = X.DATA_DIR
CORC, EPI = (19.92, 39.62), (19.45, 41.32)
import math
def near(pts, p): return min(math.hypot((a-p[0])*85, (b-p[1])*111) for a, b in pts)
for band, lon in (("125","015"),("130","018"),("125","020")):
    P = X.parse_cst_pol_full(X.read_lines(M + r"\pols\%s\POL%s.PRN" % (band, lon)))
    E = X.parse_par_full(X.read_lines(M + r"\polareas\%s\PAR%s.ASC" % (band, lon)))
    for k, p in P.items():
        pts = [tuple(q) for q in p["points"]]
        if len(pts) < 5: continue
        c, e = near(pts, CORC), near(pts, EPI)
        lats = [q[1] for q in pts]
        use = [(en["entryIndex"], r["from"], r["to"], r["name"], r["colorIndex"]) for en in E if any(i == 1000 + k for i, _ in en["polyRefs"]) for r in en["dateRanges"]]
        naval = [u for u in use if "aval" in u[3]]
        if naval and (e < 25 or c < 25):
            print(band, lon, "POL", k, "pts", len(pts), "lat %.2f-%.2f" % (min(lats), max(lats)), "kmCorc %.0f kmEpi %.0f" % (c, e), naval)
