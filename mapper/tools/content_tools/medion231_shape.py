r"""-231 Medeon relief: build the connector snake (junction off Acarnania -> landing point W of Medion).  Draft only; never writes canonical."""
import sys, math, heapq, pickle
HERE = r"C:\My stuff\ClaudeTest\mapper\tools\content_tools"; sys.path.insert(0, HERE); sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper")
import export_polity_polygons as X
from shapely.geometry import Polygon, Point, LineString, box
from shapely.ops import unary_union
from shapely.prepared import prep
X.DATA_DIR = r"C:\My stuff\mapper"
EXP = r"C:\My stuff\ClaudeTest\mapper\exports"
LAT0 = 38.7; KX = 111.32 * math.cos(math.radians(LAT0)); KY = 110.57
T15, T20 = X.load_tile("125", "015"), X.load_tile("125", "020")
land = unary_union([Polygon(c["points"]).buffer(0) for T in (T15, T20) for c in T["cst_by_index"].values() if len(c["points"]) > 2])
def ent(T, i):
    e = next(e for e in T["par_entries"] if e["entryIndex"] == i); ring, _ = X.build_combined_ring(e["polyRefs"], T["cst_by_index"], T["pol_by_index"]); return X.ring_to_polygon(ring, [0]).buffer(0)
g326 = ent(T15, 326)
if __name__ == "__main__":
    P = Polygon([(x * KX, y * KY) for x, y in g326.exterior.coords]); print("#326 area %.0f km2, perimeter %.0f km, mean width %.1f km" % (P.area, P.length, 2 * P.area / P.length))
    # raster A* over sea eroded by clearance
    CLR = 1.2 / KX            # naval snakes may touch coasts (user rule 2026-11-24)
    sea = box(19.7, 38.2, 21.2, 39.1).difference(land.buffer(CLR)); ps = prep(sea)
    step = 0.01; xs = [19.9 + i * step for i in range(int(1.0 / step) + 1)]; ys = [38.2 + j * step for j in range(int(0.8 / step) + 1)]
    ok = {(i, j) for i, x in enumerate(xs) for j, y in enumerate(ys) if ps.contains(Point(x, y))}
    S = (0, min(range(len(ys)), key=lambda j: abs(ys[j] - 38.65)))
    goal_xy = (20.85, 38.76)
    # flood fill from S to get the reachable set, then take the reachable cell nearest the target
    seen = {S}; st = [S]
    while st:
        u = st.pop()
        for di in (-1, 0, 1):
            for dj in (-1, 0, 1):
                v = (u[0] + di, u[1] + dj)
                if v in ok and v not in seen: seen.add(v); st.append(v)
    G = min(seen, key=lambda ij: (xs[ij[0]] - goal_xy[0]) ** 2 + (ys[ij[1]] - goal_xy[1]) ** 2)
    print("start ok", S in ok, "reachable cells", len(seen), "goal cell", round(xs[G[0]], 3), round(ys[G[1]], 3))
    pq = [(0, S)]; dist = {S: 0}; prev = {}
    while pq:
        d, u = heapq.heappop(pq)
        if u == G: break
        if d > dist[u]: continue
        for di in (-1, 0, 1):
            for dj in (-1, 0, 1):
                v = (u[0] + di, u[1] + dj)
                if (di or dj) and v in ok:
                    w = math.hypot(di * step * KX, dj * step * KY); nd = d + w
                    if nd < dist.get(v, 1e18): dist[v] = nd; prev[v] = u; heapq.heappush(pq, (nd, v))
    path = [G]
    while path[-1] != S: path.append(prev[path[-1]])
    path = [(xs[i], ys[j]) for i, j in path[::-1]]; print("A* path km %.0f, %d cells" % (dist[G], len(path)))
    pickle.dump(path, open(EXP + r"\medion231_path.pkl", "wb"))
    print([(round(x, 2), round(y, 2)) for x, y in path[::8]])
