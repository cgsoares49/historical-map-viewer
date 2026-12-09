r"""-237.5, tile 125/055: Daoi (#23,#24), Khorasmia (#20), Parthia (#27) and the Areia/Baktria slivers (#28,#29) end and are
re-partitioned along the user's lines (POL 26-29, 31, 32) into Daoi / Khorasmia / Seleucid Kingdom - Hyrkania (28) / Parthia /
Seleucid Kingdom - Parthia (7). Parthia absorbs the slivers (user decision). Islands (NIW) follow. Drafts only."""
import par_pol_range_edit as P
import niw_lib as N
import iwa_lib
X = P.X
from shapely.geometry import Polygon
from shapely.ops import unary_union
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
M = "C:/My stuff/mapper"; EXP = "C:/My stuff/ClaudeTest/mapper/exports"; T = -237.5
# (name, colour offset, refs, insert-after parent entry)
CHILD = [("Daoi", 0, [(1026, 0), (1027, 0), (1032, 0), (55, 40)], 24),
         ("Khorasmia", 0, [(1031, 0), (60, 40), (1032, 1)], 20),
         ("Seleucid Kingdom - Hyrkania", 28, [(1026, 0), (1028, 0)], 27),
         ("Parthia", 0, [(1027, 0), (1031, 0), (60, 35), (1029, 1), (1028, 1)], 27),
         ("Seleucid Kingdom - Parthia", 7, [(1029, 0), (55, 35)], 27)]
PARENTS = {20: "Khorasmia", 23: "Daoi", 24: "Daoi", 27: "Parthia",
           28: "Seleucid Kingdom - Drangiana and Areia", 29: "Greco-Bactrian Kingdom"}
src = M + "/polareas/125/PAR055.ASC"; dst = EXP + "/PAR055_125_reduce237_draft.ASC"
L = P.load(src); A = X.parse_par_full(X.read_lines(src)); n = len(A)
assert int(L[P._nonblank(L)[0]]) == n == len(P.locate_par(L))
for e, nm in PARENTS.items():
    rs = [r[:4] for r in P.locate_par(L)[e]["ranges"]]; a, b, name, col = rs[-1]
    assert b == -1.0 and name == nm and a < T, (e, rs[-1])
    L = P.par_set_ranges(L, e, rs[:-1] + [(a, T, name, col)])
label = max(a["entryIndex"] for a in A); labels = []; lastafter = {}
for name, col, refs, after in CHILD:
    label += 1; after = lastafter.get(after, after)
    L = P.par_insert_after(L, after, label, [(T, -1.0, name, col)], refs); lastafter[after] = label; labels.append(label)
    lastafter[CHILD[[c[0] for c in CHILD].index(name)][3]] = label
P.save(dst, L)
B = X.parse_par_full(X.read_lines(dst)); Bm = {e["entryIndex"]: e for e in B}
assert len(B) == n + 5 and all(Bm[a["entryIndex"]] == a for a in A if a["entryIndex"] not in PARENTS)
d = open(dst, "rb").read(); print("PAR %d -> %d | new %s | bare LF %d | ends ok %s" % (n, len(B), labels, d.count(b"\n") - d.count(b"\r\n"), d.endswith(b"\r\n\x1a")))
order = [e["entryIndex"] for e in B]; print("file order:", order)

# geometry audit
tile = X.load_tile("125", "055"); C, PL = tile["cst_by_index"], tile["pol_by_index"]; rl = [0]
def geo(refs):
    ring, _ = X.build_combined_ring(refs, C, PL); g = X.ring_to_polygon(ring, rl); return g, g.buffer(0)
Am = {e["entryIndex"]: e for e in A}
parent = unary_union([geo(Am[e]["polyRefs"])[1] for e in PARENTS])
G = {}
for lab, (name, col, refs, _) in zip(labels, CHILD):
    raw, g = geo(Bm[lab]["polyRefs"]); G[name] = g
    ends = []
    for r, f in Bm[lab]["polyRefs"]:
        r, f = int(r), int(f)
        if f >= 2: ends.append(((r, f), (r, f), "lit")); continue
        pts = PL[r - 1000]["points"]; pts = pts[::-1] if f else pts
        ends.append((tuple(pts[0]), tuple(pts[-1]), r))
    gaps = []
    for i, (s, e_, r) in enumerate(ends):
        s2, _, r2 = ends[(i + 1) % len(ends)]
        dist = ((e_[0] - s2[0]) ** 2 + (e_[1] - s2[1]) ** 2) ** .5
        tile_edge = (abs(e_[0] - s2[0]) < 1e-3 and e_[0] in (55, 60)) or (abs(e_[1] - s2[1]) < 1e-3 and e_[1] in (35, 40))
        if dist > .01 and "lit" not in (r, r2) and not tile_edge: gaps.append((r, r2, round(dist, 3), e_, s2))
    print("#%d %-28s col %2d | valid ring %s | area %.4f | gaps %s" % (lab, name, col, raw.is_valid, g.area, gaps))
U = unary_union(list(G.values())); ov = sum(a.intersection(b).area for i, a in enumerate(G.values()) for b in list(G.values())[i + 1:])
print("parents %.4f | children union %.4f | missing %.4f | extra %.4f | overlaps %.5f" % (parent.area, U.area, parent.difference(U).area, U.difference(parent).area, ov))

# islands
nsrc = M + "/niw/125/NIW055.ASC"; ndst = EXP + "/NIW055_125_reduce237_draft.ASC"
LN = N.load(nsrc); loc = N.locate_niw(LN); I = iwa_lib.parse_iwa(M + "/inwaters/125/IWA055.PRN"); changed = []
names = set(PARENTS.values())
for e in list(loc):
    rs = [r[:4] for r in N.locate_niw(LN)[e]["ranges"]]
    ix = [i for i, r in enumerate(rs) if r[1] == -1.0 and r[2] in names]
    if not ix: continue
    i = ix[0]
    g, r = loc[e]["refs"][0]; pts = I[g - 1][r - 1]["pts"]; poly = Polygon(pts).buffer(0)
    pt = poly.representative_point() if not poly.is_empty else Polygon(pts).convex_hull.representative_point()
    inside = [(nm, col) for nm, col, _, _ in CHILD if G[nm].contains(pt)]; assert len(inside) == 1, (e, pt, inside)
    nm, col = inside[0]; a, b, oldn, oldc = rs[i]; print("island %d (%s) at %.2f,%.2f -> %s" % (e, oldn, pt.x, pt.y, nm))
    if nm == oldn: continue
    LN = N.set_ranges(LN, e, rs[:i] + [(a, T, oldn, oldc), (T, -1.0, nm, col)] + rs[i + 1:]); changed.append(e)
N.save(ndst, LN)
a, b = N.locate_niw(N.load(nsrc)), N.locate_niw(N.load(ndst))
assert [e for e in a if [r[:4] for r in a[e]["ranges"]] != [r[:4] for r in b[e]["ranges"]]] == changed and all(a[e]["refs"] == b[e]["refs"] for e in a)
d = open(ndst, "rb").read(); print("NIW changed %s | bare LF %d | ends ok %s" % (changed, d.count(b"\n") - d.count(b"\r\n"), d.endswith(b"\r\n\x1a")))

# preview
fig, ax = plt.subplots(figsize=(8, 8))
cols = {"Daoi": "#b0b080", "Khorasmia": "#d0c070", "Seleucid Kingdom - Hyrkania": "#e080c8", "Parthia": "#70b050", "Seleucid Kingdom - Parthia": "#f0b8e0"}
for lab, (name, col, _, _) in zip(labels, CHILD):
    g = G[name]
    for p in getattr(g, "geoms", [g]): ax.fill(*p.exterior.xy, color=cols[name], alpha=.8); ax.plot(*p.exterior.xy, color="k", lw=.5)
    q = max(getattr(g, "geoms", [g]), key=lambda p: p.area).representative_point(); ax.text(q.x, q.y, "#%d\n%s" % (lab, name.replace(" - ", "\n")), ha="center", fontsize=8)
ax.set_xlim(55, 60); ax.set_ylim(35, 40); ax.set_aspect(1.27); plt.tight_layout(); plt.savefig(EXP + "/reduce237_125_055_preview.png", dpi=100)
