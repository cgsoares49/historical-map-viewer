# stretches of the Dardanian outline with no lit border line, per date (look only)
exec(open("agron232_layers.py", encoding="utf-8").read().split("def land_polys")[0])
import sys
from par_pol_range_edit import locate_pol
from shapely.geometry import LineString
from shapely.ops import unary_union, linemerge
M = r"C:\My stuff\mapper"; EXP = r"C:\My stuff\ClaudeTest\mapper\exports"
parf = sys.argv[1] if len(sys.argv) > 1 else M + r"\polareas\130\PAR018.ASC"; polf = sys.argv[2] if len(sys.argv) > 2 else M + r"\pols\130\POL018.PRN"
E = X.parse_par_full(X.read_lines(parf)); L = X.read_lines(polf); P = X.parse_cst_pol_full(L); LP = locate_pol([l.encode("latin-1") for l in L]); CST = TL[("130","018")]["cst_by_index"]
def lit(t): return [n for n, v in LP.items() if any(f > -9000 and f != -9998.0 and f < t and (to == -1 or t <= to) for f, to, _ in v["ranges"])]
for t in (-279.0, -229.5, -229.0):
    ar = []
    for e in E:
        d = [r for r in e["dateRanges"] if r["from"] < t and (r["to"] == -1 or t <= r["to"])]
        if d and d[0]["name"] == "Kingdom of Dardania":
            r, _ = X.build_combined_ring(e["polyRefs"], CST, P); ar.append(X.ring_to_polygon(r, [0]).buffer(0))
    U = unary_union([a.buffer(0.001) for a in ar]).buffer(-0.001)
    cover = unary_union([LineString(P[n]["points"]) for n in lit(t) if len(P[n]["points"]) > 1]).buffer(0.008)
    miss = U.boundary.difference(cover)
    parts = [g for g in getattr(miss, "geoms", [miss]) if g.length > 0.03]
    print("date", t, "unlit stretches", len(parts))
    for g in parts: print("   (%.3f,%.3f)->(%.3f,%.3f) length %.3f" % (*g.coords[0], *g.coords[-1], g.length))
