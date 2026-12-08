r"""-237.5, tile 125/050: 'Parthia' (PAR #47 + #49) ends and is partitioned along the user's lines into
Daoi / Seleucid Kingdom - Hyrkania (28) / Parthia / Seleucid Kingdom - Parthia (7); islands (NIW) follow. Drafts only."""
import difflib
import par_pol_range_edit as P
import niw_lib as N
import iwa_lib
X = P.X
from shapely.geometry import Polygon, Point
from shapely.ops import unary_union
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
M = "C:/My stuff/mapper"; EXP = "C:/My stuff/ClaudeTest/mapper/exports"; T = -237.5
CHILD = [  # name, colour offset, refs
    ("Daoi", 0, [(1023, 0), (11, 0), (5, 0), (7, 0), (1035, 0), (55, 35)]),
    ("Seleucid Kingdom - Hyrkania", 28, [(1035, 1), (22, 0), (8, 0), (1, 0), (19, 0), (21, 0), (1022, 1), (1021, 1), (1019, 0), (1036, 1), (55, 35)]),
]
# lit pair (55,35)-type refs are literal corner coordinates
CHILD[0] = ("Daoi", 0, [(1023, 0), (11, 0), (5, 0), (7, 0), (1035, 0)])
CHILD[1] = ("Seleucid Kingdom - Hyrkania", 28, [(1035, 1), (22, 0), (8, 0), (1, 0), (19, 0), (21, 0), (1022, 1), (1021, 1), (1019, 0), (1036, 1)])
CHILD += [("Parthia", 0, [(1036, 0), (1037, 0)]),
          ("Seleucid Kingdom - Parthia", 7, [(1037, 1), (1019, 1), (1021, 0), (1034, 0), (55, 35)])]

src = M + "/polareas/125/PAR050.ASC"; dst = EXP + "/PAR050_125_reduce237_draft.ASC"
L = P.load(src); A = X.parse_par_full(X.read_lines(src)); n = len(A)
assert int(L[P._nonblank(L)[0]]) == n == len(P.locate_par(L))
for e in (47, 49):
    rs = [r[:4] for r in P.locate_par(L)[e]["ranges"]]; assert rs[-1] == (-238.5, -1.0, "Parthia", 0)
    L = P.par_set_ranges(L, e, rs[:-1] + [(-238.5, T, "Parthia", 0)])
after, label = 49, max(a["entryIndex"] for a in A)
labels = []
for name, col, refs in CHILD:
    label += 1
    L = P.par_insert_after(L, after, label, [(T, -1.0, name, col)], refs); after = label; labels.append(label)
P.save(dst, L)
B = X.parse_par_full(X.read_lines(dst)); Bm = {e["entryIndex"]: e for e in B}
assert len(B) == n + 4 and all(Bm[a["entryIndex"]] == a for a in A if a["entryIndex"] not in (47, 49))
d = open(dst, "rb").read(); print("PAR %d -> %d | new %s | bare LF %d | ends ok %s" % (n, len(B), labels, d.count(b"\n") - d.count(b"\r\n"), d.endswith(b"\r\n\x1a")))
order = [e["entryIndex"] for e in B]; print("file order around:", order[order.index(46):order.index(46) + 10])

# geometry audit
tile = X.load_tile("125", "050"); C, PL = tile["cst_by_index"], tile["pol_by_index"]; rl = [0]
def geo(refs):
    ring, _ = X.build_combined_ring(refs, C, PL); g = X.ring_to_polygon(ring, rl); return g, g.buffer(0)
Am = {e["entryIndex"]: e for e in A}
parent = unary_union([geo(Am[47]["polyRefs"])[1], geo(Am[49]["polyRefs"])[1]])
G = {}
for lab, (name, col, refs) in zip(labels, CHILD):
    raw, g = geo(Bm[lab]["polyRefs"]); G[name] = g
    # continuity: gaps between consecutive refs (literal corners are intentional straight edges)
    ends = []
    for r, f in Bm[lab]["polyRefs"]:
        r, f = int(r), int(f)
        if f >= 2: ends.append(((r, f), (r, f), "lit")); continue
        pts = (PL[r - 1000] if r >= 1000 else C[r])["points"]; pts = pts[::-1] if f else pts
        ends.append((tuple(pts[0]), tuple(pts[-1]), r))
    gaps = []
    for i, (s, e_, r) in enumerate(ends):
        s2, _, r2 = ends[(i + 1) % len(ends)]
        dist = ((e_[0] - s2[0]) ** 2 + (e_[1] - s2[1]) ** 2) ** .5
        tile_edge = abs(e_[0] - s2[0]) < 1e-3 and e_[0] in (50, 55) or abs(e_[1] - s2[1]) < 1e-3 and e_[1] in (35, 40)
        if dist > .01 and "lit" not in (r, r2) and not tile_edge: gaps.append((r, r2, round(dist, 3), e_, s2))
    print("#%d %-28s col %2d | valid ring %s | area %.3f | gaps %s" % (lab, name, col, raw.is_valid, g.area, gaps))
U = unary_union(list(G.values()))
print("parents %.4f | children union %.4f | missing %.4f | extra %.4f | overlaps %.5f" % (parent.area, U.area, parent.difference(U).area, U.difference(parent).area,
      sum(a.intersection(b).area for i, a in enumerate(G.values()) for b in list(G.values())[i + 1:])))

# islands
nsrc = M + "/niw/125/NIW050.ASC"; ndst = EXP + "/NIW050_125_reduce237_draft.ASC"
LN = N.load(nsrc); loc = N.locate_niw(LN); I = iwa_lib.parse_iwa(M + "/inwaters/125/IWA050.PRN"); changed = []
for e in list(loc):
    rs = [r[:4] for r in N.locate_niw(LN)[e]["ranges"]]
    if (-238.5, -1.0, "Parthia", 0) not in rs: continue
    g, r = loc[e]["refs"][0]; pt = Polygon(I[g - 1][r - 1]["pts"]).buffer(0).representative_point()
    inside = [(nm, col) for nm, col, _ in CHILD if G[nm].contains(pt)]; assert len(inside) == 1, (e, pt, inside)
    nm, col = inside[0]; print("island %d at %.2f,%.2f -> %s" % (e, pt.x, pt.y, nm))
    if nm == "Parthia": continue
    i = rs.index((-238.5, -1.0, "Parthia", 0))
    LN = N.set_ranges(LN, e, rs[:i] + [(-238.5, T, "Parthia", 0), (T, -1.0, nm, col)] + rs[i + 1:]); changed.append(e)
N.save(ndst, LN)
a, b = N.locate_niw(N.load(nsrc)), N.locate_niw(N.load(ndst))
assert [e for e in a if [r[:4] for r in a[e]["ranges"]] != [r[:4] for r in b[e]["ranges"]]] == changed and all(a[e]["refs"] == b[e]["refs"] for e in a)
d = open(ndst, "rb").read(); print("NIW changed %s | bare LF %d | ends ok %s" % (changed, d.count(b"\n") - d.count(b"\r\n"), d.endswith(b"\r\n\x1a")))

# preview
fig, ax = plt.subplots(figsize=(8, 11))
cols = {"Daoi": "#b0b080", "Seleucid Kingdom - Hyrkania": "#e080c8", "Parthia": "#70b050", "Seleucid Kingdom - Parthia": "#f0b8e0"}
for lab, (name, col, _) in zip(labels, CHILD):
    g = G[name]
    for p in getattr(g, "geoms", [g]): ax.fill(*p.exterior.xy, color=cols[name], alpha=.8); ax.plot(*p.exterior.xy, color="k", lw=.5)
    q = max(getattr(g, "geoms", [g]), key=lambda p: p.area).representative_point(); ax.text(q.x, q.y, "#%d\n%s" % (lab, name.replace(" - ", "\n")), ha="center", fontsize=9)
ax.set_xlim(50, 55); ax.set_ylim(35, 40); ax.set_aspect(1.27); plt.tight_layout(); plt.savefig(EXP + "/reduce237_125_050_preview.png", dpi=100)
