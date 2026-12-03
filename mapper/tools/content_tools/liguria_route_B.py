r"""Liguria branch B (-237): Pisa -> Ligurian dot #44 (9.231, 44.6331) in tile 130/006.
Step 1 (this file, mode 'search'): reference centreline by A* on LAND.buffer(-CLR) and a reuse search over existing transients in
130/006 + 135/006 ranked by how much of the centreline they cover. Run: py liguria_route_B.py [CLR km]
Saves the route to $TMPD/ligB_route.pkl (job tmp)."""
import sys, os, math, heapq, pickle
sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper"); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import export_polity_polygons as X
X.DATA_DIR = r"C:\My stuff\mapper"
import numpy as np, shapely
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
from iwa_lib import parse_iwa
TMPD = os.environ.get("TMPD", os.path.join(os.environ.get("CLAUDE_JOB_DIR", "."), "tmp"))
CLR = float(sys.argv[1]) if len(sys.argv) > 1 else 6.5
LCLR = float(sys.argv[2]) if len(sys.argv) > 2 else 3.2     # lake clearance of the CENTRELINE: use body radius + margin so the snake swerves instead of pinching
LAT0 = 44.0; KX = 111.32 * math.cos(math.radians(LAT0)); KY = 110.57
fw = lambda p: ((p[0] - 8.0) * KX, (p[1] - 43.0) * KY); bw = lambda p: (p[0] / KX + 8.0, p[1] / KY + 43.0)
km = math.dist
PISA = (10.400106, 43.719417); DOT44 = (9.231, 44.6331); DOT42 = (10.1867, 44.4067)
BB = (8.2, 43.3, 11.3, 45.0)

def load_land():
    land = []
    for la, lo in (("130", "006"),):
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
    for rings in parse_iwa(r"C:\My stuff\mapper\inwaters\130\IWA006.PRN"):
        if len(rings[0]["pts"]) < 3: continue
        p = Polygon(rings[0]["pts"]).buffer(0); b = p.bounds
        if b[2] > BB[0] and b[0] < BB[2] and b[3] > BB[1] and b[1] < BB[3]: out.append(Polygon([fw(q) for q in p.exterior.coords]).buffer(0))
    return unary_union(out) if out else Polygon()

def astar_route(a, b, LAND, LAK, clr, cell=1.5, lake_clr=3.2):
    ok = LAND.buffer(-clr).difference(LAK.buffer(lake_clr)); shapely.prepare(ok)
    x0, y0 = fw((BB[0], BB[1])); x1, y1 = fw((BB[2], BB[3])); nx = int((x1 - x0) / cell) + 1; ny = int((y1 - y0) / cell) + 1
    XX, YY = np.meshgrid(x0 + np.arange(nx) * cell, y0 + np.arange(ny) * cell)
    free = shapely.contains_xy(ok, XX.ravel(), YY.ravel()).reshape(ny, nx)
    cl = lambda p: (int(round((fw(p)[0] - x0) / cell)), int(round((fw(p)[1] - y0) / cell)))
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
    if g not in came and s != g: raise SystemExit("no route at clearance %.1f" % clr)
    path = [g]
    while path[-1] != s: path.append(came[path[-1]])
    pts = [(x0 + c[0] * cell, y0 + c[1] * cell) for c in path[::-1]]; pts[0] = fw(a); pts[-1] = fw(b)
    out = [pts[0]]; i = 0
    shapely.prepare(ok)
    while i < len(pts) - 1:
        j = len(pts) - 1
        while j > i + 1 and not ok.buffer(0.01).contains(LineString([pts[i], pts[j]])): j -= 1
        out.append(pts[j]); i = j
    return out, ok

def dens(w, step=0.5):
    o = [w[0]]
    for a, b in zip(w, w[1:]):
        d = km(a, b); n = max(1, int(d / step))
        for k in range(1, n + 1): o.append((a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n))
    return o

def transients(la, lo):
    T = X.load_tile(la, lo); out = []
    for e in T["par_entries"]:
        if e["areaType"] != 1 or not e["polyRefs"]: continue
        if not X.is_transient(e["polyRefs"], T["pol_by_index"]): continue
        try:
            ring, has = X.build_combined_ring(e["polyRefs"], T["cst_by_index"], T["pol_by_index"]); P = X.ring_to_polygon(ring, [0]).buffer(0)
        except Exception: continue
        if P is None or P.is_empty: continue
        out.append((la, lo, e["entryIndex"], [(d["from"], d["to"], d["name"]) for d in e["dateRanges"]], e["polyRefs"], Polygon([fw(q) for q in max((P.geoms if hasattr(P, "geoms") else [P]), key=lambda g: g.area).exterior.coords]).buffer(0)))
    return out

if __name__ == "__main__":
    LAND = load_land(); LAK = load_lakes()
    print("land area %.0f km2, lakes %d" % (LAND.area, 0 if LAK.is_empty else len(getattr(LAK, 'geoms', [LAK]))))
    for nm, tgt in (("direct Pisa->#44", [PISA, DOT44]),):
        way, ok = astar_route(PISA, DOT44, LAND, LAK, CLR, lake_clr=LCLR)
        line = dens(way); L = sum(km(a, b) for a, b in zip(line, line[1:]))
        print("%s: centreline %.0f km (%.1f days at 16.09 km/d), %d vertices after string-pull, clearance %.1f km" % (nm, L, L / 16.09, len(way), CLR))
        pickle.dump({"way": way, "line": line}, open(TMPD + "/ligB_route.pkl", "wb"))
    cand = []
    for la, lo in (("130", "006"), ("135", "006")):
        cand += transients(la, lo)
    print("transient shapes scanned:", len(cand))
    LN = LineString(line); res = []
    for la, lo, idx, rngs, refs, P in cand:
        inside = LN.intersection(P.buffer(0.5)).length
        res.append((inside / LN.length, la, lo, idx, rngs[-1][2], rngs[-1][:2], P.area, P))
    res.sort(key=lambda r: -r[0])
    for r in res[:14]: print("  cover %4.0f%% | %s/%s PAR#%d | %s %s | area %.0f km2 | bbox %s" % (100 * r[0], r[1], r[2], r[3], r[4], r[5], r[6], tuple(round(v, 2) for v in (bw((r[7].bounds[0], r[7].bounds[1])) + bw((r[7].bounds[2], r[7].bounds[3]))))))
    pickle.dump([(r[0], r[1], r[2], r[3], r[4], r[5], r[7].wkt) for r in res], open(TMPD + "/ligB_cand.pkl", "wb"))
