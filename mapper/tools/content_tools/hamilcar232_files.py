r"""-232.5 Hamilcar: Carthage takes the SE coast (gap strip Abdera-Mastia + Alicante belt/C. Nao wedge), Murcia piece + Abdera-east blob -> Carthage,
plus Hamilcar's two army marches Gades -> Mastia (-232.8..-232.6) and Mastia -> Akra Leuke -> C. Nao (-232.6..-232.5).
Tiles 125/350, 125/355, 125/000.  Drafts -> exports/*_hamilcar232_draft.*  (never writes C:\My stuff\mapper)."""
import sys, os, re, math, pickle
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper")
import export_polity_polygons as X
import par_pol_range_edit as E
from par_pol_range_edit import load, save, par_set_ranges, par_insert_after, _fmt_pol_range, _fmt_range
from shapely.geometry import Polygon, Point
M = r"C:\My stuff\mapper"; EXP = r"C:\My stuff\ClaudeTest\mapper\exports"; XS = -232.5
ARMY_NAME, ARMY_COL = "Carthage - Army of Hamilcar Barca", 64
W1, W2 = (-232.8, -232.6), (-232.6, -232.5)
dec = lambda b: b.decode("latin-1").strip()
def nums(b): return [x for x in re.split(r"[\s,]+", dec(b)) if x]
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
def vert(lines, bi, k): i = blocks(lines)[bi]["pts"][k]; t = nums(lines[i]); return (float(t[0]), float(t[1])), lines[i]
def pt(x, y): return ("%.4f , %.4f" % (x, y)).encode()
def add_border(lines, new, first_line, mids, last_line):
    assert max(blocks(lines)) + 1 == new, (max(blocks(lines)), new)
    pts = [first_line] + mids + [last_line]; out = list(lines); bump(out)
    return out + [(" 1             %d " % new).encode(), b" 2 ", _fmt_pol_range(-9998.0, -9997.0), _fmt_pol_range(XS, -1.0), b" %d " % len(pts)] + pts
def add_transient(lines, new, ring):
    assert max(blocks(lines)) + 1 == new, (max(blocks(lines)), new); out = list(lines); bump(out)
    return out + [(" 1             %d " % new).encode(), b" 1 ", b" -9999.0  ,   -9998.0", b"%d" % len(ring)] + [pt(*q) for q in ring]
def refs_lines(lines, e):
    last = locate_par(lines)[e]["ranges"][-1][4][2]; idx = [i for i, l in enumerate(lines) if dec(l)]
    pos = idx.index(last) + 1; n = int(float(dec(lines[idx[pos]]))); return idx[pos], idx[pos + 1:pos + 1 + n]
def refs(lines, e): return [tuple(int(x) for x in nums(lines[i])) for i in refs_lines(lines, e)[1]]
def set_refs(lines, e, new):
    cl, rl = refs_lines(lines, e); pool = {}
    for i in rl: pool.setdefault(tuple(int(x) for x in nums(lines[i])), []).append(lines[i])
    tail = b" " if lines[rl[0]].endswith(b" ") else b""
    body = [pool[r].pop(0) if pool.get(r) else b"   %d  ,  %d" % r + tail for r in new]
    return lines[:cl] + [count(lines[cl], len(new))] + lines[cl + 1:rl[0]] + body + lines[rl[-1] + 1:]
def rng(lines, e): return [(a, b, n, c) for a, b, n, c, _ in locate_par(lines)[e]["ranges"]]
def append_entry(lines, ranges, refs_):
    cnt = int(dec(lines[next(i for i, l in enumerate(lines) if dec(l))])); label = cnt + 1
    out = list(lines); bump(out)
    blk = [(" %d " % label).encode(), b"   1", (" %d " % len(ranges)).encode()]
    for a, b, nm, c in ranges: blk += [_fmt_range(a, b), nm.encode("latin-1"), b"%d" % c]
    blk += [(" %d " % len(refs_)).encode()] + [b"   %d  ,  %d" % r for r in refs_]
    return out + blk, label
def maxlabel(lines): return max(k % 10000 for k in locate_par(lines))
# ---------------------------------------------------------------- rings
rings = pickle.load(open(HERE + r"\hamilcar232_rings_terrain.pkl", "rb")); armies = pickle.load(open(HERE + r"\hamilcar232_army.pkl", "rb"))
BG, BA1, B2, i12, i13 = rings["BG"], rings["BA1"], rings["B2"], rings["i12"], rings["i13"]
def split_vertical(ring, xc, name):
    P = Polygon(ring).buffer(0); minx, miny, maxx, maxy = P.bounds
    left, right = P.intersection(Polygon([(minx - 1, miny - 1), (xc, miny - 1), (xc, maxy + 1), (minx - 1, maxy + 1)])), P.intersection(Polygon([(xc, miny - 1), (maxx + 1, miny - 1), (maxx + 1, maxy + 1), (xc, maxy + 1)]))
    out = []
    for g in (left, right):
        assert g.geom_type == "Polygon", (name, g.geom_type)
        pts = [(round(x, 4), round(y, 4)) for x, y in g.exterior.coords][:-1]
        on = [i for i, p in enumerate(pts) if abs(p[0] - xc) < 1e-9]; assert len(on) >= 2, (name, on)
        ys = sorted(pts[i][1] for i in on); ca, cb = (xc, ys[0]), (xc, ys[-1])
        seq = [p for p in pts if abs(p[0] - xc) > 1e-9]
        # rotate so the open ring starts where it leaves the chord
        start = next(i for i, p in enumerate(pts) if abs(p[0] - xc) > 1e-9 and abs(pts[i - 1][0] - xc) < 1e-9)
        seq = [p for p in pts[start:] + pts[:start] if abs(p[0] - xc) > 1e-9]
        a, b = (ca, cb) if math.dist(ca, seq[0]) <= math.dist(cb, seq[0]) else (cb, ca)
        out.append([a] + seq + [b])
    return out
T1a, T1b = split_vertical(armies["T1"], -5.0, "T1"); T2a, T2b = split_vertical(armies["T2"], 0.0, "T2")
print("army pieces: T1a %d, T1b %d, T2a %d, T2b %d vertices; chord -5.0 %s | %s; chord 0.0 %s | %s" % (len(T1a), len(T1b), len(T2a), len(T2b), (T1a[0], T1a[-1]), (T1b[0], T1b[-1]), (T2a[0], T2a[-1]), (T2b[0], T2b[-1])))
# ---------------------------------------------------------------- tile 125/355
P5s = M + r"\pols\125\POL355.PRN"; R5s = M + r"\polareas\125\PAR355.ASC"; P5o = EXP + r"\POL355_125_hamilcar232_draft.PRN"; R5o = EXP + r"\PAR355_125_hamilcar232_draft.ASC"
L = load(P5s); assert max(blocks(L)) == 30
(j2xy, j2line) = vert(L, 12, i12); (j1xy, j1line) = vert(L, 13, i13); (pwxy, pwline) = vert(L, 21, 0)
assert (round(j2xy[0], 4), round(j2xy[1], 4)) == tuple(rings["J2"]) and (round(j1xy[0], 4), round(j1xy[1], 4)) == tuple(rings["J1"]) and tuple(round(c, 4) for c in pwxy) == BG[-1], (j2xy, j1xy, pwxy)
P12_old, P13_old = [pt for pt in X.parse_cst_pol_full(X.read_lines(P5s))[12]["points"]], X.parse_cst_pol_full(X.read_lines(P5s))[13]["points"]
L = split(L, 12, i12, 31); L = split(L, 13, i13, 32)
L = add_border(L, 33, j1line, [pt(*v) for v in BG[1:-1]], pwline)
L = add_border(L, 34, pt(0.0, BA1[0][1]), [pt(*v) for v in BA1[1:-1]], j2line)
L = add_transient(L, 35, T1b); L = add_transient(L, 36, T2a); save(P5o, L)
R = load(R5s)
assert refs(R, 32) == [(16, 0), (1012, 0), (1013, 1)] and rng(R, 32) == [(-600.0, -1.0, "Tartessos", 0)] and rng(R, 36) == [(-600.0, -1.0, "Tartessos", 0)]
R = set_refs(R, 32, [(16, 0), (1012, 0), (1031, 0), (1032, 1), (1013, 1)])
for e in (32, 36): R = par_set_ranges(R, e, [(-600.0, XS, "Tartessos", 0), (XS, -1.0, "Carthage", 0)])
n = maxlabel(R); G, A5 = n + 1, n + 2
R = par_insert_after(R, 42, G, [(XS, -1.0, "Carthage", 0)], [(23, 0), (7, 0), (1013, 0), (1033, 0), (1021, 0)])
R = par_insert_after(R, G, A5, [(XS, -1.0, "Carthage", 0)], [(17, 0), (1034, 0), (1012, 1)])
R, a_t1b = append_entry(R, [(W1[0], W1[1], ARMY_NAME, ARMY_COL)], [(1035, 0)]); R, a_t2a = append_entry(R, [(W2[0], W2[1], ARMY_NAME, ARMY_COL)], [(1036, 0)])
save(R5o, R); print("355 labels: G %d, A5 %d, T1b %d, T2a %d" % (G, A5, a_t1b, a_t2a))
# ---------------------------------------------------------------- tile 125/350
P3s = M + r"\pols\125\POL350.PRN"; R3s = M + r"\polareas\125\PAR350.ASC"; P3o = EXP + r"\POL350_125_hamilcar232_draft.PRN"; R3o = EXP + r"\PAR350_125_hamilcar232_draft.ASC"
L = load(P3s); assert max(blocks(L)) == 26; L = add_transient(L, 27, T1a); save(P3o, L)
R = load(R3s); R, a_t1a = append_entry(R, [(W1[0], W1[1], ARMY_NAME, ARMY_COL)], [(1027, 0)]); save(R3o, R); print("350 label T1a", a_t1a)
# ---------------------------------------------------------------- tile 125/000
P0s = M + r"\pols\125\POL000.PRN"; R0s = M + r"\polareas\125\PAR000.ASC"; P0o = EXP + r"\POL000_125_hamilcar232_draft.PRN"; R0o = EXP + r"\PAR000_125_hamilcar232_draft.ASC"
L = load(P0s); assert max(blocks(L)) == 11
tip_xy, tip_line = None, None
cst3 = X.parse_cst_pol_full(X.read_lines(M + r"\coasts\125\CST000.PRN"))[3]["points"]
assert (round(cst3[-1][0], 4), round(cst3[-1][1], 4)) == (0.1936, 38.7997), cst3[-1]
L = add_border(L, 12, pt(*cst3[-1]), [pt(*v) for v in B2[1:-1]], pt(0.0, B2[-1][1])); L = add_transient(L, 13, T2b); save(P0o, L)
R = load(R0s); n = maxlabel(R); W = n + 1
R = par_insert_after(R, 38, W, [(XS, -1.0, "Carthage", 0)], [(3, 0), (1012, 0)])
R, a_t2b = append_entry(R, [(W2[0], W2[1], ARMY_NAME, ARMY_COL)], [(1013, 0)]); save(R0o, R); print("000 labels: wedge %d, T2b %d" % (W, a_t2b))
pickle.dump(dict(G=G, A5=A5, W=W, a_t1a=a_t1a, a_t1b=a_t1b, a_t2a=a_t2a, a_t2b=a_t2b, T1a=T1a, T1b=T1b, T2a=T2a, T2b=T2b), open(HERE + r"\hamilcar232_labels.pkl", "wb"))
