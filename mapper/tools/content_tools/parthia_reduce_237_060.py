r"""-237.5, tile 125/060: Khorasmia (#25), Parthia wedge (#33), Seleucid Drangiana and Areia (#34), Greco-Bactrian (#35) end and are
re-partitioned along the user's lines (POL 37, 38, 16, 18, 19, 39, 41, 2, 40) into Khorasmia / Parthia (N) / Parthia (SW) /
Seleucid Kingdom - Drangiana and Areia (SE) / Greco-Bactrian Kingdom (center). Islands follow. Drafts only."""
import par_pol_range_edit as P
import niw_lib as N
import iwa_lib, os
X = P.X
from shapely.geometry import Polygon
from shapely.ops import unary_union
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
M = "C:/My stuff/mapper"; EXP = "C:/My stuff/ClaudeTest/mapper/exports"; T = -237.5
AREIA = "Seleucid Kingdom - Drangiana and Areia"
# key, name, colour offset, refs, insert-after (parent entry, or key of an earlier new piece)
CHILD = [("KH", "Khorasmia", 0, [(1037, 0), (1025, 1), (1027, 1), (60, 40)], 25),
         ("PN", "Parthia", 0, [(1037, 0), (1038, 0), (1016, 1)], 33),
         ("PS", "Parthia", 0, [(1016, 0), (1018, 0), (1019, 0), (1039, 0), (1041, 0), (1002, 0), (60, 35)], "PN"),
         ("AR", AREIA, 8, [(1039, 0), (1041, 0), (1002, 0), (65, 35), (1040, 1)], 34),
         ("BK", "Greco-Bactrian Kingdom", 0, [(1038, 0), (1018, 0), (1019, 0), (1040, 0), (1023, 1), (1024, 1), (1025, 0)], 35)]
PARENTS = {25: "Khorasmia", 33: "Parthia", 34: AREIA, 35: "Greco-Bactrian Kingdom"}
src = M + "/polareas/125/PAR060.ASC"; dst = EXP + "/PAR060_125_reduce237_draft.ASC"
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
assert len(B) == n + 5 and all(Bm[a["entryIndex"]] == a for a in A if a["entryIndex"] not in PARENTS)
d = open(dst, "rb").read(); print("PAR %d -> %d | new %s | bare LF %d | ends ok %s" % (n, len(B), lab, d.count(b"\n") - d.count(b"\r\n"), d.endswith(b"\r\n\x1a")))
print("file order:", [e["entryIndex"] for e in B])
tile = X.load_tile("125", "060"); C, PL = tile["cst_by_index"], tile["pol_by_index"]; rl = [0]
def geo(refs):
    ring, _ = X.build_combined_ring(refs, C, PL); g = X.ring_to_polygon(ring, rl); return g, g.buffer(0)
Am = {e["entryIndex"]: e for e in A}
gp = {e: geo(Am[e]["polyRefs"])[1] for e in PARENTS}; parent = unary_union(list(gp.values()))
G = {}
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
        tile_edge = (abs(e_[0] - s2[0]) < 1e-3 and e_[0] in (60, 65)) or (abs(e_[1] - s2[1]) < 1e-3 and e_[1] in (35, 40))
        if dist > .01 and "lit" not in (r, r2) and not tile_edge: gaps.append((r, r2, round(dist, 3), e_, s2))
    print("#%d %-40s col %2d | valid %s | area %.4f | gaps %s" % (lab[key], name + " (" + key + ")", col, raw.is_valid, g.area, gaps))
for e, g in gp.items(): print("parent #%d %s area %.4f" % (e, PARENTS[e], g.area))
U = unary_union(list(G.values())); ov = sum(a.intersection(b).area for i, a in enumerate(G.values()) for b in list(G.values())[i + 1:])
print("parents %.4f | children union %.4f | missing %.4f | extra %.4f | overlaps %.5f" % (parent.area, U.area, parent.difference(U).area, U.difference(parent).area, ov))
nsrc = M + "/niw/125/NIW060.ASC"
if os.path.exists(nsrc):
    ndst = EXP + "/NIW060_125_reduce237_draft.ASC"
    LN = N.load(nsrc); loc = N.locate_niw(LN); I = iwa_lib.parse_iwa(M + "/inwaters/125/IWA060.PRN"); changed = []; names = set(PARENTS.values())
    for e in list(loc):
        rs = [r[:4] for r in N.locate_niw(LN)[e]["ranges"]]
        ix = [i for i, r in enumerate(rs) if r[1] == -1.0 and r[2] in names]
        if not ix: continue
        i = ix[0]; g, r = loc[e]["refs"][0]; pts = I[g - 1][r - 1]["pts"]; poly = Polygon(pts).buffer(0)
        pt = poly.representative_point() if not poly.is_empty else Polygon(pts).convex_hull.representative_point()
        inside = [(k, nm, col) for k, nm, col, _, _ in CHILD if G[k].contains(pt)]; assert len(inside) == 1, (e, pt, inside)
        k, nm, col = inside[0]; a, b, oldn, oldc = rs[i]; print("island %d (%s) at %.2f,%.2f -> %s" % (e, oldn, pt.x, pt.y, nm))
        if nm == oldn and col == oldc: continue
        LN = N.set_ranges(LN, e, rs[:i] + [(a, T, oldn, oldc), (T, -1.0, nm, col)] + rs[i + 1:]); changed.append(e)
    print("NIW changed", changed)
    if changed: N.save(ndst, LN)
fig, ax = plt.subplots(figsize=(9, 7)); cols = {"KH": "#d0c070", "PN": "#70b050", "PS": "#90d070", "AR": "#f0b8e0", "BK": "#80a0d8"}
for key, name, col, _, _ in CHILD:
    g = G[key]
    for p in getattr(g, "geoms", [g]): ax.fill(*p.exterior.xy, color=cols[key], alpha=.8); ax.plot(*p.exterior.xy, color="k", lw=.5)
    q = max(getattr(g, "geoms", [g]), key=lambda p: p.area).representative_point(); ax.text(q.x, q.y, "#%d\n%s" % (lab[key], name.replace(" - ", "\n")), ha="center", fontsize=8)
for k in (35, 36):
    pts = PL[k]["points"]; ax.plot([p[0] for p in pts], [p[1] for p in pts], "r--", lw=1)
ax.set_xlim(60, 65); ax.set_ylim(35, 40); ax.set_aspect(1.27); plt.tight_layout(); plt.savefig(EXP + "/reduce237_125_060_preview.png", dpi=100)
