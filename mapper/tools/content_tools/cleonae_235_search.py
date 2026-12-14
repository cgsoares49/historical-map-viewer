"""Reuse search for -235 Cleonae: transient shapes in 125/020 covering Corinth->Cleonae and Argos->Cleonae; admins names."""
import sys, math
sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper"); sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper\tools\content_tools")
import export_polity_polygons as X
X.DATA_DIR = r"C:\My stuff\mapper"
import xlsx_shared as x
from shapely.geometry import Point, LineString, Polygon
K = 111.32 * math.cos(math.radians(37.8))
fw = lambda p: (p[0] * K, p[1] * 110.57)
COR, CLE, ARG = (22.88, 37.906), (22.745, 37.81), (22.722, 37.633)
BAT = (22.745, 37.80)
T = X.load_tile("125", "020"); S = []
for e in T["par_entries"]:
    if not e["polyRefs"] or e["areaType"] != 1 or not X.is_transient(e["polyRefs"], T["pol_by_index"]): continue
    try:
        r, _ = X.build_combined_ring(e["polyRefs"], T["cst_by_index"], T["pol_by_index"]); P = X.ring_to_polygon(r, [0]).buffer(0)
        S.append((e, Polygon([fw(q) for q in max(getattr(P, "geoms", [P]), key=lambda g: g.area).exterior.coords])))
    except Exception: pass
for nm, a in (("Corinth->Cleonae", COR), ("Argos->Cleonae", ARG)):
    L = LineString([fw(a), fw(BAT)]); print("==", nm, "straight %.0f km" % L.length)
    res = []
    for e, P in S:
        cov = L.intersection(P.buffer(1.5)).length / L.length
        if cov > 0.35: res.append((cov, P.area / 9.5, P.distance(Point(fw(a))), P.distance(Point(fw(BAT))), e))
    for cov, ln, da, db, e in sorted(res, key=lambda t: (-t[0], t[1]))[:8]:
        d = e["dateRanges"][0]
        print("   cover %3.0f%% length~%3.0f km, gap start %.1f end %.1f | #%d refs %s %s col %d %s (%d ranges)" % (100 * cov, ln, da, db, e["entryIndex"], e["polyRefs"], d["name"], d["colorIndex"], d["from"], len(e["dateRanges"])))
print("== admins")
for n, d in x.rows("ancient secondaries.xlsx", "admins"):
    b = d.get("B", "")
    if ("Argos" in b and ("Army" in b or "Antigonid" in b or "Kingdom" in b)) or "Aristippus" in b or "Aristomachus" in b or b.startswith("Antigonid Ally - "):
        print("  ", n, b, "| offset", d.get("C"), "|", d.get("E"))
