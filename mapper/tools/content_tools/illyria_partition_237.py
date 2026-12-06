r"""K13104 Agron's kingdom at -237.5, along the user's borders POL 130/012 #869 (Cetina coast vertex -> 18.0E) + POL 130/018 #370 (18.0E -> vertex 8 of POL 188).
 - split CST 130/012 #140 at the Cetina vertex (16.69281,43.44284) (vertex 351 of 485): 140 keeps 0..351, NEW #159 = 351..484
 - split POL 130/018 #188 at its vertex 8 (18.9271,42.6991): 188 keeps 0..8, NEW #371 = 8..28
 - re-reference all users; carve Illyrioi #844 (130/012): parent ends -237.5, children N Illyrioi + S Illyrian Kingdom under it
 - 130/018: NEW W piece 'Illyrian Kingdom' (POL 370 + 188a + CST 2); Ardiaei #209 and Macedonia #257 become 'Illyrian Kingdom' at -237.5
 - POL windows: 188a, 185, 194 end -237.5 (internal); 186, 116 reopen -237.5..-1.0
Drafts -> exports/*_illyria237_draft.*  (never writes C:\My stuff\mapper)."""
import sys, os, re, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper")
import export_polity_polygons as X
from par_pol_range_edit import load, save, par_set_ranges, pol_set_ranges, par_insert_after, locate_par, locate_pol
from shapely.ops import unary_union
M = r"C:\My stuff\mapper"; EXP = r"C:\My stuff\ClaudeTest\mapper\exports"; XS = -237.5
CET = (16.69281, 43.44284); V188 = (18.9271, 42.6991)
def rd(p): return X.parse_cst_pol_full(X.read_lines(p))
def sanity(path, tag):
    L = X.read_lines(path); h = int(L[0]); L2 = list(L); L2[0] = str(h + 50); E = X.parse_par_full(L2)
    c = collections.Counter(e["entryIndex"] for e in E); d = [k for k, v in c.items() if v > 1]
    print("   SANITY %s: header %d, parsed %d, unparsed tail %d, duplicate labels %s, max label %d" % (tag, h, len(E), len(E) - h, d, max(c))); assert not d and len(E) == h
def blocks(lines):
    idx = [i for i, l in enumerate(lines) if l.decode("latin-1").strip()]; L = [lines[i].decode("latin-1").strip() for i in idx]; p = 0; n = int(L[p]); p += 1; out = {}
    for _ in range(n):
        h = idx[p]; hdr = L[p].split(); bi = int(hdr[1]) if len(hdr) > 1 else 1; p += 1
        nd_line = idx[p]; nd = int(L[p]); p += 1; rl = []
        for _ in range(nd): rl.append(idx[p]); p += 1
        pc_line = idx[p]; pc = int(L[p]); p += 1; pts = []
        for _ in range(pc):
            assert not L[p].startswith("["), "RLE"; pts.append(idx[p]); p += 1
        out[bi] = dict(header=h, nd_line=nd_line, range_lines=rl, pc_line=pc_line, pts=pts)
    assert p == len(L); return out
def pt(line):
    t = [x for x in re.split(r"[\s,]+", line.decode("latin-1").strip()) if x]; return (float(t[0]), float(t[1]))
def split_block(lines, bi, vertex, newidx):
    B = blocks(lines); b = B[bi]; ps = b["pts"]
    k = next(i for i, ln in enumerate(ps) if pt(lines[ln]) == vertex); assert max(B) + 1 == newidx, (max(B), newidx)
    keep = ps[:k + 1]; new_pts = [lines[ln] for ln in ps[k:]]
    new_block = [(" 1             %d " % newidx).encode()] + [lines[i] for i in range(b["nd_line"], b["range_lines"][-1] + 1)]
    new_block += [re.sub(rb"\d+", b"%d" % len(new_pts), lines[b["pc_line"]], count=1)] + new_pts
    out = list(lines); out[b["pc_line"]] = re.sub(rb"\d+", b"%d" % len(keep), lines[b["pc_line"]], count=1)
    drop = set(ps[k + 1:]); out = [l for i, l in enumerate(out) if i not in drop]
    first = [i for i, l in enumerate(out) if l.strip()][0]; cnt = int(out[first].decode("latin-1").strip()); out[first] = re.sub(rb"\d+", b"%d" % (cnt + 1), out[first], count=1)
    return out + new_block, k, len(ps), len(new_pts)
def refs_lines(lines, entry):
    loc = locate_par(lines)[entry]; idx = [i for i, l in enumerate(lines) if l.decode("latin-1").strip()]
    pos = idx.index(loc["ranges"][-1][4][2]) + 1; cl = idx[pos]; n = int(float(lines[cl].decode("latin-1").strip())); return cl, idx[pos + 1: pos + 1 + n]
def par_replace_ref(lines, entry, old, new_refs):
    cl, rl = refs_lines(lines, entry); hit = [i for i in rl if tuple(int(x) for x in re.split(r"[\s,]+", lines[i].decode("latin-1").strip()) if x) == old]
    assert len(hit) == 1, (entry, old, len(hit)); i = hit[0]
    out = lines[:i] + [(b"   %d  ,  %d" % r) for r in new_refs] + lines[i + 1:]; out[cl] = re.sub(rb"\d+", b"%d" % (len(rl) - 1 + len(new_refs)), out[cl], count=1); return out
def ranges(L, e): return [(a, b, n, c) for a, b, n, c, _ in locate_par(L)[e]["ranges"]]
def pranges(L, p): return [(a, b) for a, b, _ in locate_pol(L)[p]["ranges"]]
srcs = dict(cst12=M + r"\coasts\130\CST012.PRN", pol18=M + r"\pols\130\POL018.PRN", par12=M + r"\polareas\130\PAR012.ASC", par18=M + r"\polareas\130\PAR018.ASC")
print("canonical sanity"); sanity(srcs["par12"], "PAR 130/012"); sanity(srcs["par18"], "PAR 130/018")
out = {k: EXP + "\\" + {"cst12": "CST012", "pol18": "POL018", "par12": "PAR012", "par18": "PAR018"}[k] + "_130_illyria237_draft." + ("PRN" if k[:3] in ("cst", "pol") else "ASC") for k in srcs}
for p in out.values(): assert not os.path.exists(p), p
# 1. splits
Lc = load(srcs["cst12"]); Lc2, kc, nc, nn = split_block(Lc, 140, CET, 159); save(out["cst12"], Lc2)
print("CST #140 => 140, 159 | %.5f %.5f | %d > %d & %d" % (CET[0], CET[1], nc, kc + 1, nn))
Lp = load(srcs["pol18"]); Lp2, kp, npp, nq = split_block(Lp, 188, V188, 371)
Lp2 = pol_set_ranges(Lp2, 188, [(-9998.0, -9997.0), (-650.1, -500.1), (-429.1, XS)])        # 188a (W part) internal after -237.5
Lp2 = pol_set_ranges(Lp2, 185, [(-9998.0, -9997.0), (-650.1, XS)])
Lp2 = pol_set_ranges(Lp2, 194, [(-9998.0, -9997.0), (-429.1, -358.5), (-346.5, XS)])
Lp2 = pol_set_ranges(Lp2, 186, pranges(Lp2, 186) + [(XS, -1.0)])
Lp2 = pol_set_ranges(Lp2, 116, pranges(Lp2, 116) + [(XS, -1.0)])
save(out["pol18"], Lp2)
print("POL #188 => 188, 371 | %.4f %.4f | %d > %d & %d" % (V188[0], V188[1], npp, kp + 1, nq))
# 2. PAR 130/012
L12 = load(srcs["par12"])
for e in (4, 117, 844): L12 = par_replace_ref(L12, e, (140, 1), [(159, 1), (140, 1)])
rs = ranges(L12, 844); assert rs == [(-500.1, -1.0, "Illyrioi", 0)], rs
L12 = par_set_ranges(L12, 844, [(-500.1, XS, "Illyrioi", 0)])
n = max(locate_par(L12)) + 1; aN, aS = n, n + 1
L12 = par_insert_after(L12, 844, aN, [(XS, -1.0, "Illyrioi", 0)], [(1379, 0), (140, 0), (1869, 0), (18, 45)])
L12 = par_insert_after(L12, aN, aS, [(XS, -1.0, "Illyrian Kingdom", 0)], [(1869, 1), (159, 0), (120, 0), (23, 0)])
save(out["par12"], L12)
# 3. PAR 130/018
L18 = load(srcs["par18"])
for e in (157, 209): L18 = par_replace_ref(L18, e, (1188, 1), [(1371, 1), (1188, 1)])
rs = ranges(L18, 209); assert rs[-1] == (-317.5, -1.0, "Ardiaei", 0), rs[-1]; L18 = par_set_ranges(L18, 209, rs[:-1] + [(-317.5, XS, "Ardiaei", 0), (XS, -1.0, "Illyrian Kingdom", 0)])
rs = ranges(L18, 257); assert rs[-1] == (-255.5, -1.0, "Kingdom of Macedonia", 0), rs[-1]; L18 = par_set_ranges(L18, 257, rs[:-1] + [(-255.5, XS, "Kingdom of Macedonia", 0), (XS, -1.0, "Illyrian Kingdom", 0)])
w = max(locate_par(L18)) + 1
L18 = par_insert_after(L18, 209, w, [(XS, -1.0, "Illyrian Kingdom", 0)], [(1370, 0), (1188, 1), (2, 1)])
save(out["par18"], L18)
print("new PAR labels: 130/012 N Illyrioi #%d, S Illyrian Kingdom #%d (under #844) | 130/018 W piece Illyrian Kingdom #%d (under #209)" % (aN, aS, w))
# 4. verification
print("\n== verification")
for k in ("par12", "par18"): print(k); sanity(out[k], "draft")
cst_o, cst_n = rd(srcs["cst12"]), rd(out["cst12"]); pol_o, pol_n = rd(srcs["pol18"]), rd(out["pol18"]); pol12 = rd(M + r"\pols\130\POL012.PRN"); cst18 = rd(M + r"\coasts\130\CST018.PRN")
print("CST012 blocks %d -> %d | changed existing %s | split re-joins exactly %s" % (len(cst_o), len(cst_n), [k for k in cst_o if cst_o[k] != cst_n[k]], cst_n[140]["points"] + cst_n[159]["points"][1:] == cst_o[140]["points"]))
print("POL018 blocks %d -> %d | changed existing %s (expected 116,185,186,188,194) | split re-joins exactly %s" % (len(pol_o), len(pol_n), [k for k in pol_o if pol_o[k] != pol_n[k]], pol_n[188]["points"] + pol_n[371]["points"][1:] == pol_o[188]["points"]))
for k in (116, 185, 186, 188, 194, 371, 370): print("   POL %d windows %s" % (k, pol_n[k]["dateRanges"]))
for k in out.values():
    raw = open(k, "rb").read(); assert raw.endswith(b"\r\n\x1a") and raw.count(b"\n") == raw.count(b"\r\n"), k
P12o, P12n = X.parse_par_full(X.read_lines(srcs["par12"])), X.parse_par_full(X.read_lines(out["par12"])); P18o, P18n = X.parse_par_full(X.read_lines(srcs["par18"])), X.parse_par_full(X.read_lines(out["par18"]))
b12o, b12n, b18o, b18n = ({e["entryIndex"]: e for e in P}for P in (P12o, P12n, P18o, P18n))
print("PAR 130/012 %d -> %d | changed existing %s" % (len(P12o), len(P12n), [k for k in b12o if b12o[k] != b12n[k]]))
print("PAR 130/018 %d -> %d | changed existing %s" % (len(P18o), len(P18n), [k for k in b18o if b18o[k] != b18n[k]]))
def rp(e, cst, pol):
    rg, h = X.build_combined_ring(e["polyRefs"], cst, pol); return X.ring_to_polygon(rg, [0]).buffer(0)
K2 = 111.32 * 111.32 * 0.72
def sd(a, b): return a.symmetric_difference(b).area * K2
for e in (4, 117, 844): print("   012 #%d ring identical after split-reref: symdiff %.4f km2 (area %.0f)" % (e, sd(rp(b12o[e], cst_o, pol12), rp(b12n[e], cst_n, pol12)), rp(b12o[e], cst_o, pol12).area * K2))
for e in (157, 209): print("   018 #%d ring identical after split-reref: symdiff %.4f km2 (area %.0f)" % (e, sd(rp(b18o[e], cst18, pol_o), rp(b18n[e], cst18, pol_n)), rp(b18o[e], cst18, pol_o).area * K2))
Pp = rp(b12o[844], cst_o, pol12); N = rp(b12n[aN], cst_n, pol12); S = rp(b12n[aS], cst_n, pol12)
print("   012 carve: parent %.0f = N %.0f + S %.0f (sum %.0f) | symdiff(parent,N+S) %.4f | N x S overlap %.4f | valid N %s S %s" % (Pp.area * K2, N.area * K2, S.area * K2, (N.area + S.area) * K2, sd(Pp, unary_union([N, S])), N.intersection(S).area * K2, N.is_valid, S.is_valid))
W = rp(b18n[w], cst18, pol_n); A = rp(b18n[209], cst18, pol_n)
print("   018 W piece: area %.0f km2 valid %s | overlap with Ardiaei %.4f km2 | bounds %s" % (W.area * K2, W.is_valid, W.intersection(A).area * K2, tuple(round(v, 3) for v in W.bounds)))
for tag, bn, es in (("012", b12n, (844, aN, aS)), ("018", b18n, (209, 257, w))):
    for e in es: print("   %s #%d %s refs %s" % (tag, e, [(r["from"], r["to"], r["name"], r["colorIndex"]) for r in bn[e]["dateRanges"]][-3:], bn[e]["polyRefs"]))
import pickle; pickle.dump({"aN": aN, "aS": aS, "w": w}, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "illyria_partition_labels.pkl"), "wb"))
