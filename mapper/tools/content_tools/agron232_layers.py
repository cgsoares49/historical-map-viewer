r"""-232 Agron (K13170 Illyrian lembi raid on Elis/Messenia): shared layers. Reads canonical, never writes it."""
import sys, os, math, pickle
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper")
import export_polity_polygons as X
X.DATA_DIR = r"C:\My stuff\mapper"
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
EXP = r"C:\My stuff\ClaudeTest\mapper\exports"
TILES = (("130", "018"), ("125", "015"), ("125", "020"), ("130", "012"), ("125", "025"))
TL = {k: X.load_tile(*k) for k in TILES}
def land_polys():
    out = []
    for T in TL.values():
        for c in T["cst_by_index"].values():
            if len(c["points"]) > 2:
                p = Polygon(c["points"]).buffer(0)
                if not p.is_empty: out.append(p)
    return unary_union(out)
def land_at(year=-232.5):
    """union of every non-transient polygon active at `year` in the tiles = land mask (UNKNOWN bases included)"""
    out = []
    for T in TL.values():
        for e in T["par_entries"]:
            if e["areaType"] not in (1, 2) or e["dotPoint"] or not e["polyRefs"]: continue
            dr = X.match_date(e["dateRanges"], year)
            if not dr or X.is_transient(e["polyRefs"], T["pol_by_index"]): continue
            try:
                ring, _ = X.build_combined_ring(e["polyRefs"], T["cst_by_index"], T["pol_by_index"]); g = X.ring_to_polygon(ring, [0])
            except Exception: continue
            if g is not None and not g.is_empty: out.append(g.buffer(0))
    return unary_union(out)
