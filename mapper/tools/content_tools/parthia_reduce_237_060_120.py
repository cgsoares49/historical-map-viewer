r"""-237.5, tile 120/060: Parthia (#56), Drangiana and Areia (#58) and the Greco-Bactrian sliver (#41) end and are re-cut along the user's lines
(POL 30, 33, 31, 25, 26, 24): small independent Parthia in the NW / Seleucid Kingdom - Parthia in the W / Drangiana and Areia for the rest
(absorbs the sliver, POL 8 window already ended). Islands follow. Drafts only."""
import par_pol_range_edit as P
import niw_lib as N
import iwa_lib, os
X = P.X
from shapely.geometry import Polygon
from shapely.ops import unary_union
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
M = "C:/My stuff/mapper"; EXP = "C:/My stuff/ClaudeTest/mapper/exports"; T = -237.5
AREIA = "Seleucid Kingdom - Drangiana and Areia"; GB = "Greco-Bactrian Kingdom"; SP = "Seleucid Kingdom - Parthia"
CHILD = [("PN", "Parthia", 0, [(1030, 0), (1033, 0), (1031, 1), (60, 35)], 56),
         ("SP", SP, 7, [(1026, 0), (1025, 0), (1030, 1)], "PN"),
         ("AR", AREIA, 8, [(1024, 0), (1025, 0), (1033, 0), (1031, 1), (65, 35), (1027, 1)], 58)]
PARENTS = {41: GB, 56: "Parthia", 58: AREIA}
src = M + "/polareas/120/PAR060.ASC"; dst = EXP + "/PAR060_120_reduce237_draft.ASC"
L = P.load(src); A = X.parse_par_full(X.read_lines(src)); n = len(A)
assert int(L[P._nonblank(L)[0]]) == n == len(P.locate_par(L))
for e, nm in PARENTS.items():
    rs = [r[:4] for r in P.locate_par(L)[e]["ranges"]]; a, b, name, col = rs[-1]
    assert b == -1.0 and name == nm and a < T, (e, rs[-1])
    L = P.par_set_ranges(L, e, rs[:-1] + [(a, T, name, col)])
label = max(a["entryIndex"] for a in A); lab = {}
for key, name, col, refs, after in CHILD:
    label += 1; lab[key] = label
    L = P.par_insert_after(L, after if isinstance(after, int) else lab[after], label, [(T, -1.0, name, col)], refs)
P.save(dst, L)
B = X.parse_par_full(X.read_lines(dst)); Bm = {e["entryIndex"]: e for e in B}
assert len(B) == n + 3 and all(Bm[a["entryIndex"]] == a for a in A if a["entryIndex"] not in PARENTS)
d = open(dst, "rb").read(); print("PAR %d -> %d | new %s | bare LF %d | ends ok %s" % (n, len(B), lab, d.count(b"\n") - d.count(b"\r\n"), d.endswith(b"\r\n\x1a")))
o = [e["entryIndex"] for e in B]; print("order:", o[o.index(41) - 1:o.index(41) + 2], o[o.index(56) - 1:o.index(56) + 4], o[o.index(58) - 1:o.index(58) + 3])
tile = X.load_tile("120", "060"); C, PL = tile["cst_by_index"], tile["pol_by_index"]; rl = [0]
def geo(refs):
    ring, _ = X.build_combined_ring(refs, C, PL); g = X.ring_to_polygon(ring, rl); return g, g.buffer(0)
Am = {e["entryIndex"]: e for e in A}
gp = {e: geo(Am[e]["polyRefs"])[1] for e in PARENTS}; parent = unary_union(list(gp.values())); G = {}
for key, name, col, refs, _ in CHILD:
    raw, g = geo(Bm[lab[key]]["polyRefs"]); G[key] = g; ends = []
    for r, f in Bm[lab[key]]["polyRefs"]:
        r, f = int(r), int(f)
        if f >= 2: ends.append(((r, f), (r, f), "lit")); continue
        pts = PL[r - 1000]["points"]; pts = pts[::-1] if f else pts; ends.append((tuple(pts[0]), tuple(pts[-1]), r))
    gaps = []
    for i, (s, e_, r) in enumerate(ends):
        s2, _, r2 = ends[(i + 1) % len(ends)]
        dist = ((e_[0] - s2[0]) ** 2 + (e_[1] - s2[1]) ** 2) ** .5
        tile_edge = (abs(e_[0] - s2[0]) < 1e-3 and e_[0] in (60, 65)) or (abs(e_[1] - s2[1]) < 1e-3 and e_[1] in (30, 35))
        if dist > .01 and "lit" not in (r, r2) and not tile_edge: gaps.append((r, r2, round(dist, 3), e_, s2))
    print("#%d %-42s col %d | valid %s | area %.4f | gaps %s" % (lab[key], name, col, raw.is_valid, g.area, gaps))
for e, g in gp.items(): print("parent #%d area %.4f" % (e, g.area))
U = unary_union(list(G.values())); ov = sum(a.intersection(b).area for i, a in enumerate(G.values()) for b in list(G.values())[i + 1:])
print("parents %.4f | children union %.4f | missing %.4f | extra %.4f | overlaps %.5f" % (parent.area, U.area, parent.difference(U).area, U.difference(parent).area, ov))
nsrc = M + "/niw/120/NIW060.ASC"
if os.path.exists(nsrc):
    ndst = EXP + "/NIW060_120_reduce237_draft.ASC"
    LN = N.load(nsrc); loc = N.locate_niw(LN); I = iwa_lib.parse_iwa(M + "/inwaters/120/IWA060.PRN"); changed = []; names = set(PARENTS.values())
    for e in list(loc):
        rs = [r[:4] for r in N.locate_niw(LN)[e]["ranges"]]
        ix = [i for i, r in enumerate(rs) if r[1] == -1.0 and r[2] in names]
        if not ix: continue
        i = ix[0]; g, r = loc[e]["refs"][0]; pts = I[g - 1][r - 1]["pts"]; poly = Polygon(pts).buffer(0)
        pt = poly.representative_point() if not poly.is_empty else Polygon(pts).convex_hull.representative_point()
        inside = [(k, nm, col) for k, nm, col, _, _ in CHILD if G[k].contains(pt)]
        print("island %d (%s) at %.2f,%.2f -> %s" % (e, rs[i][2], pt.x, pt.y, [x[1] for x in inside]))
        if len(inside) != 1: continue
        k, nm, col = inside[0]; a, b, oldn, oldc = rs[i]
        if nm == oldn and col == oldc: continue
        LN = N.set_ranges(LN, e, rs[:i] + [(a, T, oldn, oldc), (T, -1.0, nm, col)] + rs[i + 1:]); changed.append(e)
    print("NIW changed", changed)
    if changed:
        N.save(ndst, LN)
        a, b = N.locate_niw(N.load(nsrc)), N.locate_niw(N.load(ndst))
        assert [e for e in a if [r[:4] for r in a[e]["ranges"]] != [r[:4] for r in b[e]["ranges"]]] == changed and all(a[e]["refs"] == b[e]["refs"] for e in a)
        d = open(ndst, "rb").read(); print("NIW bare LF %d | ends ok %s" % (d.count(b"\n") - d.count(b"\r\n"), d.endswith(b"\r\n\x1a")))
fig, ax = plt.subplots(figsize=(8, 7)); cols = {"PN": "#70b050", "SP": "#f0b8e0", "AR": "#e8a0d0"}
for key, name, col, _, _ in CHILD:
    g = G[key]
    for p in getattr(g, "geoms", [g]): ax.fill(*p.exterior.xy, color=cols[key], alpha=.8); ax.plot(*p.exterior.xy, color="k", lw=.5)
    q = max(getattr(g, "geoms", [g]), key=lambda p: p.area).representative_point(); ax.text(q.x, q.y, "#%d\n%s" % (lab[key], name.replace(" - ", "\n")), ha="center", fontsize=8)
for k in (8, 32): pts = PL[k]["points"]; ax.plot([p[0] for p in pts], [p[1] for p in pts], "r--", lw=1)
ax.set_xlim(60, 65); ax.set_ylim(30, 35); ax.set_aspect(1.22); plt.tight_layout(); plt.savefig(EXP + "/reduce237_120_060_preview.png", dpi=100)
