r"""-232.5 Hamilcar: smooth inland borders + exact joints for the two Carthage belts.  Writes hamilcar232_rings_terrain.pkl and a picture; no canonical writes."""
import sys, os, math, pickle
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
exec(open(HERE + r'\hamilcar232_belts.py', encoding='utf-8').read().split("BBs, AAs = BB.simplify")[0])     # reuse: T, k, unk, LAND, belts BB/AA (km), OLD, coast lines
from shapely.ops import linemerge
P12 = list(T['355']['pol_by_index'][12]['points']); P13 = list(T['355']['pol_by_index'][13]['points']); P21 = list(T['355']['pol_by_index'][21]['points'])
C7, C23, C17 = (list(T['355']['cst_by_index'][i]['points']) for i in (7, 23, 17)); C3 = list(T['000']['cst_by_index'][3]['points'])
# --- joints: existing vertices of POL13 / POL12 about one belt-depth from the coast joint
dkm = lambda a, b: math.hypot((a[0] - b[0]) * KXs, (a[1] - b[1]) * KYs)
i13 = min(range(len(P13)), key=lambda i: abs(dkm(P13[i], P13[0]) - 17.0)); J1 = P13[i13]
i12 = min(range(len(P12)), key=lambda i: abs(dkm(P12[i], P12[0]) - 15.0)); J2 = P12[i12]
print('J1 = POL13 vertex %d %s (%.1f km from coast joint) | J2 = POL12 vertex %d %s (%.1f km)' % (i13, J1, dkm(J1, P13[0]), i12, J2, dkm(J2, P12[0])))
def inland_curve(belt_km, coast, own_edges, a, b, tol=2.4):
    """inland arc of a belt polygon: exterior minus coast/neighbour edges, oriented a->b, simplified, ends forced to a and b (lon/lat)"""
    ext = belt_km.exterior; away = unary_union([k(coast).buffer(1.2), OLD.boundary.buffer(1.2)] + [k(LineString(e)).buffer(1.2) for e in own_edges])
    arcs = ext.difference(away); arcs = linemerge(arcs) if arcs.geom_type == 'MultiLineString' else arcs
    arc = max(getattr(arcs, 'geoms', [arcs]), key=lambda l: l.length); pts = list(arc.coords)
    ka, kb = k(Point(a)).coords[0], k(Point(b)).coords[0]
    if math.dist(pts[0], ka) + math.dist(pts[-1], kb) > math.dist(pts[0], kb) + math.dist(pts[-1], ka): pts = pts[::-1]
    sl = LineString([ka] + pts[1:-1] + [kb]).simplify(tol)
    return [unk_pt for unk_pt in [(round(x / KXs, 4), round(y / KYs, 4)) for x, y in sl.coords]]

import heapq, numpy as np, shapely
M_ = r"C:\My stuff\mapper"
def contours(tile):
    L = [l.strip() for l in open(M_ + r"\terrain\125\CTR%s.PRN" % tile, encoding="latin-1") if l.strip()]
    i, out = 1, []
    for _ in range(int(L[0])):
        i += 1; el = float(L[i]); i += 1; n = int(float(L[i])); i += 1; pts = []; got = 0
        while got < n:
            t = L[i].replace(",", " ").split(); i += 1; rep = 1
            if t[0].startswith("["): rep = int(t[0][2:-1]); t = t[1:]
            pts += [(float(t[0]), float(t[1]))] * rep; got += rep
        if len(pts) > 2: out.append((el, pts))
    return out
W_, E_, S_, N_, C_ = -3.05, 0.35, 36.55, 38.95, 0.01
nx, ny = int((E_ - W_) / C_) + 1, int((N_ - S_) / C_) + 1
XX, YY = np.meshgrid(W_ + np.arange(nx) * C_, S_ + np.arange(ny) * C_); Z = np.zeros(XX.size)
for el, pts in sorted(contours("355") + contours("000"), key=lambda t: t[0]):
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    if max(xs) < W_ or min(xs) > E_ or max(ys) < S_ or min(ys) > N_: continue
    P = Polygon(pts).buffer(0); shapely.prepare(P); Z[shapely.contains_xy(P, XX.ravel(), YY.ravel())] = el
Z = Z.reshape(ny, nx)
for _ in range(2): Z = (Z + np.roll(Z, 1, 0) + np.roll(Z, -1, 0) + np.roll(Z, 1, 1) + np.roll(Z, -1, 1)) / 5
top = np.percentile(Z, 97); HI = 1 + 5 * (np.clip(top - Z, 0, None) / max(top - np.percentile(Z, 5), 1)) ** 1.5
_L = shapely.prepared.prep(LAND); sea = ~np.array(shapely.contains_xy(LAND, XX.ravel(), YY.ravel())).reshape(ny, nx)
def terrain_route(guide_ll, scale=7.0, step=4.0, seed=232):
    gk = LineString([(x * KXs, y * KYs) for x, y in guide_ll]); GX = XX * KXs; GY = YY * KYs
    dist = shapely.distance(gk, shapely.points(GX.ravel(), GY.ravel())).reshape(ny, nx)
    COST = HI * (1 + (dist / scale) ** 2) * np.where(sea, 8.0, 1.0)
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
                    c = d + math.hypot(dx * 0.79, dy) * (COST[v[1], v[0]] + COST[u[1], u[0]]) / 2
                    if c < best.get(v, 1e18): best[v] = c; came[v] = u; heapq.heappush(q, (c, v))
        path = [g]
        while path[-1] != s: path.append(came[path[-1]])
        return [(W_ + p[0] * C_, S_ + p[1] * C_) for p in path[::-1]]
    full = []
    for a, b in zip(guide_ll, guide_ll[1:]):
        seg = route(a, b); seg[0], seg[-1] = a, b; full += seg if not full else seg[1:]
    km = LineString([(x * KXs, y * KYs) for x, y in full]).simplify(0.7); n = max(2, int(round(km.length / step))); rng = np.random.default_rng(seed); vs = []
    for kk in range(n + 1):
        d = km.length * kk / n; p = km.interpolate(d); a_, b_ = km.interpolate(max(d - 1.0, 0)), km.interpolate(min(d + 1.0, km.length))
        dx, dy = b_.x - a_.x, b_.y - a_.y; h = math.hypot(dx, dy) or 1
        off = 0 if kk in (0, n) else (1 if kk % 2 else -1) * rng.uniform(0.15, 0.5)
        vs.append((round((p.x - dy / h * off) / KXs, 4), round((p.y + dx / h * off) / KYs, 4)))
    vs[0], vs[-1] = guide_ll[0], guide_ll[-1]; return vs

# --- gap strip G (125/355): coast C23+C7, up POL13 to J1, inland curve to POL21's NW end, down POL21 back to the coast
PW = P21[0]
BG = inland_curve(BB, LineString(C23 + C7[1:]), [P13[:i13 + 1], P21], J1, PW)
BG = terrain_route([J1, (-1.98, 37.37), (-2.06, 37.12), (-2.17, 36.95), (-2.42, 36.955), (-2.62, 36.965), (-2.80, 36.98), PW])
ringG = C23 + C7[1:] + P13[1:i13 + 1] + BG[1:] + P21[1:]        # closes at P21 end = C23 start
# --- Alicante belt: tile 125/355 part (CST17 + edge + inland + POL12 back) and 125/000 wedge
TOP = 38.745; EDGE_N = (0.0, TOP)
BA = inland_curve(AA, LineString(C17 + C3[1:]), [P12[:i12 + 1]], (0.1936, 38.7997), J2, tol=2.4)
BA[0] = (0.1936, 38.7997)
# force the 38.80 north limit as an exact straight run: cape -> (0.0,38.80) -> first inland vertex
west = [p for p in BA if p[0] < 0.0]; 
BA_full = [(0.1936, 38.7997), EDGE_N] + [p for p in west if not (abs(p[1] - TOP) < 0.02 and p[0] > -0.1)]
TIP = (0.1936, 38.7997)
B2 = [TIP, (0.1700, 38.8003), (0.1450, 38.7910), (0.1100, 38.7710), (0.0750, 38.7610), (0.0380, 38.7510), EDGE_N]
BA1 = terrain_route([EDGE_N, (-0.20, 38.66), (-0.50, 38.54), (-0.66, 38.37), (-0.62, 38.30), (-0.64, 38.20), (-0.76, 38.12), (-0.82, 38.03), J2], scale=5.0)

ringA5 = C17 + [EDGE_N] + BA1[1:] + P12[:i12 + 1][::-1][1:]
ringA0 = C3 + B2[1:]
polys = {'G': Polygon(ringG), 'A5': Polygon(ringA5), 'A0': Polygon(ringA0)}
OLDll = unary_union([M32, B36, C35, C42, C33])
for n, g in polys.items():
    print('%-3s valid %s area %6.0f km2 verts %3d | overlap with existing Carthage/Tartessos %.2f km2' % (n, g.is_valid, g.area * KXs * KYs, len(g.exterior.coords), g.buffer(0).intersection(OLDll).area * KXs * KYs))
print('BG', len(BG), 'vertices;', 'BA1', len(BA1), 'vertices; B2', B2)
print('BG', BG); print('BA1', BA1); print('Elche in A5: %s | Almeria/Denia/Cartagena in G/A: %s' % (polys['A5'].buffer(0).contains(Point(-0.70, 38.27)), [polys[g].buffer(0).contains(Point(p)) for g in polys for p in [(-0.0, 38.84), (0.11, 38.84)]][:2]))
pickle.dump({'G': ringG, 'A5': ringA5, 'A0': ringA0, 'BG': BG, 'BA1': BA1, 'B2': B2, 'i13': i13, 'i12': i12, 'J1': J1, 'J2': J2}, open(HERE + r'\hamilcar232_rings_terrain.pkl', 'wb'))
fig, ax = plt.subplots(figsize=(13, 10))
for t in T.values():
    for c in t['cst_by_index'].values(): p = c['points']; ax.plot([q[0] for q in p], [q[1] for q in p], color='#777755', lw=.6)
for g, a in ((C35, .25), (C42, .25), (C33, .25), (B36, .6), (M32, .6)):
    for gg in getattr(g, 'geoms', [g]): xs, ys = zip(*gg.exterior.coords); ax.fill(xs, ys, color='tab:red', alpha=a)
for n, g in polys.items(): xs, ys = zip(*g.exterior.coords); ax.fill(xs, ys, color='tab:red', alpha=.6); ax.plot(xs, ys, color='darkred', lw=1.2)
for line, c in ((BG, 'k'), (BA1, 'k'), (B2, 'k')): ax.plot(*zip(*line), 'o-', color=c, ms=3, lw=1.6)
for nm, p in {'Abdera': (-3.02, 36.75), 'Almeria': (-2.46, 36.84), 'Mastia/Cartagena': (-0.99, 37.60), 'Elche (Helike)': (-0.70, 38.27), 'Alicante': (-0.48, 38.35), 'C. Nao': (0.1936, 38.7997), 'Denia': (0.11, 38.84)}.items(): ax.plot(*p, 'ko', ms=4); ax.annotate(nm, p, xytext=(4, 3), textcoords='offset points', fontsize=9)
ax.axvline(0.0, color='k', lw=.5, ls='--'); ax.set_xlim(-3.7, 0.5); ax.set_ylim(36.5, 39.0); ax.set_aspect(1 / math.cos(math.radians(37.8))); ax.grid(alpha=.3)
plt.tight_layout(); plt.savefig(EXP + r'\hamilcar232_terrain.png', dpi=80)
