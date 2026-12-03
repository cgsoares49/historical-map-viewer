r"""Consular army ext (-237.5..-237.3, A 13098 rome0237_2): from Ligurian dot #44 (9.231, 44.6331) east into the SE Boii (Senone) block, head centred on END=(12.17, 44.25)
(user: 'just short of the Celt army'). Tiles 130/006 (W) + 130/012 (E), tile line lon 12.0.
Phase 'search' (default): A* centreline + coverage by existing transients (esp. rome0238_1a&b = PAR 130/006 #114 + 130/012 #862, Ariminum->Bononia).
Run: py rome237_ext.py [search]"""
import sys, os, math, heapq, pickle
sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper"); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import export_polity_polygons as X
X.DATA_DIR = r"C:\My stuff\mapper"
import numpy as np, shapely
from shapely.geometry import Polygon, LineString, Point, box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union, nearest_points
from iwa_lib import parse_iwa
HERE = os.path.dirname(os.path.abspath(__file__)); TMPD = os.environ.get("TMPD", os.path.join(os.environ.get("CLAUDE_JOB_DIR", "."), "tmp"))
LAT0 = 44.4; KX = 111.32 * math.cos(math.radians(LAT0)); KY = 110.57
fw = lambda p: ((p[0] - 9.0) * KX, (p[1] - 43.8) * KY); bw = lambda p: (p[0] / KX + 9.0, p[1] / KY + 43.8)
km = math.dist
DOT44 = (9.231, 44.6331); END = (12.17, 44.25); BONONIA = (11.3455, 44.4946); XB = fw((12.0, 44.0))[0]
BB = (8.9, 43.9, 12.6, 45.2)
R0, WOB, RTAIL, RHEAD = 5.0, 0.25, 4.7, 5.0
RNEED = R0 + 1.5 * WOB + 0.8; CLR = 6.5

def load_land():
    land = []
    for la, lo in (("130", "006"), ("130", "012"), ("135", "006"), ("135", "012")):
        T = X.load_tile(la, lo)
        for e in T["par_entries"]:
            if e["areaType"] != 1 or not e["polyRefs"]: continue
            if not any(d["name"] == "UNKNOWN" and d["from"] <= -9000 for d in e["dateRanges"]): continue
            try:
                ring, has = X.build_combined_ring(e["polyRefs"], T["cst_by_index"], T["pol_by_index"])
                if not has or len(ring) < 4: continue
                P = X.ring_to_polygon(ring, [0]).buffer(0)
            except Exception: continue
            b = P.bounds
            if b[2] < BB[0] or b[0] > BB[2] or b[3] < BB[1] or b[1] > BB[3]: continue
            for g in (P.geoms if hasattr(P, "geoms") else [P]): land.append(Polygon([fw(q) for q in g.exterior.coords]).buffer(0))
    return unary_union(land)
def load_lakes():
    out = []
    for la, f in (("130", "IWA006.PRN"), ("130", "IWA012.PRN"), ("135", "IWA006.PRN"), ("135", "IWA012.PRN")):
        try: G = parse_iwa(r"C:\My stuff\mapper\inwaters\%s\%s" % (la, f))
        except Exception: continue
        for rings in G:
            if len(rings[0]["pts"]) < 3: continue
            p = Polygon(rings[0]["pts"]).buffer(0); b = p.bounds
            if b[2] > BB[0] and b[0] < BB[2] and b[3] > BB[1] and b[1] < BB[3]: out.append(Polygon([fw(q) for q in p.exterior.coords]).buffer(0))
    return unary_union(out) if out else Polygon()
def astar(a, b, ok, cell=1.5):
    x0, y0 = fw((BB[0], BB[1])); x1, y1 = fw((BB[2], BB[3])); nx = int((x1 - x0) / cell) + 1; ny = int((y1 - y0) / cell) + 1
    XX, YY = np.meshgrid(x0 + np.arange(nx) * cell, y0 + np.arange(ny) * cell)
    free = shapely.contains_xy(ok, XX.ravel(), YY.ravel()).reshape(ny, nx)
    cl = lambda p: (int(round((p[0] - x0) / cell)), int(round((p[1] - y0) / cell)))
    s, g = cl(a), cl(b); free[s[1], s[0]] = True; free[g[1], g[0]] = True
    q = [(0, s)]; came = {}; cost = {s: 0}
    nb = [(1, 0, 1), (-1, 0, 1), (0, 1, 1), (0, -1, 1), (1, 1, 1.4142), (1, -1, 1.4142), (-1, 1, 1.4142), (-1, -1, 1.4142)]
    while q:
        _, u = heapq.heappop(q)
        if u == g: break
        for dx, dy, w in nb:
            v = (u[0] + dx, u[1] + dy)
            if not (0 <= v[0] < nx and 0 <= v[1] < ny) or not free[v[1], v[0]]: continue
            c = cost[u] + w
            if c < cost.get(v, 1e18): cost[v] = c; came[v] = u; heapq.heappush(q, (c + math.hypot(v[0] - g[0], v[1] - g[1]), v))
    if g not in came and s != g: raise SystemExit("no route")
    path = [g]
    while path[-1] != s: path.append(came[path[-1]])
    pts = [(x0 + c[0] * cell, y0 + c[1] * cell) for c in path[::-1]]; pts[0] = a; pts[-1] = b
    out = [pts[0]]; i = 0; okb = ok.buffer(0.01)
    while i < len(pts) - 1:
        j = len(pts) - 1
        while j > i + 1 and not okb.contains(LineString([pts[i], pts[j]])): j -= 1
        out.append(pts[j]); i = j
    return out
def dens(w, step=0.5):
    o = [w[0]]
    for a, b in zip(w, w[1:]):
        d = km(a, b); n = max(1, int(d / step))
        for k in range(1, n + 1): o.append((a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n))
    return o
def smooth(pts, k):
    for _ in range(k): pts = [pts[0]] + [((pts[i - 1][0] + 2 * pts[i][0] + pts[i + 1][0]) / 4, (pts[i - 1][1] + 2 * pts[i][1] + pts[i + 1][1]) / 4) for i in range(1, len(pts) - 1)] + [pts[-1]]
    return pts
def tile_poly(T, e):
    rg, h = X.build_combined_ring(e["polyRefs"], T["cst_by_index"], T["pol_by_index"]); g = X.ring_to_polygon(rg, [0]).buffer(0)
    return Polygon([fw(q) for q in max((g.geoms if hasattr(g, "geoms") else [g]), key=lambda z: z.area).exterior.coords]).buffer(0)

if __name__ == "__main__":
    LAND = load_land(); LAK = load_lakes(); SEA = LAND.boundary
    OBST = unary_union([SEA, LAK]) if not LAK.is_empty else SEA
    ok = LAND.buffer(-CLR).difference(LAK.buffer(RNEED)); shapely.prepare(ok)
    way = astar(fw(DOT44), fw(END), ok); line = dens(way); L = sum(km(a, b) for a, b in zip(line, line[1:]))
    print("A* dot #44 -> END: %.0f km (%.1f days at 16.09 km/d), %d vertices" % (L, L / 16.09, len(way)))
    print("route vertices:", [tuple(round(v, 3) for v in bw(p)) for p in way])
    LN = LineString(line)
    T6 = X.load_tile("130", "006"); T12 = X.load_tile("130", "012")
    cand = {}
    for T, tag in ((T6, "130/006"), (T12, "130/012")):
        for e in T["par_entries"]:
            if e["entryIndex"] in ((114, 115, 116, 119, 120) if tag == "130/006" else (862, 864, 430)): cand[(tag, e["entryIndex"])] = tile_poly(T, e)
    for k, P in cand.items(): print("  %s #%d: route covered %.0f%% (within poly+0.5 km), poly area %.0f km2" % (k[0], k[1], 100 * LN.intersection(P.buffer(0.5)).length / LN.length, P.area))
    # where does the A* line cross lon 12.0 vs the existing chord pair (12.0, 44.2037)-(12.0, 44.3258)?
    ix = LN.intersection(LineString([(XB, -1e4), (XB, 1e4)])); print("A* crosses lon 12.0 at lat", [round(bw((p.x, p.y))[1], 4) for p in (ix.geoms if hasattr(ix, "geoms") else [ix])], "| existing pair of rome0238_1a&b: 44.2037 - 44.3258")
    pickle.dump({"way": way, "line": line}, open(TMPD + "/ext_route.pkl", "wb"))
