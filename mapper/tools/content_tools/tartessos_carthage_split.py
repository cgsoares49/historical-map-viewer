r"""-234.4: Andalusia passes from Tartessos to Carthage (Hamilcar). Tiles 125/350 + 125/355.
Border = exports/tartessos_carthage_border_v2.txt (user's own 19 vertices from 'tartessos_carthage cgs.txt' + crest continuation),
joined to the outline at CST350 #39 vertex 60 (head of the Guadalquivir inlet) and at POL355 #16 vertex 42 (near Andujar); it crosses the
tile line at lon -5.0.
  CST350 #39 => 39, 69 (at vertex 60); POL355 #16 => 16, 29 (at vertex 42); POL350 #26 (my own v1 test border, unreferenced) is REPLACED by border A;
  POL355 #30 = border B.  PAR350: #48 ends -234.4, children Carthage - Andalusia + Tartessos right under it; #39 (Carteia), #44-46 -> Carthage - Andalusia;
  CST39 re-referenced in #17, #30, #49.  PAR355: #37 ends -234.4, children; POL16 re-referenced.
Drafts -> exports/*_tartessos234_draft.*  (never writes C:\My stuff\mapper)."""
import sys, os, re, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper")
import export_polity_polygons as X
import par_pol_range_edit as E
from par_pol_range_edit import load, save, par_set_ranges, par_insert_after, _fmt_pol_range
from shapely.geometry import Point, LineString
M = r"C:\My stuff\mapper"; EXP = r"C:\My stuff\ClaudeTest\mapper\exports"; XS = -234.4; NEWNAME, NEWCOL = "Carthage - Andalusia", 66
dec = lambda b: b.decode("latin-1").strip()
def nums(b): return [x for x in re.split(r"[\s,]+", dec(b)) if x]

# ---- tolerant locate_par (PAR350 has two entries labelled 39): duplicates get key label + 10000*k
_orig = E.locate_par
def locate_par(lines):
    idx = E._nonblank(lines); L = [E._dec(lines[i]).strip() for i in idx]
    p = 0; n = int(L[p]); p += 1; out = {}
    for _ in range(n):
        start = idx[p]; entry = int(L[p]); p += 1; atype = int(L[p]); p += 1
        nr_line = idx[p]; nr = int(L[p]); p += 1; ranges = []
        for _ in range(nr):
            frm, to = X.parse_date_range(L[p]); l1 = idx[p]; p += 1
            name = L[p]; l2 = idx[p]; p += 1; col = int(L[p]); l3 = idx[p]; p += 1
            ranges.append((frm, to, name, col, (l1, l2, l3)))
        nrefs = float(L[p]); p += 1
        p += 1 if nrefs < 0 else int(nrefs)
        k = entry
        while k in out: k += 10000
        out[k] = dict(start=start, nr_line=nr_line, ranges=ranges, atype=atype, end=idx[p - 1])
    return out
E.locate_par = locate_par
maxlabel = lambda lines: max(k % 10000 for k in locate_par(lines))

def blocks(lines):
    idx = [i for i, l in enumerate(lines) if dec(l)]; p = 1; out = {}
    for _ in range(int(dec(lines[idx[0]]))):
        h = idx[p]; bi = int(nums(lines[h])[1]); p += 1
        nd = int(dec(lines[idx[p]])); p += 1; rl = idx[p:p + nd]; p += nd
        pc_line = idx[p]; pc = int(dec(lines[pc_line])); p += 1
        pts = idx[p:p + pc]; p += pc; assert not any(dec(lines[i]).startswith("[") for i in pts)
        out[bi] = dict(header=h, range_lines=rl, nd_line=idx[idx.index(h) + 1], pc_line=pc_line, pts=pts)
    assert p == len(idx)
    return out
def count(line, n): return re.sub(rb"\d+", b"%d" % n, line, count=1)
def bump(out, d=1):
    first = next(i for i, l in enumerate(out) if dec(l)); out[first] = count(out[first], int(dec(out[first])) + d)
def split(lines, bi, k, new):
    B = blocks(lines); b = B[bi]; ps = b["pts"]; assert max(B) + 1 == new, (max(B), new)
    new_pts = [lines[i] for i in ps[k:]]
    block = [(" 1             %d " % new).encode()] + lines[b["nd_line"]:b["range_lines"][-1] + 1] + [count(lines[b["pc_line"]], len(new_pts))] + new_pts
    out = list(lines); out[b["pc_line"]] = count(out[b["pc_line"]], k + 1)
    drop = set(ps[k + 1:]); out = [l for i, l in enumerate(out) if i not in drop]; bump(out)
    return out + block
def drop_last_block(lines, bi):
    B = blocks(lines); assert bi == max(B); b = B[bi]
    out = lines[:b["header"]] + lines[b["pts"][-1] + 1:]; bump(out, -1); return out
def vert(lines, bi, k):
    i = blocks(lines)[bi]["pts"][k]; t = nums(lines[i]); return (float(t[0]), float(t[1])), lines[i]
def pt(x, y): return ("%.4f , %.4f" % (x, y)).encode()
def new_border(lines, new, first_line, mids, last_line):
    assert max(blocks(lines)) + 1 == new, (max(blocks(lines)), new)
    pts = [first_line] + mids + [last_line]
    out = list(lines); bump(out)
    return out + [(" 1             %d " % new).encode(), b" 2 ", _fmt_pol_range(-9998.0, -9997.0), _fmt_pol_range(XS, -1.0), b" %d " % len(pts)] + pts

# ------------------------------------------------------------- border vertices
V = [tuple(map(float, l.replace(",", " ").split())) for l in open(EXP + r"\tartessos_carthage_border_v2.txt").read().split("\n")[1:] if l.strip()]
assert len(V) == 52
cross = None
for a, b in zip(V, V[1:]):
    if (a[0] + 5.0) * (b[0] + 5.0) < 0:
        t = (-5.0 - a[0]) / (b[0] - a[0]); cross = (-5.0, round(a[1] + t * (b[1] - a[1]), 4)); ia = V.index(b); break
assert cross, "no -5.0 crossing"
west = [v for v in V[:ia]]; east = [v for v in V[ia:-1]]      # drop v2's last vertex: replaced by the exact outline vertex

# ------------------------------------------------------------- CST350 / POL350 / POL355
cst_src = M + r"\coasts\125\CST350.PRN"; p350_src = M + r"\pols\125\POL350.PRN"; p355_src = M + r"\pols\125\POL355.PRN"
cst_out = EXP + r"\CST350_125_tartessos234_draft.PRN"; p350_out = EXP + r"\POL350_125_tartessos234_draft.PRN"; p355_out = EXP + r"\POL355_125_tartessos234_draft.PRN"
C = load(cst_src); (ax, ay), aline = vert(C, 39, 60); assert (ax, ay) == (-5.9733, 37.4158), (ax, ay)
C2 = split(C, 39, 60, 69); save(cst_out, C2)

P5 = load(p355_src); (ex_, ey_), eline = vert(P5, 16, 42); assert (ex_, ey_) == (-4.2206, 38.2969), (ex_, ey_)
P5 = split(P5, 16, 42, 29)
P5 = new_border(P5, 30, pt(*cross), [pt(*v) for v in east], eline); save(p355_out, P5)

P3 = load(p350_src)
v1 = [tuple(map(float, l.replace(",", " ").split())) for l in open(EXP + r"\tartessos_carthage_border.txt").read().split("\n")[1:] if l.strip()]
assert [tuple(round(c, 4) for c in vert(P3, 26, k)[0]) for k in range(94)] == v1, "POL350 #26 is no longer my v1 test border"
P3 = drop_last_block(P3, 26)
P3 = new_border(P3, 26, aline, [pt(*v) for v in west], pt(*cross)); save(p350_out, P3)

# ------------------------------------------------------------- PAR
def refs_lines(lines, e):
    last = locate_par(lines)[e]["ranges"][-1][4][2]; idx = [i for i, l in enumerate(lines) if dec(l)]
    pos = idx.index(last) + 1; n = int(float(dec(lines[idx[pos]]))); return idx[pos], idx[pos + 1:pos + 1 + n]
def refs(lines, e): return [tuple(int(x) for x in nums(lines[i])) for i in refs_lines(lines, e)[1]]
def set_refs(lines, e, new):
    cl, rl = refs_lines(lines, e)
    pool = {}                                           # keep every unchanged reference line byte-for-byte; new ones copy the file's own trailing-space style
    for i in rl: pool.setdefault(tuple(int(x) for x in nums(lines[i])), []).append(lines[i])
    tail = b" " if lines[rl[0]].endswith(b" ") else b""
    body = [pool[r].pop(0) if pool.get(r) else b"   %d  ,  %d" % r + tail for r in new]
    return lines[:cl] + [count(lines[cl], len(new))] + lines[cl + 1:rl[0]] + body + lines[rl[-1] + 1:]
def rng(lines, e): return [(a, b, n, c) for a, b, n, c, _ in locate_par(lines)[e]["ranges"]]
def key_of(lines, name):
    ks = [k for k, v in locate_par(lines).items() if v["ranges"][-1][2] == name]; assert len(ks) == 1, ks; return ks[0]

par350_src = M + r"\polareas\125\PAR350.ASC"; par355_src = M + r"\polareas\125\PAR355.ASC"
par350_out = EXP + r"\PAR350_125_tartessos234_draft.ASC"; par355_out = EXP + r"\PAR355_125_tartessos234_draft.ASC"
# ---- tile 350
P = load(par350_src)
R48 = refs(P, 48); assert R48 == [(47, 1), (1016, 1), (31, 1), (49, 1), (51, 1), (39, 1), (37, 1), (32, 1), (11, 0), (1018, 0), (13, 1), (14, 1), (53, 1), (1015, 0)], R48
for e in (17, 30, 48, 49):                                       # every entry that uses CST39 must now list both halves
    r = refs(P, e); i = r.index((39, 1)); P = set_refs(P, e, r[:i] + [(69, 1), (39, 1)] + r[i + 1:])
assert rng(P, 48) == [(-600.0, -1.0, "Tartessos", 0)]
P = par_set_ranges(P, 48, [(-600.0, XS, "Tartessos", 0)])
n = maxlabel(P); C350, T350 = n + 1, n + 2
P = par_insert_after(P, 48, C350, [(XS, -1.0, NEWNAME, NEWCOL)], [(47, 1), (1016, 1), (31, 1), (49, 1), (51, 1), (69, 1), (1026, 0)])
P = par_insert_after(P, C350, T350, [(XS, -1.0, "Tartessos", 0)], [(1026, 1), (39, 1), (37, 1), (32, 1), (11, 0), (1018, 0), (13, 1), (14, 1), (53, 1), (1015, 0)])
carteia = key_of(P, "Tartessos") if False else [k for k, v in locate_par(P).items() if v["ranges"][0][2] == "Carthage - Carteia"]; assert len(carteia) == 1; carteia = carteia[0]
r = rng(P, carteia); assert r[-1] == (-240.1, -1.0, "Tartessos", 0), r
P = par_set_ranges(P, carteia, r[:-1] + [(-240.1, XS, "Tartessos", 0), (XS, -1.0, NEWNAME, NEWCOL)])
for e in (44, 45, 46):                                           # small Tartessos blobs inside the Carthage side
    r = rng(P, e); assert r[-1] == (-1000.0, -100.0, "Tartessos", 0), (e, r)
    P = par_set_ranges(P, e, r[:-1] + [(-1000.0, XS, "Tartessos", 0), (XS, -100.0, NEWNAME, NEWCOL)])
save(par350_out, P)
# ---- tile 355
Q = load(par355_src)
R37 = refs(Q, 37); assert R37 == [(1, 0), (1022, 0), (1024, 0), (20, 0), (1019, 1), (1017, 1), (1016, 1), (1015, 1), (1014, 1)], R37
assert not [e for e in locate_par(Q) if e != 37 and (1016, 1) in refs(Q, e) or (1016, 0) in refs(Q, e)], "POL16 used elsewhere"
Q = set_refs(Q, 37, R37[:6] + [(1029, 1), (1016, 1)] + R37[7:])
assert rng(Q, 37) == [(-600.0, -1.0, "Tartessos", 0)]
Q = par_set_ranges(Q, 37, [(-600.0, XS, "Tartessos", 0)])
n = maxlabel(Q); C355, T355 = n + 1, n + 2
Q = par_insert_after(Q, 37, C355, [(XS, -1.0, NEWNAME, NEWCOL)], [(1, 0), (1022, 0), (1024, 0), (20, 0), (1019, 1), (1017, 1), (1029, 1), (1030, 1)])
Q = par_insert_after(Q, C355, T355, [(XS, -1.0, "Tartessos", 0)], [(1030, 0), (1016, 1), (1015, 1), (1014, 1)])
save(par355_out, Q)

# ------------------------------------------------------------- verify
rd = lambda p: X.parse_cst_pol_full(X.read_lines(p))
co, cn = rd(cst_src), rd(cst_out); p3o, p3n = rd(p350_src), rd(p350_out); p5o, p5n = rd(p355_src), rd(p355_out); cst355 = rd(M + r"\coasts\125\CST355.PRN")
print("CST350 %d -> %d | changed %s | new %s" % (len(co), len(cn), [k for k in co if co[k] != cn[k]], sorted(k for k in cn if k not in co)))
print("  CST39 rejoin", cn[39]["points"] + cn[69]["points"][1:] == co[39]["points"], len(cn[39]["points"]), len(cn[69]["points"]), cn[69]["dateRanges"])
print("POL350 %d -> %d | changed %s | new %s" % (len(p3o), len(p3n), [k for k in p3o if p3o[k] != p3n[k]], sorted(k for k in p3n if k not in p3o)), "| POL26 pts", len(p3n[26]["points"]), p3n[26]["dateRanges"])
print("POL355 %d -> %d | changed %s | new %s" % (len(p5o), len(p5n), [k for k in p5o if p5o[k] != p5n[k]], sorted(k for k in p5n if k not in p5o)))
print("  POL16 rejoin", p5n[16]["points"] + p5n[29]["points"][1:] == p5o[16]["points"], len(p5n[16]["points"]), len(p5n[29]["points"]), "| border B", len(p5n[30]["points"]), p5n[30]["dateRanges"])
print("  border A ends", p3n[26]["points"][-1], "border B starts", p5n[30]["points"][0], "| A starts", p3n[26]["points"][0], "B ends", p5n[30]["points"][-1])
def pars(p): return X.parse_par_full(X.read_lines(p))
K = 111.32 * 111.32 * 0.79
def poly(e, cst, pol):
    r_, h = X.build_combined_ring(e["polyRefs"], cst, pol); return X.ring_to_polygon(r_, [0])
for tag, so, sn, cs_o, cs_n, po_, pn_, parent, kids, others in (
        ("350", par350_src, par350_out, co, cn, p3o, p3n, 48, (C350, T350), (17, 30, 49)), ("355", par355_src, par355_out, cst355, cst355, p5o, p5n, 37, (C355, T355), ())):
    Ao = pars(so); En = pars(sn); An = {e["entryIndex"]: e for e in En}; Ad = {}
    for e in Ao: Ad.setdefault(e["entryIndex"], e)
    print("PAR%s %d -> %d | new %s | order after parent %s" % (tag, len(Ao), len(En), kids, [e["entryIndex"] for e in En][[e["entryIndex"] for e in En].index(parent):][:4]))
    old = poly(Ad[parent], cs_o, po_); new_par = poly(An[parent], cs_n, pn_); gc, gt = poly(An[kids[0]], cs_n, pn_), poly(An[kids[1]], cs_n, pn_)
    print("  parent %.0f km2 (was %.0f) valid %s | Carthage %.0f valid %s | Tartessos rest %.0f valid %s | symdiff(old, C+T) %.3f | overlap C/T %.3f" % (
        new_par.area * K, old.area * K, new_par.is_valid, gc.area * K, gc.is_valid, gt.area * K, gt.is_valid,
        old.buffer(0).symmetric_difference(gc.buffer(0).union(gt.buffer(0))).area * K, gc.buffer(0).intersection(gt.buffer(0)).area * K))
    print("  parent ring change vs old %.4f km2" % (old.buffer(0).symmetric_difference(new_par.buffer(0)).area * K))
    for e in others: print("  ring #%d change %.4f km2" % (e, poly(Ad[e], cs_o, po_).buffer(0).symmetric_difference(poly(An[e], cs_n, pn_).buffer(0)).area * K))
    for nm, x, y in (("Corduba", -4.779, 37.888), ("Hispalis", -5.99, 37.39), ("Castulo", -3.63, 38.04), ("Mertola/W", -7.0, 37.8), ("Cadiz bay", -6.1, 36.7), ("Jaen", -3.79, 37.77), ("Granada", -3.6, 37.18)):
        print("   %-10s in %s" % (nm, [("Carthage" if g is gc else "Tartessos-rest") for g in (gc, gt) if g.contains(Point(x, y))]))
for f in (cst_out, p350_out, p355_out, par350_out, par355_out):
    raw = open(f, "rb").read(); print(os.path.basename(f), "bareLF", raw.count(b"\n") - raw.count(b"\r\n"), "ends ctrl-Z", raw.endswith(b"\x1a"))
