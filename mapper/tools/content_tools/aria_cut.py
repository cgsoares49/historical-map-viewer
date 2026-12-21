r"""Aria carve: cut the Seleucid 'Drangiana and Areia' polygons (old + new generation) along POL 7 (120/060 + 120/065)."""
import sys, math, pickle
sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper"); sys.stdout.reconfigure(encoding='utf-8')
import export_polity_polygons as X
X.DATA_DIR = r"C:\My stuff\mapper"
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union, split
km = lambda g: g.area * 111.32 * 110.57 * math.cos(math.radians(33.5))
TL = {k: X.load_tile(*k) for k in (("120","060"), ("120","065"), ("125","055"), ("125","060"), ("125","065"), ("115","060"))}
def poly(tile, idx):
    T = TL[tile]; e = [x for x in T["par_entries"] if x["entryIndex"] == idx][0]
    r_, _ = X.build_combined_ring(e["polyRefs"], T["cst_by_index"], T["pol_by_index"]); return X.ring_to_polygon(r_, [0]).buffer(0)
OLD = [(("115","060"),53),(("120","060"),58),(("120","065"),62),(("125","055"),28),(("125","060"),34)]
NEW = [(("115","060"),53),(("120","060"),64),(("120","065"),66),(("125","060"),39),(("125","065"),55)]
P7w = [tuple(p) for p in TL[("120","060")]["pol_by_index"][7]["points"]]      # (60.483,32.203) -> (65.0,34.158)
P7e = [tuple(p) for p in TL[("120","065")]["pol_by_index"][7]["points"]]      # (66.718,34.475) -> (65.0,34.158)
print("POL7 120/060 ends", P7w[0], P7w[-1], "| 120/065 ends", P7e[0], P7e[-1])
line = P7w + list(reversed(P7e))[1:]                                           # west -> east chain
# west end vertex on POL25 (120/060)?  and east end vertex on POL28/27
p25 = [tuple(p) for p in TL[("120","060")]["pol_by_index"][25]["points"]]
print("POL25 has vertex at POL7 west end:", P7w[0] in p25, "| nearest POL25 vertex:", min(p25, key=lambda p: (p[0]-P7w[0][0])**2 + (p[1]-P7w[0][1])**2))
p28 = [tuple(p) for p in TL[("120","065")]["pol_by_index"][28]["points"]]; p27 = [tuple(p) for p in TL[("120","065")]["pol_by_index"][27]["points"]]
print("east end", P7e[0], "in POL28 last:", p28[-1] == P7e[0], "POL27 last:", p27[-1] == P7e[0])
# extend ends a little beyond so the splitter fully crosses
CONN = (60.3903, 32.1397)      # nearest vertex of POL25 (west boundary of the Seleucid polygon): proposed connector end
def ext(a, b, f=8.0): return (b[0] + (b[0]-a[0])*f, b[1] + (b[1]-a[1])*f)
cut = LineString([ext(CONN, P7w[0]) if False else (CONN[0] + (CONN[0]-P7w[0][0])*0.5, CONN[1] + (CONN[1]-P7w[0][1])*0.5), CONN] + line + [ext(line[-2], line[-1])])
out = {}
for nm, L in (("OLD", OLD), ("NEW", NEW)):
    U = unary_union([poly(t, i) for t, i in L]); parts = list(split(U, cut).geoms)
    north = [p for p in parts if p.representative_point().y > cut.interpolate(cut.project(p.representative_point())).y]
    south = [p for p in parts if p not in north]
    N = unary_union(north); S = unary_union(south)
    print("%s total %.0f | pieces %d | NORTH(Aria) %.0f km2 in %d part(s) bounds %s | SOUTH(Drang) %.0f km2 in %d part(s) bounds %s" % (nm, km(U), len(parts), km(N), len(north), [round(v,2) for v in N.bounds], km(S), len(south), [round(v,2) for v in S.bounds]))
    out[nm] = dict(U=U, N=N, S=S)
out["cut"] = cut; out["line"] = line
pickle.dump(out, open("aria_cut.pkl", "wb"))
