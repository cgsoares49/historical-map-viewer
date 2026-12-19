r"""Shared layers for the -232 Rome/Sardinia/Corsica work: land polygons, existing shapes, helpers."""
import sys, os, math, pickle
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper")
import export_polity_polygons as X
X.DATA_DIR = r"C:\My stuff\mapper"
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
EXP = r"C:\My stuff\ClaudeTest\mapper\exports"
KX, KY = 111.32 * math.cos(math.radians(41.0)), 110.57
fw = lambda p: (p[0] * KX, p[1] * KY); bw = lambda p: (round(p[0] / KX, 4), round(p[1] / KY, 4))
TL = {k: X.load_tile(*k) for k in (("125", "005"), ("130", "006"), ("130", "012"))}
def entry_poly(tile, idx):
    T = TL[tile]; e = next(e for e in T["par_entries"] if e["entryIndex"] == idx)
    ring, _ = X.build_combined_ring(e["polyRefs"], T["cst_by_index"], T["pol_by_index"]); return X.ring_to_polygon(ring, [0]).buffer(0)
def land_polys():
    """all coast rings of the three tiles (lon/lat), as polygons"""
    out = []
    for T in TL.values():
        for c in T["cst_by_index"].values():
            if len(c["points"]) > 2:
                p = Polygon(c["points"]).buffer(0)
                if not p.is_empty: out.append(p)
    return unary_union(out)
def pol_ring(tile, idx): return TL[tile]["pol_by_index"][idx]["points"]
EXPORT_NOTE = "weights: km via fw()"

def land_at(year=-232.5):
    """union of every non-transient polygon active at `year` in the three tiles (includes UNKNOWN bases) = land mask"""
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
