r"""Who owns given points at given years (non-transient areas, tiles 125/020 + 125/025 + 130/018). Read-only."""
import sys
sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper")
import export_polity_polygons as X
X.DATA_DIR = r"C:\My stuff\mapper"
from shapely.geometry import Point
PTS = {"Phoinike": (20.0588, 39.9134), "Ambracia(Arta)": (20.985, 39.16), "Amphilochian Argos": (21.1, 38.95), "Anactorium/N gulf": (20.76, 38.93), "Medeon": (21.125, 38.7825),
       "Lamia(Malis)": (22.43, 38.9), "Elateia(N Phocis)": (22.77, 38.64), "Dodona(Epirus)": (20.79, 39.55), "Thermon(Aetolia)": (21.67, 38.56), "Stratos": (21.3, 38.78), "Argos Amph": (21.15, 38.88)}
YEARS = (-243.0, -234.0, -232.6, -232.4, -231.2, -230.5)
cache = {}
def tile_for(pt): return ("125", "%03d" % (int(pt[0] // 5 * 5))) if pt[1] < 40.0 else ("130", "%03d" % (int(pt[0] // 6 * 6)))
for nm, pt in PTS.items():
    tl = tile_for(pt)
    if tl not in cache: cache[tl] = X.load_tile(*tl)
    T = cache[tl]; out = []
    for y in YEARS:
        hit = []
        for e in T["par_entries"]:
            if e["areaType"] not in (1, 2) or e["dotPoint"] or not e["polyRefs"]: continue
            dr = X.match_date(e["dateRanges"], y)
            if not dr or X.is_transient(e["polyRefs"], T["pol_by_index"]) or dr["name"] == "UNKNOWN": continue
            try:
                ring, _ = X.build_combined_ring(e["polyRefs"], T["cst_by_index"], T["pol_by_index"]); g = X.ring_to_polygon(ring, [0])
            except Exception: continue
            if g is not None and g.buffer(0).contains(Point(pt)): hit.append("#%d %s" % (e["entryIndex"], dr["name"]))
        out.append("%.1f: %s" % (y, hit or "-"))
    print("%s %s\n   %s" % (nm, tl, "\n   ".join(out)))
