"""Who holds the Adriatic islands at -235.5 (PAR entries containing a point on each island), tiles 130/012 and 135/012."""
import sys
sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper")
import export_polity_polygons as X
X.DATA_DIR = r"C:\My stuff\mapper"
from shapely.geometry import Point
Y = -235.5
ISL = [("Krk", 14.57, 45.05), ("Cres", 14.40, 44.90), ("Losinj", 14.45, 44.56), ("Rab", 14.77, 44.76), ("Pag", 15.02, 44.47), ("Dugi Otok", 15.07, 43.99), ("Ugljan", 15.15, 44.07), ("Pasman", 15.38, 43.95),
       ("Kornat", 15.33, 43.81), ("Solta", 16.30, 43.38), ("Brac", 16.65, 43.32), ("Hvar (Pharos)", 16.65, 43.15), ("Hvar town", 16.45, 43.17), ("Vis (Issa)", 16.15, 43.05), ("Korcula", 16.90, 42.94), ("Lastovo", 16.88, 42.75), ("Mljet", 17.55, 42.74), ("Peljesac", 17.40, 42.92)]
tiles = {k: X.load_tile(*k) for k in (("130", "012"), ("135", "012"))}
polys = {}
for k, T in tiles.items():
    L = []
    for e in T["par_entries"]:
        if not e["polyRefs"] or e["areaType"] == 0: continue
        d = [r for r in e["dateRanges"] if r["from"] <= Y <= r["to"]]
        if not d or X.is_transient(e["polyRefs"], T["pol_by_index"]): continue
        try:
            ring, _ = X.build_combined_ring(e["polyRefs"], T["cst_by_index"], T["pol_by_index"]); P = X.ring_to_polygon(ring, [0]).buffer(0)
        except Exception: continue
        L.append((e, d[-1], P))
    polys[k] = L
for nm, x, y in ISL:
    hits = []
    for k, L in polys.items():
        for e, d, P in L:
            if P.contains(Point(x, y)): hits.append("%s/%s #%d %s (col %d, %s..%s, area %.3f, refs %s)" % (k[0], k[1], e["entryIndex"], d["name"], d["colorIndex"], d["from"], d["to"], P.area, e["polyRefs"][:3]))
    print("%-14s %s" % (nm, " || ".join(hits) or "-- no area here"))
