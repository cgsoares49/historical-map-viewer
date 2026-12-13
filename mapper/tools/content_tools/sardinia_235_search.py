"""Reuse search for -235 Sardinia: transient shapes (any date) that come near Caralis, plus the tile layout around Sardinia."""
import sys, glob, os, re, math
sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper")
import export_polity_polygons as X
X.DATA_DIR = r"C:\My stuff\mapper"
from shapely.geometry import Point
CAR = (9.11, 39.22)
for f in sorted(glob.glob(r"C:\My stuff\mapper\polareas\12*\PAR*.ASC") + glob.glob(r"C:\My stuff\mapper\polareas\130\PAR*.ASC")):
    la = os.path.basename(os.path.dirname(f)); m = re.fullmatch(r"PAR(\d{3})\.ASC", os.path.basename(f), re.I)
    if not m or la not in ("120", "125", "130"): continue
    lo = m.group(1)
    if lo not in ("000", "005", "006", "010", "012"): continue
    try: T = X.load_tile(la, lo)
    except Exception as ex: print("skip", la, lo, ex); continue
    xs = [p[0] for c in T["cst_by_index"].values() for p in c["points"]]; ys = [p[1] for c in T["cst_by_index"].values() for p in c["points"]]
    print("tile %s/%s coast lon %.1f..%.1f lat %.1f..%.1f" % (la, lo, min(xs), max(xs), min(ys), max(ys)) if xs else "tile %s/%s no coast" % (la, lo))
    for e in T["par_entries"]:
        if not e["polyRefs"] or not X.is_transient(e["polyRefs"], T["pol_by_index"]): continue
        try:
            ring, has = X.build_combined_ring(e["polyRefs"], T["cst_by_index"], T["pol_by_index"]); P = X.ring_to_polygon(ring, [0]).buffer(0)
        except Exception: continue
        if P.is_empty: continue
        d = P.distance(Point(CAR)) * 95
        if d < 40:
            b = P.bounds
            print("    #%d refs %s d=%.0fkm bbox %s | %s" % (e["entryIndex"], e["polyRefs"], d, tuple(round(v, 2) for v in b), "; ".join("%s %s..%s" % (r["name"], r["from"], r["to"]) for r in e["dateRanges"][:3])))
