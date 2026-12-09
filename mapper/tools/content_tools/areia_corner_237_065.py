r"""-237.5, tile 125/065: the SW corner goes to Seleucid Kingdom - Drangiana and Areia along the user's new POL 51
(65,35.4875)->(66.4435,35.0). POL 19 (old Baktria/Margiana border, ended -323.4) weaves across POL 51 three times, so rather than
split it, the two Greco-Bactrian pieces #22 and #51 (separated only by POL 19) are re-made as ONE entry whose ring leaves POL 19 out. Drafts only."""
import par_pol_range_edit as P
import niw_lib as N
import iwa_lib, os
X = P.X
from shapely.geometry import Polygon
from shapely.ops import unary_union
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
M = "C:/My stuff/mapper"; EXP = "C:/My stuff/ClaudeTest/mapper/exports"; T = -237.5
AREIA = "Seleucid Kingdom - Drangiana and Areia"; GB = "Greco-Bactrian Kingdom"
CHILD = [("BK", GB, 0, [(1022, 0), (1021, 0), (1049, 0), (1051, 1)], 51),
         ("AR", AREIA, 8, [(1051, 0), (65, 35)], "BK")]
PARENTS = {22: GB, 51: GB}
src = M + "/polareas/125/PAR065.ASC"; dst = EXP + "/PAR065_125_areia237_draft.ASC"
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
assert len(B) == n + 2 and all(Bm[a["entryIndex"]] == a for a in A if a["entryIndex"] not in PARENTS)
d = open(dst, "rb").read(); print("PAR %d -> %d | new %s | bare LF %d | ends ok %s" % (n, len(B), lab, d.count(b"\n") - d.count(b"\r\n"), d.endswith(b"\r\n\x1a")))
print("file order tail:", [e["entryIndex"] for e in B][-8:], "| after 51:", [e["entryIndex"] for e in B][[e["entryIndex"] for e in B].index(51):][:4])
tile = X.load_tile("125", "065"); C, PL = tile["cst_by_index"], tile["pol_by_index"]; rl = [0]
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
        tile_edge = (abs(e_[0] - s2[0]) < 1e-3 and e_[0] in (65, 70)) or (abs(e_[1] - s2[1]) < 1e-3 and e_[1] in (35, 40))
        if dist > .01 and "lit" not in (r, r2) and not tile_edge: gaps.append((r, r2, round(dist, 3), e_, s2))
    print("#%d %-40s | valid %s | area %.4f | gaps %s" % (lab[key], name + " (" + key + ")", raw.is_valid, g.area, gaps))
for e, g in gp.items(): print("parent #%d area %.4f" % (e, g.area))
U = unary_union(list(G.values())); ov = sum(a.intersection(b).area for i, a in enumerate(G.values()) for b in list(G.values())[i + 1:])
print("parents %.4f | children union %.4f | missing %.4f | extra %.4f | overlaps %.5f | corner to Areia %.4f" % (parent.area, U.area, parent.difference(U).area, U.difference(parent).area, ov, G["AR"].area))
nsrc = M + "/niw/125/NIW065.ASC"
if os.path.exists(nsrc):
    ndst = EXP + "/NIW065_125_areia237_draft.ASC"
    LN = N.load(nsrc); loc = N.locate_niw(LN); I = iwa_lib.parse_iwa(M + "/inwaters/125/IWA065.PRN"); changed = []; names = set(PARENTS.values())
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
    if changed: N.save(ndst, LN)
fig, ax = plt.subplots(figsize=(8, 8)); cols = {"BK": "#80a0d8", "AR": "#f0b8e0"}
for key, name, col, _, _ in CHILD:
    g = G[key]
    for p in getattr(g, "geoms", [g]): ax.fill(*p.exterior.xy, color=cols[key], alpha=.8); ax.plot(*p.exterior.xy, color="k", lw=.5)
pts = PL[19]["points"]; ax.plot([p[0] for p in pts], [p[1] for p in pts], "r--", lw=1)
ax.set_xlim(65, 70); ax.set_ylim(35, 40); ax.set_aspect(1.27); plt.tight_layout(); plt.savefig(EXP + "/areia237_125_065_preview.png", dpi=100)
