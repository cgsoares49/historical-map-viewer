r"""SE Boii (Senone) -> Rome at -237.4 (A 13099), along the user's border: POL 130/012 #868 (coast vertex C -> tile line) + POL 130/006 #89 (tile line -> vertex S on POL 63).
 - split CST 130/012 #139 at C=(12.29244,44.46406) (vertex 23 of 47): 139 keeps vertices 0..23, NEW #158 = vertices 23..46
 - split POL 130/006 #63 at S=(11.7493,44.2426) (vertex 12 of 18): 63 keeps 0..12, NEW #90 = 12..17
 - re-reference every user of the split segments (PAR 130/012 #1,#223,#405,#777,#807; PAR 130/006 #98,#99)
 - carve: parent ranges end -237.4; children inserted right under the parents: Boii N + Roman Republic S in each tile
Drafts -> exports/*_partition237_draft.*  (never writes C:\My stuff\mapper)."""
import sys, os, re, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper")
import export_polity_polygons as X
from par_pol_range_edit import load, save, par_set_ranges, par_insert_after, locate_par
from shapely.geometry import Polygon
from shapely.ops import unary_union
M = r"C:\My stuff\mapper"; EXP = r"C:\My stuff\ClaudeTest\mapper\exports"
XS = -237.4
C = (12.29244, 44.46406); S = (11.7493, 44.2426)

# ---------------------------------------------------------------- raw block split (POL / CST share the block format)
def blocks(lines):
    idx = [i for i, l in enumerate(lines) if l.decode("latin-1").strip()]; L = [lines[i].decode("latin-1").strip() for i in idx]; p = 0; n = int(L[p]); p += 1; out = {}
    for _ in range(n):
        h = idx[p]; hdr = L[p].split(); bi = int(hdr[1]) if len(hdr) > 1 else 1; p += 1
        nd_line = idx[p]; nd = int(L[p]); p += 1; rl = []
        for _ in range(nd): rl.append(idx[p]); p += 1
        pc_line = idx[p]; pc = int(L[p]); p += 1; pts = []
        for _ in range(pc):
            assert not L[p].startswith("["), "RLE point line not handled"; pts.append(idx[p]); p += 1
        out[bi] = dict(header=h, nd_line=nd_line, range_lines=rl, pc_line=pc_line, pts=pts)
    assert p == len(L)
    return out
def pt(line):
    t = [x for x in re.split(r"[\s,]+", line.decode("latin-1").strip()) if x]; return (float(t[0]), float(t[1]))
def split_block(lines, bi, vertex, newidx):
    """keep vertices 0..k of block bi, append NEW block newidx = vertices k..end (shared split vertex), header count bumped"""
    B = blocks(lines); b = B[bi]; ps = b["pts"]
    k = next(i for i, ln in enumerate(ps) if pt(lines[ln]) == vertex)
    assert max(B) + 1 == newidx, (max(B), newidx)
    keep = ps[:k + 1]; new_pts = [lines[ln] for ln in ps[k:]]
    new_block = [(" 1             %d " % newidx).encode()] + [lines[i] for i in range(b["nd_line"], b["range_lines"][-1] + 1)]
    new_block += [re.sub(rb"\d+", b"%d" % len(new_pts), lines[b["pc_line"]], count=1)] + new_pts
    out = list(lines)
    out[b["pc_line"]] = re.sub(rb"\d+", b"%d" % len(keep), lines[b["pc_line"]], count=1)
    drop = set(ps[k + 1:]); out = [l for i, l in enumerate(out) if i not in drop]
    first = [i for i, l in enumerate(out) if l.strip()][0]; cnt = int(out[first].decode("latin-1").strip())
    out[first] = re.sub(rb"\d+", b"%d" % (cnt + 1), out[first], count=1)
    return out + new_block, k, len(ps), len(new_pts)

# ---------------------------------------------------------------- PAR helpers
def refs_lines(lines, entry):
    loc = locate_par(lines)[entry]; idx = [i for i, l in enumerate(lines) if l.decode("latin-1").strip()]
    last_range_line = loc["ranges"][-1][4][2]; pos = idx.index(last_range_line) + 1; cnt_line = idx[pos]; n = int(float(lines[cnt_line].decode("latin-1").strip()))
    return cnt_line, idx[pos + 1: pos + 1 + n]
def par_replace_ref(lines, entry, old, new_refs):
    """replace the single ref line == old=(ref,flag) by new_refs lines; other lines verbatim; count line updated"""
    cl, rl = refs_lines(lines, entry); hit = [i for i in rl if tuple(int(x) for x in re.split(r"[\s,]+", lines[i].decode("latin-1").strip()) if x) == old]
    assert len(hit) == 1, (entry, old, len(hit)); i = hit[0]
    out = lines[:i] + [(b"   %d  ,  %d" % r) for r in new_refs] + lines[i + 1:]
    out[cl] = re.sub(rb"\d+", b"%d" % (len(rl) - 1 + len(new_refs)), out[cl], count=1); return out
def par_refs(lines, entry):
    cl, rl = refs_lines(lines, entry); return [tuple(int(x) for x in re.split(r"[\s,]+", lines[i].decode("latin-1").strip()) if x) for i in rl]

# ---------------------------------------------------------------- 1. CST 130/012 #139 split, POL 130/006 #63 split
cst_src = M + r"\coasts\130\CST012.PRN"; Lc = load(cst_src)
Lc2, kc, nc, nn = split_block(Lc, 139, C, 158); save(EXP + r"\CST012_130_partition237_draft.PRN", Lc2)
print("#139 => 139, 158 | %.5f %.5f | %d > %d & %d  (stored order: 139 = %s .. C, 158 = C .. %s)" % (C[0], C[1], nc, kc + 1, nn, pt(Lc[blocks(Lc)[139]["pts"][0]]), pt(Lc[blocks(Lc)[139]["pts"][-1]])))
pol6_src = M + r"\pols\130\POL006.PRN"; Lp = load(pol6_src)
Lp2, kp, npp, nq = split_block(Lp, 63, S, 90); save(EXP + r"\POL006_130_partition237_draft.PRN", Lp2)
print("#63 => 63, 90 | %.4f %.4f | %d > %d & %d  (stored order: 63 = (11.2717,44.7592) .. S, 90 = S .. (12.0,44.0559))" % (S[0], S[1], npp, kp + 1, nq))

# ---------------------------------------------------------------- 2. PAR 130/006
par6_src = M + r"\polareas\130\PAR006.ASC"; L6 = load(par6_src)
L6 = par_replace_ref(L6, 98, (1063, 0), [(1063, 0), (1090, 0)])           # Padanian (ended -266.5) keeps its ring: forward 63 then 90
L6 = par_replace_ref(L6, 99, (1063, 1), [(1090, 1), (1063, 1)])           # parent Boii: reversed traversal 90 then 63
rs = [(a, b, n, c) for a, b, n, c, _ in locate_par(L6)[99]["ranges"]]; assert rs[-1] == (-260.0, -1.0, "Celts - Boii", 3), rs
L6 = par_set_ranges(L6, 99, rs[:-1] + [(-260.0, XS, "Celts - Boii", 3)])
n6 = max(locate_par(L6)) + 1; a6, b6 = n6, n6 + 1
L6 = par_insert_after(L6, 99, a6, [(XS, -1.0, "Celts - Boii", 3)], [(1089, 0), (1063, 1), (1064, 0)])                  # N piece stays Boii
L6 = par_insert_after(L6, a6, b6, [(XS, -1.0, "Roman Republic", 0)], [(1090, 1), (1089, 1)])                              # S piece -> Rome
save(EXP + r"\PAR006_130_partition237_draft.ASC", L6)

# ---------------------------------------------------------------- 3. PAR 130/012
par12_src = M + r"\polareas\130\PAR012.ASC"; L12 = load(par12_src)
for e, f in ((1, 0), (223, 1), (405, 1), (777, 1), (807, 1)):
    L12 = par_replace_ref(L12, e, (139, f), [(139, 0), (158, 0)] if f == 0 else [(158, 1), (139, 1)])
rs = [(a, b, n, c) for a, b, n, c, _ in locate_par(L12)[807]["ranges"]]; assert rs[-1] == (-260.0, -1.0, "Celts - Boii", 3), rs
L12 = par_set_ranges(L12, 807, rs[:-1] + [(-260.0, XS, "Celts - Boii", 3)])
n12 = max(locate_par(L12)) + 1; a12, b12 = n12, n12 + 1
L12 = par_insert_after(L12, 807, a12, [(XS, -1.0, "Celts - Boii", 3)], [(1868, 1), (139, 1), (1335, 1)])
L12 = par_insert_after(L12, a12, b12, [(XS, -1.0, "Roman Republic", 0)], [(1784, 0), (1815, 1), (1813, 1), (158, 1), (1868, 0)])
save(EXP + r"\PAR012_130_partition237_draft.ASC", L12)
print("new PAR labels: 130/006 #%d Boii N, #%d Roman S (under #99) | 130/012 #%d Boii N, #%d Roman S (under #807)" % (a6, b6, a12, b12))

# ---------------------------------------------------------------- 4. verification
print("\n== verification")
def rd(p): return X.parse_cst_pol_full(X.read_lines(p))
cst_o, cst_n = rd(cst_src), rd(EXP + r"\CST012_130_partition237_draft.PRN"); pol6_o, pol6_n = rd(pol6_src), rd(EXP + r"\POL006_130_partition237_draft.PRN"); pol12 = rd(M + r"\pols\130\POL012.PRN")
for nm, o, n_, ks in (("CST012", cst_o, cst_n, (139,)), ("POL006", pol6_o, pol6_n, (63,))):
    ch = [k for k in o if o[k] != n_[k]]; new = [k for k in n_ if k not in o]
    print("%s: blocks %d -> %d | changed existing %s (expected %s) | new %s | split pieces re-join exactly: %s" % (nm, len(o), len(n_), ch, list(ks), [(k, n_[k]["dateRanges"], len(n_[k]["points"])) for k in new], (n_[ks[0]]["points"] + n_[new[0]]["points"][1:]) == o[ks[0]]["points"]))
    raw = open(EXP + (r"\CST012_130_partition237_draft.PRN" if nm == "CST012" else r"\POL006_130_partition237_draft.PRN"), "rb").read(); print("   bareLF %d last byte %d" % (raw.count(b"\n") - raw.count(b"\r\n"), raw[-1]))
P6o, P6n = X.parse_par_full(X.read_lines(par6_src)), X.parse_par_full(X.read_lines(EXP + r"\PAR006_130_partition237_draft.ASC")); P12o, P12n = X.parse_par_full(X.read_lines(par12_src)), X.parse_par_full(X.read_lines(EXP + r"\PAR012_130_partition237_draft.ASC"))
def ringpoly(e, cst, pol):
    rg, h = X.build_combined_ring(e["polyRefs"], cst, pol); return X.ring_to_polygon(rg, [0]).buffer(0)
def sd(a, b): return a.symmetric_difference(b).area * 111.32 * 111.32 * 0.72
cst12_old = rd(cst_src);
def bym(P): return {e["entryIndex"]: e for e in P}
b6o, b6n, b12o, b12n = bym(P6o), bym(P6n), bym(P12o), bym(P12n)
print("PAR 130/006: %d -> %d | changed existing %s" % (len(P6o), len(P6n), [k for k in b6o if b6o[k] != b6n[k]]))
print("PAR 130/012: %d -> %d | changed existing %s" % (len(P12o), len(P12n), [k for k in b12o if b12o[k] != b12n[k]]))
for tag, bo, bn, cst_a, cst_b, pol_a, pol_b, ents in (("130/006", b6o, b6n, cst_o, cst_o, pol6_o, pol6_n, (98, 99)), ("130/012", b12o, b12n, cst_o, cst_n, pol12, pol12, (1, 223, 405, 777, 807))):
    for e in ents:
        A = ringpoly(bo[e], cst_a, pol_a); B = ringpoly(bn[e], cst_b, pol_b)
        print("   %s #%d ring identical after split-reref: symdiff %.4f km2 (area %.0f km2)" % (tag, e, sd(A, B), A.area * 111.32 * 111.32 * 0.72))
# carve: N + S = parent, no overlap
for tag, par, nN, nS, bn, cst_b, pol_b in (("130/006", 99, a6, b6, b6n, cst_o, pol6_n), ("130/012", 807, a12, b12, b12n, cst_n, pol12)):
    Pp = ringpoly(bn[par], cst_b, pol_b); N = ringpoly(bn[nN], cst_b, pol_b); Sx = ringpoly(bn[nS], cst_b, pol_b)
    k2 = 111.32 * 111.32 * 0.72
    print("   %s carve: parent %.0f km2 = N %.0f + S %.0f (sum %.0f) | symdiff(parent, N+S) %.4f km2 | N x S overlap %.4f km2 | N valid %s S valid %s | S refs %s" % (tag, Pp.area * k2, N.area * k2, Sx.area * k2, (N.area + Sx.area) * k2, sd(Pp, unary_union([N, Sx])), N.intersection(Sx).area * k2, N.is_valid, Sx.is_valid, bn[nS]["polyRefs"]))
for tag, bn, n in (("130/006", b6n, (a6, b6)), ("130/012", b12n, (a12, b12))):
    for e in n: print("   %s #%d %s refs %s" % (tag, e, [(r["from"], r["to"], r["name"], r["colorIndex"]) for r in bn[e]["dateRanges"]], bn[e]["polyRefs"]))
for tag, bn, e in (("130/006", b6n, 99), ("130/012", b12n, 807)): print("   %s parent #%d ranges %s" % (tag, e, [(r["from"], r["to"], r["name"], r["colorIndex"]) for r in bn[e]["dateRanges"]]))
for nm, p in (("PAR006", EXP + r"\PAR006_130_partition237_draft.ASC"), ("PAR012", EXP + r"\PAR012_130_partition237_draft.ASC")):
    raw = open(p, "rb").read(); print("%s: bareLF %d last byte %d" % (nm, raw.count(b"\n") - raw.count(b"\r\n"), raw[-1]))
import pickle; pickle.dump({"a6": a6, "b6": b6, "a12": a12, "b12": b12}, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "boii_partition_labels.pkl"), "wb"))
