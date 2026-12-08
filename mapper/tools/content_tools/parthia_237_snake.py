r"""parthia0237_1 (-237.7..-237.5): Hekatompylos -> Rhagae/Europus -> head at lon 50.3, traced from the outlines of
PAR 125/050 #43 (POL 30, Alexander -330) and #37 (POL 25, Persian army -521), with new round tail and head.
Writes POL/PAR drafts + digin + preview to mapper/exports. Never writes C:\My stuff\mapper."""
import sys, math
sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper")
import export_polity_polygons as X
from shapely.geometry import Polygon, Point, LineString
from shapely.ops import unary_union
from shapely import affinity
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
M = r"C:\My stuff\mapper"; EXP = r"C:\My stuff\ClaudeTest\mapper\exports"; X.DATA_DIR = M
K = math.cos(math.radians(35.6))                       # local x scale
km = lambda g: affinity.scale(g, 111.32 * K, 111.0, origin=(0, 0))
deg = lambda g: affinity.scale(g, 1 / (111.32 * K), 1 / 111.0, origin=(0, 0))
POLS = X.parse_cst_pol_full(X.read_lines(M + r"\pols\125\POL050.PRN"))
P43 = km(Polygon(POLS[30]["points"]).buffer(0)); P37 = km(Polygon(POLS[25]["points"]).buffer(0))
HEK = km(Point(54.03, 35.96)); RHA = km(Point(51.44, 35.59))      # from memory

def section(poly, at, ahead):
    """cross-section of poly perpendicular to direction at->ahead, at point `at`: (centre, half width, unit vector)"""
    ux, uy = ahead[0] - at[0], ahead[1] - at[1]; n = math.hypot(ux, uy); ux, uy = ux / n, uy / n
    cut = LineString([(at[0] + uy * 25, at[1] - ux * 25), (at[0] - uy * 25, at[1] + ux * 25)]).intersection(poly)
    parts = getattr(cut, "geoms", [cut]); seg = min(parts, key=lambda s: s.distance(Point(at)))
    c = seg.interpolate(0.5, normalized=True)
    return (c.x, c.y), seg.length / 2, (ux, uy)

def halfplane(c, u, L=600):
    """the side of the line through c (normal u) that u points to"""
    ux, uy = u; vx, vy = -uy, ux
    return Polygon([(c[0] + vx * L, c[1] + vy * L), (c[0] - vx * L, c[1] - vy * L),
                    (c[0] - vx * L + ux * L, c[1] - vy * L + uy * L), (c[0] + vx * L + ux * L, c[1] + vy * L + uy * L)])

def biggest(g): return max(getattr(g, "geoms", [g]), key=lambda p: p.area)

# tail: cross-section of #43 abreast of Hekatompylos, route running south-west
b = km(Point(53.80, 35.80))
tc, tr, tu = section(P43, (HEK.x, HEK.y), (b.x, b.y))
A = biggest(P43.intersection(halfplane(tc, tu)))
# head: tip at lon 50.3
tip_x = km(Point(50.3, 35.5)).x
r = 6.0
for _ in range(4):
    hx = tip_x + r
    y = P37.intersection(LineString([(hx, 3800), (hx, 4100)])).centroid.y
    w = km(Point(50.8, 35.6)).x
    yw = P37.intersection(LineString([(w, 3800), (w, 4100)])).centroid.y
    hc, r, hu = section(P37, (hx, y), (w, yw))
B = biggest(P37.intersection(halfplane(hc, hu)))
U = unary_union([A, B, Point(tc).buffer(tr, quad_segs=5), Point(hc).buffer(r, quad_segs=5)])
U = biggest(U.buffer(0.3).buffer(-0.3))
# smooth the joint of the two outlines near Rhagae (fill the notch, then shave the spur)
J = Point(RHA.x + 6, RHA.y).buffer(18)
S = U.buffer(3.5).buffer(-3.5).buffer(-2.5).buffer(2.5)
U = biggest(unary_union([U.difference(J), S.intersection(J.buffer(0.05))]).buffer(0.05).buffer(-0.05)).simplify(0.25)
assert U.is_valid and not U.interiors
ring = [(round(x, 4), round(y, 4)) for x, y in deg(U).exterior.coords][:-1]
G = Polygon(ring); assert G.is_valid and G.bounds[0] >= 50.0 and G.bounds[2] <= 55.0
print("tail centre %s r %.1f km | head centre %s r %.1f km | %d pts | area %.0f km2 | bounds %s" % (
    [round(v, 3) for v in deg(Point(tc)).coords[0]], tr, [round(v, 3) for v in deg(Point(hc)).coords[0]], r,
    len(ring), km(G).area, [round(v, 3) for v in G.bounds]))
path = LineString([tc, (RHA.x, RHA.y), hc])
print("approx length %.0f km" % (km(Polygon(ring)).length / 2))
import iwa_lib
lakes = [Polygon(g[0]["pts"]).buffer(0) for g in iwa_lib.parse_iwa(M + "/inwaters/125/IWA050.PRN") if len(g[0]["pts"]) > 2]
print("lake overlap km2 %.1f | nearest lake km %.1f (%d lakes)" % (sum(km(G.intersection(l)).area for l in lakes), min(km(l).distance(km(G)) for l in lakes), len(lakes)))

open(EXP + r"\parthia0237_1.txt", "w", newline="").write("%d\n" % len(ring) + "".join("%.4f , %.4f\n" % q for q in ring))
# POL
src = M + r"\pols\125\POL050.PRN"; raw = open(src, "rb").read(); assert raw.endswith(b"\r\n\x1a")
body = raw[:-1].split(b"\r\n")[:-1]; first = [i for i, l in enumerate(body) if l.strip()][0]; cnt = int(body[first])
assert cnt == len(POLS) == max(POLS)
body[first] = body[first].replace(str(cnt).encode(), str(cnt + 1).encode(), 1)
new = [b" 1             %d " % (cnt + 1), b" 1 ", b" -9999.0  ,   -9998.0", b"%d" % len(ring)] + [("%.4f , %.4f" % q).encode() for q in ring]
pd = EXP + r"\POL050_125_parthia237_draft.PRN"; open(pd, "wb").write(b"\r\n".join(body + new) + b"\r\n\x1a")
# PAR
src2 = M + r"\polareas\125\PAR050.ASC"; raw = open(src2, "rb").read(); assert raw.endswith(b"\r\n\x1a")
Ea = X.parse_par_full(X.read_lines(src2)); n = len(Ea); assert max(e["entryIndex"] for e in Ea) == n
body = raw[:-1].split(b"\r\n")[:-1]; first = [i for i, l in enumerate(body) if l.strip()][0]; assert int(body[first]) == n
body[first] = body[first].replace(str(n).encode(), str(n + 1).encode(), 1)
ent = [" %d " % (n + 1), "   1", " 1 ", "-237.7   ,   -237.5", "Parthia - Army of Arsaces", "3", " 1 ", "   %d  ,  0" % (1000 + cnt + 1)]
ad = EXP + r"\PAR050_125_parthia237_draft.ASC"; open(ad, "wb").write(b"\r\n".join(body + [l.encode() for l in ent]) + b"\r\n\x1a")
# verify
B2 = X.parse_cst_pol_full(X.read_lines(pd)); Eb = X.parse_par_full(X.read_lines(ad))
print("POL %d -> %d | old unchanged %s" % (len(POLS), len(B2), all(POLS[k] == B2[k] for k in POLS)))
print("PAR %d -> %d | old unchanged %s | new %s %s" % (len(Ea), len(Eb), Ea == Eb[:n], Eb[-1]["polyRefs"], Eb[-1]["dateRanges"]))
for f in (pd, ad):
    d = open(f, "rb").read(); print("bare LF", d.count(b"\n") - d.count(b"\r\n"), "ends", d[-3:])
print("POL #%d PAR #%d" % (cnt + 1, n + 1))
# preview
T = X.load_tile("125", "050"); rl = [0]
fig, ax = plt.subplots(figsize=(15, 7))
for e in T["par_entries"]:
    d = X.match_date(e["dateRanges"], -237.6)
    if not d or d["name"] == "UNKNOWN" or "Army" in d["name"]: continue
    try: g = X.ring_to_polygon(X.build_combined_ring(e["polyRefs"], T["cst_by_index"], T["pol_by_index"])[0], rl).buffer(0)
    except Exception: continue
    col = "#e8a0d0" if d["name"].startswith("Seleucid") else "#b8d890" if d["name"].startswith("Parthia") else "#ddd"
    for p in getattr(g, "geoms", [g]): ax.fill(*p.exterior.xy, color=col, alpha=.45); ax.plot(*p.exterior.xy, color="k", lw=.4)
ax.fill(*G.exterior.xy, color="#c0392b", alpha=.8)
for nm, p in (("Hekatompylos", (54.03, 35.96)), ("Rhagae / Europus", (51.44, 35.59))): ax.plot(*p, "k*", ms=9); ax.text(p[0], p[1] + .06, nm)
ax.set_xlim(49.9, 55.1); ax.set_ylim(34.8, 37); ax.set_aspect(1 / K); plt.tight_layout(); plt.savefig(EXP + r"\parthia0237_1_preview.png", dpi=100)
