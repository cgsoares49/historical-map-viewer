r"""-234 Demetrius II invades Boeotia: three transients in tile 125/020 (land army Larissa->Demetrias, naval Demetrias->Chalcis, land army Chalcis->Thebes over the Euripus bridge).
Writes rings to pickle (TMPD) + preview png. Never writes C:\My stuff\mapper."""
import sys, math, heapq, pickle, os
sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper")
import export_polity_polygons as X
X.DATA_DIR = r"C:\My stuff\mapper"
import shapely, numpy as np
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
LAT0 = 39.0; KX = 111.32 * math.cos(math.radians(LAT0)); KY = 110.57
fw = lambda p: ((p[0] - 22.0) * KX, (p[1] - 38.1) * KY); bw = lambda p: (p[0] / KX + 22.0, p[1] / KY + 38.1)
km = math.dist; TMP = os.environ["TMPD"]
BB = (21.9, 38.05, 24.3, 39.85)
T = X.load_tile("125", "020"); land = []
for e in T["par_entries"]:
    if e["areaType"] != 1 or not e["polyRefs"]: continue
    if X.is_transient(e["polyRefs"], T["pol_by_index"]): continue
    if not any((d["name"] == "UNKNOWN" and d["from"] <= -9000) or (d["from"] <= -234.5 <= d["to"]) for d in e["dateRanges"]): continue
    try:
        ring, has = X.build_combined_ring(e["polyRefs"], T["cst_by_index"], T["pol_by_index"])
        if not has or len(ring) < 4: continue
        P = X.ring_to_polygon(ring, [0]).buffer(0)
    except Exception: continue
    b = P.bounds
    if b[2] < BB[0] or b[0] > BB[2] or b[3] < BB[1] or b[1] > BB[3]: continue
    for g in (P.geoms if hasattr(P, "geoms") else [P]): land.append(Polygon([fw(q) for q in g.exterior.coords]).buffer(0))
LAND = unary_union(land); print("land polys", len(land), "valid", LAND.is_valid)
LARISSA = (22.4194, 39.6390)   # from memory; cities list entry 'Pherae/Yeni-sehir' (22.4210,39.6349) is Larissa's site
DEMET = (22.924029, 39.343481)  # cities list: Demetrias (Magnesia)
CHALCIS = (23.621937, 38.457139)  # cities list
THEBES = (23.327577, 38.319156)   # cities list
# the mask closes the Oreos channel (Pagasetic mouth -> Euboean Gulf); carve a 5 km sea corridor for the FLEET route only
CHAN = LineString([fw(p) for p in [(22.99, 39.20), (23.08, 39.07), (23.15, 39.00), (23.07, 38.92), (22.97, 38.84)]]).buffer(2.5)
LANDN = LAND.difference(CHAN)
BRIDGE = LineString([fw((23.575, 38.4445)), fw((23.635, 38.4600))]).buffer(1.3)   # Euripus bridge corridor
x0, y0 = fw((BB[0], BB[1])); x1, y1 = fw((BB[2], BB[3])); CELL = 1.0
nx = int((x1 - x0) / CELL) + 1; ny = int((y1 - y0) / CELL) + 1
XX, YY = np.meshgrid(x0 + np.arange(nx) * CELL, y0 + np.arange(ny) * CELL)
def grid(poly): return shapely.contains_xy(poly, XX.ravel(), YY.ravel()).reshape(ny, nx)
cell = lambda p: (int(round((fw(p)[0] - x0) / CELL)), int(round((fw(p)[1] - y0) / CELL)))
def route(A, B, blk):
    def free(p):
        c = cell(p)
        for r in range(0, 40):
            for dx in range(-r, r + 1):
                for dy in range(-r, r + 1):
                    v = (c[0] + dx, c[1] + dy)
                    if 0 <= v[0] < nx and 0 <= v[1] < ny and not blk[v[1], v[0]]: return v
    s = free(A); g0 = free(B)
    comp = np.zeros_like(blk); stack = [s]; comp[s[1], s[0]] = True
    while stack:
        cx, cy = stack.pop()
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                vx, vy = cx + dx, cy + dy
                if 0 <= vx < nx and 0 <= vy < ny and not blk[vy, vx] and not comp[vy, vx]: comp[vy, vx] = True; stack.append((vx, vy))
    if not comp[g0[1], g0[0]]:
        ys, xs = np.nonzero(comp); k = int(np.argmin((xs - g0[0]) ** 2 + (ys - g0[1]) ** 2)); g = (int(xs[k]), int(ys[k])); print("  goal not connected; using nearest reachable cell %.1f km away" % math.hypot(g[0] - g0[0], g[1] - g0[1]))
    else: g = g0
    q = [(0, s)]; came = {}; cost = {s: 0}
    nb = [(1, 0, 1), (-1, 0, 1), (0, 1, 1), (0, -1, 1), (1, 1, 1.4142), (1, -1, 1.4142), (-1, 1, 1.4142), (-1, -1, 1.4142)]
    while q:
        _, u = heapq.heappop(q)
        if u == g: break
        for dx, dy, w in nb:
            v = (u[0] + dx, u[1] + dy)
            if not (0 <= v[0] < nx and 0 <= v[1] < ny) or blk[v[1], v[0]]: continue
            c = cost[u] + w
            if c < cost.get(v, 1e18): cost[v] = c; came[v] = u; heapq.heappush(q, (c + math.hypot(v[0] - g[0], v[1] - g[1]), v))
    path = [g]
    while path[-1] != s: path.append(came[path[-1]])
    return [fw(A)] + [(x0 + c[0] * CELL, y0 + c[1] * CELL) for c in path[::-1]] + [fw(B)]
def pull(pts, ok):
    out = [pts[0]]; i = 0
    while i < len(pts) - 1:
        j = len(pts) - 1
        while j > i + 1 and not ok(LineString([pts[i], pts[j]])): j -= 1
        out.append(pts[j]); i = j
    return out
def dens(w, step=0.5):
    o = [w[0]]
    for a, b in zip(w, w[1:]):
        n = max(1, int(km(a, b) / step))
        for k in range(1, n + 1): o.append((a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n))
    return o
def snake(A, B, naval, r0, head, tail, amp, wl, ph, clear):
    if naval:
        blk = grid(LANDN.buffer(clear)); near = (np.hypot(XX - fw(A)[0], YY - fw(A)[1]) < 12) | (np.hypot(XX - fw(B)[0], YY - fw(B)[1]) < 12)
        blk = np.where(near, grid(LANDN.buffer(0.8)), blk); ok = lambda ln: ln.distance(LANDN) > clear or False
        ok = lambda ln: min(ln.distance(LANDN), 99) > 0.8 and (ln.distance(LANDN) > clear or ln.distance(Point(fw(A))) < 12 or ln.distance(Point(fw(B))) < 12)
        pts = pull(route(A, B, blk), ok)
    else:
        passable = LAND.buffer(-clear); blk = ~grid(passable)
        corr = grid(BRIDGE.buffer(0.1)); blk = blk & ~corr
        for P_ in (A, B):
            blk = blk & ~(np.hypot(XX - fw(P_)[0], YY - fw(P_)[1]) < 7)
        route_pts = route(A, B, blk)
        okf = lambda ln: ln.within(passable.union(BRIDGE).union(Point(fw(A)).buffer(7)).union(Point(fw(B)).buffer(7)))
        pts = pull(route_pts, okf)
    pts = dens(pts); n = len(pts); cum = [0]
    for a, b in zip(pts, pts[1:]): cum.append(cum[-1] + km(a, b))
    L = cum[-1]; res = []
    for i, p in enumerate(pts):
        u = pts[max(i - 1, 0)]; v = pts[min(i + 1, n - 1)]; dx, dy = v[0] - u[0], v[1] - u[1]; d = math.hypot(dx, dy) or 1
        env = min(1, cum[i] / 12) * min(1, (L - cum[i]) / 12)
        off = amp * env * (math.sin(2 * math.pi * cum[i] / wl + ph) + 0.5 * math.sin(2 * math.pi * cum[i] / (wl * 0.37) + ph * 2.1)) / 1.5
        q = (p[0] - dy / d * off, p[1] + dx / d * off)
        if naval: ok_q = Point(q).distance(LANDN) >= clear * 0.9 or km(q, fw(A)) < 12 or km(q, fw(B)) < 12
        else: ok_q = passable.union(BRIDGE).contains(Point(q)) or km(q, fw(A)) < 7 or km(q, fw(B)) < 7
        res.append(q if ok_q else p)
    for _ in range(3): res = [res[0]] + [((res[i - 1][0] + 2 * res[i][0] + res[i + 1][0]) / 4, (res[i - 1][1] + 2 * res[i][1] + res[i + 1][1]) / 4) for i in range(1, n - 1)] + [res[-1]]
    res[0] = fw(A); res[-1] = fw(B); cum = [0]
    for a, b in zip(res, res[1:]): cum.append(cum[-1] + km(a, b))
    L = cum[-1]; r = []
    for i in range(n):
        s_ = cum[i] / L; rr = r0 + 0.12 * math.sin(2 * math.pi * 6 * s_ + ph)
        if not naval:   # keep the body on land
            rr = min(rr, max(1.3, Point(res[i]).distance(LAND.exterior if False else LAND.boundary) - 0.7)) if not BRIDGE.contains(Point(res[i])) else min(rr, 2.0)
        if cum[i] < 6: f = 1 - cum[i] / 6; rr = rr * (1 - f) + tail * f
        if L - cum[i] < 6: f = 1 - (L - cum[i]) / 6; rr = rr * (1 - f) + head * f
        r.append(max(1.3, rr))
    G = unary_union([Point(p).buffer(rr, resolution=10) for p, rr in zip(res, r)]); assert G.geom_type == "Polygon", G.geom_type
    ring = [bw(q) for q in LineString(list(G.exterior.coords)[:-1] + [G.exterior.coords[0]]).simplify(0.35).coords][:-1]
    ring = [(round(x, 4), round(y, 4)) for x, y in ring]; P = Polygon([fw(q) for q in ring])
    info = "centreline %.0f km (%.1f days at 16 km/day) area %.0f km2 mean width %.1f km valid %s over land %.1f km2 outside land %.1f km2" % (L, L / 16.09, P.area, 2 * P.area / P.length, P.is_valid, P.intersection(LAND).area, P.difference(LAND).area)
    return ring, [bw(p) for p in res], info
R = {}
R["a1"] = snake(LARISSA, DEMET, False, 4.7, 4.2, 1.4, 1.2, 40, 0.9, 2.2); print("a1 Larissa->Demetrias:", R["a1"][2])
R["nv"] = snake(DEMET, CHALCIS, True, 3.0, 2.8, 2.4, 0.8, 70, 0.8, 1.0); print("nv Demetrias->Chalcis:", R["nv"][2])
R["a2"] = snake(CHALCIS, THEBES, False, 4.7, 5.5, 1.4, 1.0, 40, 1.7, 2.2); print("a2 Chalcis->Thebes:  ", R["a2"][2])
pickle.dump(R, open(TMP + "/dm_rings.pkl", "wb"))
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
fig, ax = plt.subplots(figsize=(10, 11))
lg = LAND.intersection(box(*fw((22.0, 38.1)), *fw((24.2, 39.8))))
for gg in (lg.geoms if hasattr(lg, "geoms") else [lg]):
    xs, ys = zip(*[bw(q) for q in gg.exterior.coords]); ax.fill(xs, ys, color="#e3e3e3"); ax.plot(xs, ys, color="#888", lw=.5)
for k, c in (("a1", "#c0392b"), ("nv", "#2471a3"), ("a2", "#c0392b")):
    ring, ctr, _ = R[k]; ax.fill([q[0] for q in ring], [q[1] for q in ring], color=c, alpha=.5); ax.plot(*zip(*ctr), "k-", lw=.5)
for nm, p in (("Larissa", LARISSA), ("Demetrias", DEMET), ("Chalcis", CHALCIS), ("Thebes", THEBES)): ax.plot(*p, "ko", ms=4); ax.annotate(nm, p, fontsize=9)
ax.set_xlim(22.0, 24.0); ax.set_ylim(38.1, 39.8); ax.set_aspect(1 / math.cos(math.radians(39))); ax.set_title("Demetrius II to Boeotia: Larissa -> Demetrias (army), Demetrias -> Chalcis (fleet), Chalcis -> Thebes (army)")
fig.savefig(r"C:\My stuff\ClaudeTest\mapper\exports\demetrius_boeotia_234_preview.png", dpi=85, bbox_inches="tight")
