r"""-235.1: Cleonae leaves Argos for the Achaean League. Tile 125/020. POL 579 => 579, 1088 (at vertex 8); POL 111 => 111, 1089
(at vertex 8); NEW border POL 1090 (Argos | Cleonae). PAR: #175 ends -235.1, children Argos + Cleonae right under it; #187
(Corinthia) and #663 (Phlius) re-referenced. Drafts -> exports/*_cleonae235b_draft.*  (never writes C:\My stuff\mapper)."""
import sys, os, re, difflib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper")
import export_polity_polygons as X
from par_pol_range_edit import load, save, par_set_ranges, par_insert_after, locate_par, _fmt_pol_range
from shapely.geometry import Point
M = r"C:\My stuff\mapper"; EXP = r"C:\My stuff\ClaudeTest\mapper\exports"; XS = -235.1
pol_src = M + r"\pols\125\POL020.PRN"; par_src = M + r"\polareas\125\PAR020.ASC"
pol_out = EXP + r"\POL020_125_cleonae235b_draft.PRN"; par_out = EXP + r"\PAR020_125_cleonae235b_draft.ASC"
dec = lambda b: b.decode("latin-1").strip()
def nums(b): return [x for x in re.split(r"[\s,]+", dec(b)) if x]

def blocks(lines):
    idx = [i for i, l in enumerate(lines) if dec(l)]; p = 1; out = {}
    for _ in range(int(dec(lines[idx[0]]))):
        h = idx[p]; bi = int(nums(lines[h])[1]); p += 1
        nd = int(dec(lines[idx[p]])); p += 1; rl = idx[p:p + nd]; p += nd
        pc_line = idx[p]; pc = int(dec(lines[pc_line])); p += 1
        pts = idx[p:p + pc]; p += pc; assert not any(dec(lines[i]).startswith("[") for i in pts)
        out[bi] = dict(range_lines=rl, nd_line=idx[idx.index(h) + 1], pc_line=pc_line, pts=pts)
    assert p == len(idx)
    return out
def count(line, n): return re.sub(rb"\d+", b"%d" % n, line, count=1)
def bump(out):
    first = next(i for i, l in enumerate(out) if dec(l)); out[first] = count(out[first], int(dec(out[first])) + 1)
def split(lines, bi, k, new):
    B = blocks(lines); b = B[bi]; ps = b["pts"]; assert max(B) + 1 == new
    new_pts = [lines[i] for i in ps[k:]]
    block = [(" 1             %d " % new).encode()] + lines[b["nd_line"]:b["range_lines"][-1] + 1] + [count(lines[b["pc_line"]], len(new_pts))] + new_pts
    out = list(lines); out[b["pc_line"]] = count(out[b["pc_line"]], k + 1)
    drop = set(ps[k + 1:]); out = [l for i, l in enumerate(out) if i not in drop]; bump(out)
    return out + block
def vert(lines, bi, k):
    i = blocks(lines)[bi]["pts"][k]; t = nums(lines[i]); return (float(t[0]), float(t[1])), lines[i]
def new_border(lines, new, first_line, mids, last_line):
    assert max(blocks(lines)) + 1 == new
    sample = dec(first_line); sep = "  ,  " if "," in sample else "   "
    pts = [first_line] + [("  %s%s%s" % (x, sep, y)).encode() for x, y in mids] + [last_line]
    out = list(lines); bump(out)
    return out + [(" 1             %d " % new).encode(), b" 2 ", _fmt_pol_range(-9998.0, -9997.0), _fmt_pol_range(XS, -1.0), b" %d " % len(pts)] + pts

# ------------------------------------------------------------- POL
mids = [tuple(l.replace(",", " ").split()) for l in open(EXP + r"\cleonae235_border.txt").read().split("\n")[1:] if l.strip()]
L = load(pol_src)
L = split(L, 579, 8, 1088); L = split(L, 111, 8, 1089)
a = vert(L, 1088, 0); b = vert(L, 1089, 0)
assert a[0] == (22.7092, 37.7875) == tuple(map(float, mids[0])) and b[0] == (22.8969, 37.8121) == tuple(map(float, mids[-1])), (a[0], b[0])
L = new_border(L, 1090, a[1], mids[1:-1], b[1])
save(pol_out, L)

# ------------------------------------------------------------- PAR
def refs_lines(lines, e):
    last = locate_par(lines)[e]["ranges"][-1][4][2]; idx = [i for i, l in enumerate(lines) if dec(l)]
    pos = idx.index(last) + 1; n = int(float(dec(lines[idx[pos]]))); return idx[pos], idx[pos + 1:pos + 1 + n]
def refs(lines, e): return [tuple(int(x) for x in nums(lines[i])) for i in refs_lines(lines, e)[1]]
def set_refs(lines, e, new):
    cl, rl = refs_lines(lines, e)
    return lines[:cl] + [count(lines[cl], len(new))] + lines[cl + 1:rl[0]] + [b"   %d  ,  %d" % r for r in new] + lines[rl[-1] + 1:]
P = load(par_src)
for e, old, new in ((187, [(1111, 1)], [(2089, 1), (1111, 1)]), (663, [(1579, 0)], [(1579, 0), (2088, 0)])):
    r = refs(P, e); i = r.index(old[0]); P = set_refs(P, e, r[:i] + new + r[i + 1:])
r175 = refs(P, 175)
assert r175 == [(1052, 1), (1053, 0), (1430, 0), (1431, 0), (1579, 0), (1111, 0), (1165, 0), (180, 0)], r175
rg = [(a_, b_, n, c) for a_, b_, n, c, _ in locate_par(P)[175]["ranges"]]; assert rg[-1] == (-272.1, -1.0, "Antigonid Ally - Argos", 9), rg[-1]
# #175 keeps its whole outline until -235.1: it must list both halves of each split line
P = set_refs(P, 175, r175[:5] + [(2088, 0), (1111, 0), (2089, 0)] + r175[6:])
P = par_set_ranges(P, 175, rg[:-1] + [(-272.1, XS, "Antigonid Ally - Argos", 9)])
n = max(locate_par(P)); ARG, CLE = n + 1, n + 2
P = par_insert_after(P, 175, ARG, [(XS, -1.0, "Antigonid Ally - Argos", 9)],
    [(1052, 1), (1053, 0), (1430, 0), (1431, 0), (1579, 0), (2090, 0), (2089, 0), (1165, 0), (180, 0)])
P = par_insert_after(P, ARG, CLE, [(XS, -1.0, "Achaean League - Cleonae", 21)], [(2088, 0), (1111, 0), (2090, 1)])
save(par_out, P)

# ------------------------------------------------------------- verify
rd = lambda p: X.parse_cst_pol_full(X.read_lines(p))
po, pn = rd(pol_src), rd(pol_out); cst = rd(M + r"\coasts\125\CST020.PRN")
print("POL %d -> %d | changed %s | new %s" % (len(po), len(pn), [k for k in po if po[k] != pn[k]], sorted(k for k in pn if k not in po)))
print("579 rejoin", pn[579]["points"] + pn[1088]["points"][1:] == po[579]["points"], "| 111 rejoin", pn[111]["points"] + pn[1089]["points"][1:] == po[111]["points"])
for k in (579, 1088, 111, 1089, 1090): print("  POL", k, len(pn[k]["points"]), pn[k]["dateRanges"])
Ao = {e["entryIndex"]: e for e in X.parse_par_full(X.read_lines(par_src))}; En = X.parse_par_full(X.read_lines(par_out)); An = {e["entryIndex"]: e for e in En}
order = [e["entryIndex"] for e in En]; i = order.index(175)
print("PAR %d -> %d | changed %s | new %s | file order at 175: %s" % (len(Ao), len(An), sorted(k for k in Ao if Ao[k] != An[k]), [ARG, CLE], order[i:i + 4]))
K = 111.32 * 111.32 * 0.79
def poly(e, pol):
    r_, h = X.build_combined_ring(e["polyRefs"], cst, pol); return X.ring_to_polygon(r_, [0])
for e in (175, 187, 663): print("  ring #%d change %.3f km2, valid %s" % (e, poly(Ao[e], po).buffer(0).symmetric_difference(poly(An[e], pn).buffer(0)).area * K, poly(An[e], pn).is_valid))
par, ga, gc = poly(An[175], pn), poly(An[ARG], pn), poly(An[CLE], pn)
print("  parent %.0f km2 (was %.0f) | Argos %.0f valid %s | Cleonae %.0f valid %s | symdiff %.3f | overlap %.3f" % (par.area * K, poly(Ao[175], po).area * K, ga.area * K, ga.is_valid, gc.area * K, gc.is_valid,
      par.buffer(0).symmetric_difference(ga.buffer(0).union(gc.buffer(0))).area * K, ga.buffer(0).intersection(gc.buffer(0)).area * K))
for nm, x, y in (("Cleonae", 22.77624, 37.81972), ("Argos", 22.722, 37.633), ("Mycenae", 22.756, 37.731)):
    print("  %-8s in %s" % (nm, [An[k]["dateRanges"][0]["name"] for k, g in ((ARG, ga), (CLE, gc)) if g.contains(Point(x, y))]))
for f in (pol_out, par_out):
    raw = open(f, "rb").read(); print(os.path.basename(f), "bareLF", raw.count(b"\n") - raw.count(b"\r\n"), "ends ctrl-Z", raw.endswith(b"\x1a"))
open(EXP + r"\actions_rows_cleonae235b.tsv", "w", newline="").write("\t".join(map(str, [13128, "12/14/2026", XS, "", "Cleonae from Argos to Achaean League", "", "125/20"])) + "\r\n")
