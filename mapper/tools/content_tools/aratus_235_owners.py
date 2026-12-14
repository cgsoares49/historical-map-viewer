"""Who holds the Argolid / Arcadia places of the -235 Aratus cell (PAR 125/020), before and after."""
import sys
sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper")
import export_polity_polygons as X
X.DATA_DIR = r"C:\My stuff\mapper"
from shapely.geometry import Point
T = X.load_tile("125", "020")
PL = [("Argos", 22.72, 37.63), ("Cleonae", 22.745, 37.81), ("Nemea", 22.71, 37.81), ("Mycenae", 22.756, 37.73), ("Megalopolis", 22.13, 37.40), ("Tegea", 22.42, 37.46), ("Mantinea", 22.39, 37.62), ("Orchomenus", 22.31, 37.72), ("Caphyae", 22.28, 37.76)]
P = []
for e in T["par_entries"]:
    if e["areaType"] == 0 or not e["polyRefs"] or X.is_transient(e["polyRefs"], T["pol_by_index"]): continue
    if not any(r["from"] <= -233 and r["to"] >= -237 for r in e["dateRanges"]): continue
    try:
        ring, _ = X.build_combined_ring(e["polyRefs"], T["cst_by_index"], T["pol_by_index"]); P.append((e, X.ring_to_polygon(ring, [0]).buffer(0)))
    except Exception: pass
for nm, x, y in PL:
    print(nm)
    for e, g in P:
        if g.contains(Point(x, y)):
            rs = [(r["from"], r["to"], r["name"], r["colorIndex"]) for r in e["dateRanges"] if r["from"] <= -231 and r["to"] >= -238 and r["name"] != "UNKNOWN"]
            if rs: print("    #%d refs %d area %.0f km2 %s" % (e["entryIndex"], len(e["polyRefs"]), g.area * 9800, rs))
