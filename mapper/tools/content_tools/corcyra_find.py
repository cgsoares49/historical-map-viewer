import sys
sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper")
import export_polity_polygons as X
X.DATA_DIR = r"C:\My stuff\mapper"
from shapely.geometry import Polygon
M = X.DATA_DIR
for lon in ("015", "020"):
    C = X.parse_cst_pol_full(X.read_lines(M + r"\coasts\125\CST%s.ASC" % lon)) if False else None
    import glob
    for e in X.parse_par_full(X.read_lines(M + r"\polareas\125\PAR%s.ASC" % lon)):
        hit = [r for r in e["dateRanges"] if "Corcyra" in r["name"] and r["from"] < -229.4 <= r["to"]]
        if hit: print(lon, "PAR", e["entryIndex"], "type", e.get("areaType"), "refs", len(e["polyRefs"]), e["polyRefs"][:5], [(r["from"], r["to"], r["name"], r["colorIndex"]) for r in e["dateRanges"] if r["to"] > -261 and r["from"] < -0.5])
