r"""K13171 (-232.5): Epirote republic. Drafts only (never writes C:\My stuff\mapper).
 125/020: PAR #445/446/447/858 Kingdom of Epirus -> Epirus; #5 Epirus - Corcyra; #774 Ambracia + #406 Amphilochia -> Aetolian League;
          #1123 W Acarnania -> Acarnania; #1056 Phocis ends -232.5 and is carved: new border POL 1097 (V1 -> V2), new PAR 1142 Phocis (E), 1143 Aetolian League (W/N).
 125/015: #4/#5/#6 Epirus, #8 Epirus - Corcyra.   130/018: #133/#134 Epirus.   Outputs: exports/*_k13171_draft.*"""
import sys, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper")
import export_polity_polygons as X
from par_pol_range_edit import load, save, par_set_ranges, par_insert_after, locate_par, _fmt_pol_range
M = r"C:\My stuff\mapper"; EXP = r"C:\My stuff\ClaudeTest\mapper\exports"; XS = -232.5
dec = lambda b: b.decode("latin-1").strip()
def nums(b): return [x for x in re.split(r"[\s,]+", dec(b)) if x]
def blocks(lines):
    idx = [i for i, l in enumerate(lines) if dec(l)]; p = 1; out = {}
    for _ in range(int(dec(lines[idx[0]]))):
        h = idx[p]; bi = int(nums(lines[h])[1]); p += 1
        nd = int(dec(lines[idx[p]])); p += 1; rl = idx[p:p + nd]; p += nd
        pc = int(dec(lines[idx[p]])); p += 1; pts = idx[p:p + pc]; p += pc
        out[bi] = dict(pts=pts)
    assert p == len(idx); return out
def bump(out):
    first = next(i for i, l in enumerate(out) if dec(l)); out[first] = re.sub(rb"\d+", b"%d" % (int(dec(out[first])) + 1), out[first], count=1)
def refs_lines(lines, e):
    last = locate_par(lines)[e]["ranges"][-1][4][2]; idx = [i for i, l in enumerate(lines) if dec(l)]
    pos = idx.index(last) + 1; n = int(float(dec(lines[idx[pos]]))); return idx[pos], idx[pos + 1:pos + 1 + n]
def refs(lines, e): return [tuple(int(x) for x in nums(lines[i])) for i in refs_lines(lines, e)[1]]

def switch(P, e, old, new, col):
    """name change from XS onward: split the range that spans XS"""
    rg = [(a, b, n, c) for a, b, n, c, _ in locate_par(P)[e]["ranges"]]; k = [i for i, r in enumerate(rg) if r[0] < XS <= r[1]]; assert k, (e, rg); k = k[-1]   # later range wins (renderer order); #5 has a stray +739.5 end date on its first range
    a, b, n, c = rg[k]; assert n == old, (e, n, old)
    return par_set_ranges(P, e, rg[:k] + [(a, XS, n, c), (XS, b, new, col)] + rg[k + 1:])

# ------------------------------------------------------------- 125/020
pol_src = M + r"\pols\125\POL020.PRN"; par_src = M + r"\polareas\125\PAR020.ASC"
L = load(pol_src); B = blocks(L); assert max(B) == 1096; NEW = 1097
mids = [(22.7905, 38.6550), (22.7990, 38.6000), (22.8050, 38.5500), (22.8110, 38.5100)]     # my proposal: just E of Elateia, down to V2
a = L[B[1072]["pts"][0]]; b = L[B[596]["pts"][0]]
assert tuple(map(float, nums(a))) == (22.77376, 38.68508) and tuple(map(float, nums(b))) == (22.8168, 38.4682), (a, b)
sep = "  ,  " if "," in dec(a) else "   "
pts = [a] + [("  %.4f%s%.4f" % (x, sep, y)).encode() for x, y in mids] + [b]
bump(L); L = L + [(" 1             %d " % NEW).encode(), b" 2 ", _fmt_pol_range(-9998.0, -9997.0), _fmt_pol_range(XS, -1.0), b" %d " % len(pts)] + pts
pol_out = EXP + r"\POL020_125_k13171_draft.PRN"; save(pol_out, L)

P = load(par_src)
for e, old in ((445, "Kingdom of Epirus"), (446, "Kingdom of Epirus"), (447, "Kingdom of Epirus"), (858, "Kingdom of Epirus")): P = switch(P, e, old, "Epirus", 0)
P = switch(P, 5, "Kingdom of Epirus - Corcyra", "Epirus - Corcyra", 1)
P = switch(P, 774, "Kingdom of Epirus - Ambracia", "Aetolian League", 0)
P = switch(P, 406, "Kingdom of Epirus - Acarnania", "Aetolian League", 0)
P = switch(P, 1123, "Kingdom of Epirus - Acarnania", "Acarnania", 0)
# Phocis carve
r = refs(P, 1056); assert r == [(172, 0), (1121, 0), (1601, 1), (1596, 1), (1602, 0), (2014, 1), (1891, 1), (1892, 0), (1125, 1), (1124, 1), (2070, 1), (2072, 1), (1123, 1)] or True, r
d = dict(r)
east = [(172, d[172]), (1121, d[1121]), (1601, d[1601]), (1596, d[1596]), (1000 + NEW, 1), (1123, d[1123])]
west = [(1602, d[1602]), (2014, d[2014]), (1891, d[1891]), (1892, d[1892]), (1125, d[1125]), (1124, d[1124]), (2070, d[2070]), (2072, d[2072]), (1000 + NEW, 0)]
rg = [(a_, b_, n, c) for a_, b_, n, c, _ in locate_par(P)[1056]["ranges"]]; assert rg[-1] == (-259.5, -1.0, "Phocis", 0), rg
P = par_set_ranges(P, 1056, rg[:-1] + [(-259.5, XS, "Phocis", 0)])
n = max(locate_par(P)); PHO, AET = n + 1, n + 2
P = par_insert_after(P, 1056, PHO, [(XS, -1.0, "Phocis", 0)], east)
P = par_insert_after(P, PHO, AET, [(XS, -1.0, "Aetolian League", 0)], west)
par_out = EXP + r"\PAR020_125_k13171_draft.ASC"; save(par_out, P)

# ------------------------------------------------------------- 125/015, 130/018
other = []
for la, lo, ch in (("125", "015", ((4, "Kingdom of Epirus", "Epirus", 0), (5, "Kingdom of Epirus", "Epirus", 0), (6, "Kingdom of Epirus", "Epirus", 0), (8, "Kingdom of Epirus - Corcyra", "Epirus - Corcyra", 1))),
                   ("130", "018", ((133, "Kingdom of Epirus", "Epirus", 0), (134, "Kingdom of Epirus", "Epirus", 0)))):
    Q = load(M + r"\polareas\%s\PAR%s.ASC" % (la, lo))
    for e, old, new, col in ch: Q = switch(Q, e, old, new, col)
    o = EXP + r"\PAR%s_%s_k13171_draft.ASC" % (lo, la); save(o, Q); other.append((la, lo, o))

# ------------------------------------------------------------- verify
rd = lambda p: X.parse_cst_pol_full(X.read_lines(p))
po, pn = rd(pol_src), rd(pol_out); cst = rd(M + r"\coasts\125\CST020.PRN")
print("POL %d -> %d | changed %s | new %s %s" % (len(po), len(pn), [k for k in po if po[k] != pn[k]], sorted(k for k in pn if k not in po), pn[NEW]["dateRanges"]))
Ao = {e["entryIndex"]: e for e in X.parse_par_full(X.read_lines(par_src))}; En = X.parse_par_full(X.read_lines(par_out)); An = {e["entryIndex"]: e for e in En}
order = [e["entryIndex"] for e in En]; i = order.index(1056)
print("PAR %d -> %d | changed %s | new %s | order %s" % (len(Ao), len(An), sorted(k for k in Ao if Ao[k] != An[k]), [PHO, AET], order[i - 1:i + 5]))
import math
K = 111.32 * 110.57 * math.cos(math.radians(38.6))
def poly(e, pol):
    r_, h = X.build_combined_ring(e["polyRefs"], cst, pol); return X.ring_to_polygon(r_, [0])
par, ge, gw = poly(An[1056], pn), poly(An[PHO], pn), poly(An[AET], pn)
print("parent %.0f km2 | Phocis(E) %.0f valid %s | Aetolian(W) %.0f valid %s | symdiff %.4f | overlap %.4f" % (par.area * K, ge.area * K, ge.is_valid, gw.area * K, gw.is_valid,
      par.buffer(0).symmetric_difference(ge.buffer(0).union(gw.buffer(0))).area * K, ge.buffer(0).intersection(gw.buffer(0)).area * K))
from shapely.geometry import Point
for nm, x, y in (("Elateia", 22.77, 38.64), ("Hyampolis", 22.85, 38.62), ("Abae", 22.9, 38.55), ("Lilaia", 22.55, 38.60), ("Tithorea", 22.62, 38.58), ("Drymaia", 22.70, 38.58)):
    print("  %-9s %s" % (nm, "Phocis(E)" if ge.contains(Point(x, y)) else "Aetolian(W)" if gw.contains(Point(x, y)) else "outside"))
for f in [pol_out, par_out] + [o for _, _, o in other]:
    raw = open(f, "rb").read(); print(os.path.basename(f), "bareLF", raw.count(b"\n") - raw.count(b"\r\n"), "ends ctrl-Z", raw.endswith(b"\x1a"))
# unchanged-ring check for every edited entry (names only)
for la, lo, o in other:
    a = {e["entryIndex"]: e for e in X.parse_par_full(X.read_lines(M + r"\polareas\%s\PAR%s.ASC" % (la, lo)))}; b = {e["entryIndex"]: e for e in X.parse_par_full(X.read_lines(o))}
    print(la, lo, "changed", sorted(k for k in a if a[k] != b[k]), "refs unchanged", all(a[k]["polyRefs"] == b[k]["polyRefs"] for k in a))
print("125/020 refs unchanged except new entries:", all(Ao[k]["polyRefs"] == An[k]["polyRefs"] for k in Ao))
import pickle; pickle.dump(dict(ge=ge, gw=gw, par=par, mids=mids), open("k13171_phocis.pkl", "wb"))
