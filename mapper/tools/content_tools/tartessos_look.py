import sys, math, re
H = r"C:\My stuff\ClaudeTest\mapper"; sys.path.insert(0, H + r"\tools\content_tools"); sys.path.insert(0, H)
import export_polity_polygons as X; X.DATA_DIR = r"C:\My stuff\mapper"
from iwa_lib import parse_iwa
import numpy as np, shapely
from shapely.geometry import Polygon
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
M = r"C:\My stuff\mapper"; W, E, S, N = -9.6, -0.9, 35.8, 39.4; C = 0.02
def rivers(tile):
    L = [l.strip() for l in open(M + r"\rivers\125\RIV%s.PRN" % tile, encoding="latin-1").read().replace("\x1a", "").splitlines() if l.strip()]
    i, out = 1, []
    while i + 4 < len(L):
        i += 4; n = int(float(L[i])); i += 1; pts = []; got = 0
        while got < n:
            t = re.split(r"[\s,]+", L[i]); i += 1; rep = 1
            if t[0].startswith("["): rep = int(t[0][2:-1].lower().lstrip("x")); t = t[1:]
            pts += [(float(t[0]), float(t[1]))] * rep; got += rep
        out.append(pts)
    return out
def contours(tile):
    L = [l.strip() for l in open(M + r"\terrain\125\CTR%s.PRN" % tile, encoding="latin-1") if l.strip()]
    i, out = 1, []
    for _ in range(int(L[0])):
        i += 1; el = float(L[i]); i += 1; n = int(float(L[i])); i += 1; pts = []; got = 0
        while got < n:
            t = L[i].replace(",", " ").split(); i += 1; rep = 1
            if t[0].startswith("["): rep = int(t[0][2:-1]); t = t[1:]
            pts += [(float(t[0]), float(t[1]))] * rep; got += rep
        if len(pts) > 2: out.append((el, pts))
    return out
nx, ny = int((E - W) / C) + 1, int((N - S) / C) + 1
XX, YY = np.meshgrid(W + np.arange(nx) * C, S + np.arange(ny) * C); Z = np.zeros(XX.size)
cs = contours("350") + contours("355"); print("contours", len(cs))
for el, pts in sorted(cs, key=lambda t: t[0]):
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    if max(xs) < W or min(xs) > E or max(ys) < S or min(ys) > N: continue
    P = Polygon(pts).buffer(0); shapely.prepare(P); Z[shapely.contains_xy(P, XX.ravel(), YY.ravel())] = el
Z = Z.reshape(ny, nx)
fig, ax = plt.subplots(figsize=(15, 9.5))
ax.imshow(Z, extent=(W, E, S, N), origin="lower", cmap="Greys", vmin=0, vmax=2500, alpha=.55, aspect=1/math.cos(math.radians(37.5)))
for t in ("350", "355"):
    for pts in rivers(t):
        if len(pts) > 8: ax.plot(*zip(*pts), color="#3a7ab5", lw=.7)
    T = X.load_tile("125", t)
    for e in T["par_entries"]:
        d = [r for r in e["dateRanges"] if r["from"] <= -234.5 <= r["to"]]
        if not d or not e["polyRefs"] or X.is_transient(e["polyRefs"], T["pol_by_index"]): continue
        nm = d[-1]["name"]
        if not (nm.startswith("Tartessos") or nm.startswith("Carthage")): continue
        try: rg, _ = X.build_combined_ring(e["polyRefs"], T["cst_by_index"], T["pol_by_index"]); g = X.ring_to_polygon(rg, [0])
        except Exception: continue
        if g is None: continue
        for h in getattr(g, "geoms", [g]):
            ax.fill(*h.exterior.xy, color=("tab:orange" if nm.startswith("Tart") else "tab:blue"), alpha=.28, lw=0)
            ax.plot(*h.exterior.xy, color=("darkorange" if nm.startswith("Tart") else "navy"), lw=.9)
    for ln in open(M + r"\cities\125\CIT%s.TXT" % t, encoding="latin-1").read().split("\n")[:0]: pass
for nm, p in (("Gades", (-6.29, 36.53)), ("Corduba", (-4.779, 37.888)), ("Hispalis", (-5.99, 37.39)), ("Castulo", (-3.63, 38.04)), ("Malaca", (-4.42, 36.72)), ("Abdera", (-3.03, 36.75)), ("Mastia", (-1.23, 37.61))):
    ax.plot(*p, "ko", ms=3); ax.annotate(nm, p, fontsize=8, xytext=(3, 3), textcoords="offset points")
ax.set_xlim(W, E); ax.set_ylim(S, N); ax.set_aspect(1/math.cos(math.radians(37.5))); ax.grid(alpha=.25)
plt.tight_layout(); plt.savefig(r"C:\My stuff\ClaudeTest\mapper\exports\tartessos_look.png", dpi=80)
