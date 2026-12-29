# new Dardanian edges routed along high ground (look only: PNG + pkl)
exec(open("agron232_layers.py", encoding="utf-8").read().split("def land_polys")[0])
import heapq, math, pickle, numpy as np, shapely
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from shapely.geometry import Polygon, LineString
M_ = r"C:\My stuff\mapper"; EXP = r"C:\My stuff\ClaudeTest\mapper\exports"
def contours():
    L = [l.strip() for l in open(M_ + r"\terrain\130\CTR018.PRN", encoding="latin-1") if l.strip()]
    i, out = 1, []
    for _ in range(int(L[0])):
        i += 1; el = float(L[i]); i += 1; n = int(float(L[i])); i += 1; pts = []; got = 0
        while got < n:
            t = L[i].replace(",", " ").split(); i += 1; rep = 1
            if t[0].startswith("["): rep = int(t[0][2:-1]); t = t[1:]
            pts += [(float(t[0]), float(t[1]))] * rep; got += rep
        if len(pts) > 2: out.append((el, pts))
    return out
W_, E_, S_, N_, C_ = 20.9, 23.5, 41.0, 42.3, 0.005
nx, ny = int((E_ - W_) / C_) + 1, int((N_ - S_) / C_) + 1
XX, YY = np.meshgrid(W_ + np.arange(nx) * C_, S_ + np.arange(ny) * C_); Z = np.zeros(XX.size); used = 0
for el, pts in sorted(contours(), key=lambda t: t[0]):
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    if max(xs) < W_ or min(xs) > E_ or max(ys) < S_ or min(ys) > N_: continue
    P = Polygon(pts).buffer(0); shapely.prepare(P); Z[shapely.contains_xy(P, XX.ravel(), YY.ravel())] = el; used += 1
Z = Z.reshape(ny, nx)
for _ in range(3): Z = (Z + np.roll(Z, 1, 0) + np.roll(Z, -1, 0) + np.roll(Z, 1, 1) + np.roll(Z, -1, 1)) / 5
print("contours", used, "elev", Z.min(), Z.max())
top = np.percentile(Z, 98); HI = 1 + 8 * (np.clip(top - Z, 0, None) / max(top - np.percentile(Z, 5), 1)) ** 1.5
KX, KY = 111.32 * math.cos(math.radians(41.6)), 110.9
def terrain_route(guide, scale=9.0, seed=229):
    gk = LineString([(x * KX, y * KY) for x, y in guide])
    dist = shapely.distance(gk, shapely.points((XX * KX).ravel(), (YY * KY).ravel())).reshape(ny, nx)
    COST = HI * (1 + (dist / scale) ** 2)
    cell = lambda p: (int(round((p[0] - W_) / C_)), int(round((p[1] - S_) / C_)))
    def route(a, b):
        s, g = cell(a), cell(b); q = [(0, s)]; best = {s: 0}; came = {}
        while q:
            d, u = heapq.heappop(q)
            if u == g: break
            if d > best[u]: continue
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    v = (u[0] + dx, u[1] + dy)
                    if v == u or not (0 <= v[0] < nx and 0 <= v[1] < ny): continue
                    c = d + math.hypot(dx * 0.75, dy) * (COST[v[1], v[0]] + COST[u[1], u[0]]) / 2
                    if c < best.get(v, 1e18): best[v] = c; came[v] = u; heapq.heappush(q, (c, v))
        path = [g]
        while path[-1] != s: path.append(came[path[-1]])
        return [(W_ + p[0] * C_, S_ + p[1] * C_) for p in path[::-1]]
    full = route(guide[0], guide[-1]); full[0], full[-1] = guide[0], guide[-1]
    km = LineString([(x * KX, y * KY) for x, y in full]).simplify(0.6); n = max(2, int(round(km.length / 2.5))); rng = np.random.default_rng(seed); vs = []
    for k in range(n + 1):
        d = km.length * k / n; p = km.interpolate(d); a_, b_ = km.interpolate(max(d - 0.8, 0)), km.interpolate(min(d + 0.8, km.length))
        dx, dy = b_.x - a_.x, b_.y - a_.y; h = math.hypot(dx, dy) or 1
        off = 0 if k in (0, n) else rng.uniform(-0.75, 0.75)
        vs.append((round((p.x - dy / h * off) / KX, 4), round((p.y + dx / h * off) / KY, 4)))
    vs[0], vs[-1] = guide[0], guide[-1]; assert LineString(vs).is_simple
    return vs
MEET, J, DK, P, WEND, CS, CE = (23.0725, 41.9928), (22.69, 41.58), (22.24, 41.41), (21.8464, 41.4458), (21.25, 41.48), (22.2072, 41.1678), (22.6208, 41.2109)
LN = {"M": terrain_route([MEET, (22.96, 41.82), (22.9, 41.68), J], seed=1), "D": terrain_route([J, (22.45, 41.5), DK], seed=2)[:-1] + terrain_route([DK, (22.05, 41.45), P], seed=3),
      "Pw": terrain_route([P, (21.55, 41.48), WEND], seed=4), "Cw": terrain_route([P, (22.0, 41.25), CS], seed=5), "Ce": terrain_route([J, (22.68, 41.38), CE], seed=6)}
pickle.dump(LN, open("horn_lines.pkl", "wb"))
T = TL[("130", "018")]
def area(i):
    e = next(e for e in T["par_entries"] if e["entryIndex"] == i)
    r, _ = X.build_combined_ring(e["polyRefs"], T["cst_by_index"], T["pol_by_index"]); return X.ring_to_polygon(r, [0]).buffer(0)
G = {i: area(i) for i in (246, 248, 249, 247, 335, 336, 337, 338)}
mask_b = Polygon(LN["M"] + LN["D"][1:] + LN["Pw"][1:] + [(20.8, 41.53), (20.8, 42.8), (23.0725, 42.8)]).buffer(0)
mask_c = Polygon(LN["D"] + LN["Cw"][1:] + [(22.2072, 41.0), (22.6208, 41.0)] + LN["Ce"][::-1][:-1]).buffer(0)
from shapely.ops import unary_union
mac = unary_union([G[i].buffer(2e-4) for i in (247, 248, 336, 337, 338)]).buffer(-2e-4)
B, C = mac.intersection(mask_b), mac.intersection(mask_c).difference(mask_b)
MAC = mac.difference(unary_union([B, C]))
fig, ax = plt.subplots(figsize=(13, 9.5))
from matplotlib.colors import LightSource
ax.imshow(LightSource(315, 45).hillshade(Z, vert_exag=4, dx=410, dy=555), origin="lower", extent=(W_, E_, S_, N_), cmap="gray", aspect=1.34)
def put(g, c, a, lw=0, ec="k"):
    for q in getattr(g, "geoms", [g]):
        if q.geom_type != "Polygon": continue
        x, y = zip(*q.exterior.coords); ax.fill(x, y, color=c, alpha=a, lw=0)
        if lw: ax.plot(x, y, color=ec, lw=lw)
put(MAC, "#e8e4a8", .45); put(G[335], "#34708f", .5, .6); put(B, "#34708f", .5); put(C, "#e08030", .5); put(G[246], "#d8c0d8", .55, .6); put(G[249], "#b8a080", .6, .6)
for k, l in LN.items(): ax.plot(*zip(*l), color="black", lw=1.8)
for a_, b_ in (((22.2924, 42.4766), (22.4, 42.1)), ((22.4, 42.1), (22.65, 41.62)), ((22.65, 41.62), (22.24, 41.41))): ax.plot(*zip(a_, b_), "r:", lw=1.3)
for n, q in {"meeting point": MEET, "Demir Kapu": DK, "Stobi": (21.97, 41.55), "Bylazora": (21.78, 41.75), "Scupi": (21.43, 42.0)}.items():
    ax.plot(*q, "ko", ms=4); ax.annotate(n, q, fontsize=9, color="black", xytext=(4, 4), textcoords="offset points")
for t, x, y in (("Dardania from -229.7", 22.0, 42.0), ("returns -229.3", 22.35, 41.28), ("Macedonia", 23.15, 41.5), ("Odrysia", 23.0, 42.2), ("Thrace", 23.3, 41.92)):
    ax.text(x, y, t, ha="center", fontsize=10, weight="bold")
ax.set_xlim(W_, E_); ax.set_ylim(S_, N_); ax.set_title("new borders routed on high ground (red dotted = old straight lines)")
plt.tight_layout(); plt.savefig(EXP + r"\dard279_terrain.png", dpi=110)
