import sys
sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper")
import export_polity_polygons as X
X.DATA_DIR = r"C:\My stuff\mapper"
from shapely.geometry import Polygon, Point
from shapely.validation import explain_validity
M = X.DATA_DIR
P = X.parse_cst_pol_full(X.read_lines(M + r"\pols\130\POL018.PRN"))
E = X.parse_par_full(X.read_lines(M + r"\polareas\130\PAR018.ASC"))
print("POL count", len(P), "PAR count", len(E))
for e in E[-3:]: print(e["entryIndex"], e["polyRefs"], [(r["from"], r["to"], r["name"], r["colorIndex"]) for r in e["dateRanges"]])
for k in (377, 378, len(P)):
    r = [tuple(q) for q in P[k]["points"]]; g = Polygon(r)
    print("POL", k, len(r), P[k]["dateRanges"], explain_validity(g), [round(v, 3) for v in g.bounds])
