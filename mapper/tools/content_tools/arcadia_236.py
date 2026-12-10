r"""-236.5: Achaeans take Heraea (K13117). Western Arcadia (Cleitor, Thelpusa, Heraea) -> Achaean League; Psophis district -> Elis.
Tile 125/020. POL 701 => 701, 1081, 1082 (at vertices 9 and 15); POL 733 => 733, 1083 (at vertex 7); NEW border POLs 1084
(Arcadia|Achaea) and 1085 (Psophis, Elis|Achaea). PAR: #772 -> Elis; #1120 ends -236.5, children Arcadia/Achaea/Elis under it.
Drafts -> exports/*_arcadia236_draft.*  (never writes C:\My stuff\mapper)."""
import sys, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper")
import export_polity_polygons as X
from par_pol_range_edit import load, save, par_set_ranges, pol_set_ranges, par_insert_after, locate_par, locate_pol, _fmt_pol_range
from shapely.geometry import Point
from shapely.ops import unary_union
M = r"C:\My stuff\mapper"; EXP = r"C:\My stuff\ClaudeTest\mapper\exports"; XS = -236.5
pol_src = M + r"\pols\125\POL020.PRN"; par_src = M + r"\polareas\125\PAR020.ASC"
pol_out = EXP + r"\POL020_125_arcadia236_draft.PRN"; par_out = EXP + r"\PAR020_125_arcadia236_draft.ASC"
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
L = load(pol_src)
L = split(L, 701, 9, 1081); L = split(L, 1081, 6, 1082); L = split(L, 733, 7, 1083)
v9 = vert(L, 1081, 0); v15 = vert(L, 1082, 0); s7 = vert(L, 1083, 0); jn = vert(L, 74, -1)
assert v9[0] == (22.2031, 37.9779) and v15[0] == (21.9797, 37.9345) and s7[0] == (22.0575, 37.552), (v9[0], v15[0], s7[0])
L = new_border(L, 1084, v9[1], [("22.1850", "37.9150"), ("22.1500", "37.8350"), ("22.0850", "37.7650"), ("22.0450", "37.6650")], s7[1])
L = new_border(L, 1085, v15[1], [("21.9550", "37.8720"), ("21.9150", "37.8320"), ("21.8620", "37.8180")], jn[1])
def end_at(L, p):
    r = [(a, b) for a, b, _ in locate_pol(L)[p]["ranges"]]; assert r[-1][1] == -1.0, (p, r)
    return pol_set_ranges(L, p, r[:-1] + [(r[-1][0], XS)])
for p in (1081, 710, 723): L = end_at(L, p)
save(pol_out, L)

# ------------------------------------------------------------- PAR
def refs_lines(lines, e):
    last = locate_par(lines)[e]["ranges"][-1][4][2]; idx = [i for i, l in enumerate(lines) if dec(l)]
    pos = idx.index(last) + 1; n = int(float(dec(lines[idx[pos]]))); return idx[pos], idx[pos + 1:pos + 1 + n]
def refs(lines, e): return [tuple(int(x) for x in nums(lines[i])) for i in refs_lines(lines, e)[1]]
SPLIT = {1701: [1701, 2081, 2082], 1733: [1733, 2083]}
P = load(par_src); old_par = load(par_src); users = []
for e in list(locate_par(P)):
    if not any(r in SPLIT for r, f in refs(P, e)): continue
    cl, rl = refs_lines(P, e); new = []
    for i, (r, f) in zip(rl, refs(P, e)):
        if r not in SPLIT: new.append(P[i]); continue
        seq = SPLIT[r] if f == 0 else SPLIT[r][::-1]; new += [b"   %d  ,  %d" % (s, f) for s in seq]
    P = P[:cl] + [count(P[cl], len(new))] + P[cl + 1:rl[0]] + new + P[rl[-1] + 1:]; users.append(e)
def ranges(P, e): return [(a, b, n, c) for a, b, n, c, _ in locate_par(P)[e]["ranges"]]
for e, tail in ((772, [(XS, -1.0, "Elis", 0)]), (1120, [])):
    r = ranges(P, e); assert r[-1] == (-264.8, -1.0, "Arcadian League", 0), r
    P = par_set_ranges(P, e, r[:-1] + [(-264.8, XS, "Arcadian League", 0)] + tail)
n = max(locate_par(P)); A, H, E = n + 1, n + 2, n + 3
P = par_insert_after(P, 1120, A, [(XS, -1.0, "Arcadian League", 0)],
    [(1701, 1), (1071, 1), (1072, 0), (1581, 0), (1431, 1), (1672, 1), (1428, 1), (1427, 1), (1733, 0), (2084, 1)])
P = par_insert_after(P, A, H, [(XS, -1.0, "Achaean League", 0)], [(1727, 1), (1116, 1), (2085, 1), (2081, 1), (2084, 0), (2083, 0)])
P = par_insert_after(P, H, E, [(XS, -1.0, "Elis", 0)], [(1074, 1), (2082, 1), (2085, 0)])
save(par_out, P)

# ------------------------------------------------------------- verify
rd = lambda p: X.parse_cst_pol_full(X.read_lines(p))
po, pn = rd(pol_src), rd(pol_out); cst = rd(M + r"\coasts\125\CST020.PRN")
print("POL %d -> %d | changed %s | new %s" % (len(po), len(pn), [k for k in po if po[k] != pn[k]], sorted(k for k in pn if k not in po)))
print("701 rejoin", pn[701]["points"] + pn[1081]["points"][1:] + pn[1082]["points"][1:] == po[701]["points"], "| 733 rejoin", pn[733]["points"] + pn[1083]["points"][1:] == po[733]["points"])
for k in (701, 1081, 1082, 733, 1083, 1084, 1085, 710, 723): print("  POL", k, len(pn[k]["points"]), pn[k]["dateRanges"])
Ao = {e["entryIndex"]: e for e in X.parse_par_full(X.read_lines(par_src))}; An = {e["entryIndex"]: e for e in X.parse_par_full(X.read_lines(par_out))}
print("PAR %d -> %d | changed %s | re-referenced %s | new %s" % (len(Ao), len(An), sorted(k for k in Ao if Ao[k] != An[k]), users, [A, H, E]))
K = 111.32 * 111.32 * 0.79
def poly(e, pol):
    rg, h = X.build_combined_ring(e["polyRefs"], cst, pol); return X.ring_to_polygon(rg, [0])
for e in users:
    d = poly(Ao[e], po).buffer(0).symmetric_difference(poly(An[e], pn).buffer(0)).area * K
    if d > 0.01: print("  RING CHANGED", e, d)
par = poly(An[1120], pn); kids = {k: poly(An[k], pn) for k in (A, H, E)}
for k, g in kids.items(): print("  #%d %s %.0f km2 valid %s refs %s" % (k, An[k]["dateRanges"][0]["name"], g.area * K, g.is_valid, An[k]["polyRefs"]))
print("parent %.0f km2 valid %s | symdiff vs children %.3f | overlaps %s" % (par.area * K, par.is_valid, par.symmetric_difference(unary_union(list(kids.values()))).area * K,
      [round(kids[a].intersection(kids[b]).area * K, 3) for a, b in ((A, H), (A, E), (H, E))]))
g772 = poly(An[772], pn); print("#772 %.0f km2 %s" % (g772.area * K, [(r["from"], r["to"], r["name"]) for r in An[772]["dateRanges"]][-2:]))
for nm, x, y in (("Cleitor", 22.11, 37.89), ("Thelpusa", 21.89, 37.73), ("Heraea", 21.86, 37.61), ("Psophis", 21.90, 37.87), ("Orchomenus", 22.31, 37.72)):
    print("  %-10s" % nm, [(An[k]["dateRanges"][0]["name"], round(g.exterior.distance(Point(x, y)) * 95, 1)) for k, g in kids.items() if g.contains(Point(x, y))])
for f in (pol_out, par_out):
    raw = open(f, "rb").read(); print(os.path.basename(f), "bareLF", raw.count(b"\n") - raw.count(b"\r\n"), "last", raw[-1])

if "--preview" in sys.argv:
    from PIL import Image, ImageDraw
    W, H_ = 1300, 1100; x0, x1, y0, y1 = 21.5, 22.65, 37.4, 38.15
    S = lambda x, y: ((x - x0) / (x1 - x0) * W, (y1 - y) / (y1 - y0) * H_)
    im = Image.new("RGB", (W, H_), "white"); d = ImageDraw.Draw(im)
    for g, col in ((kids[A], "#f4b6b6"), (kids[H], "#b6c8f4"), (kids[E], "#f9d79c"), (g772, "#f9d79c")):
        d.polygon([S(*q) for q in g.exterior.coords], fill=col, outline="black")
    for nm, x, y in (("Cleitor", 22.11, 37.89), ("Thelpusa", 21.89, 37.73), ("Heraea", 21.86, 37.61), ("Psophis", 21.90, 37.87), ("Orchomenus", 22.31, 37.72)):
        X_, Y_ = S(x, y); d.ellipse([X_ - 5, Y_ - 5, X_ + 5, Y_ + 5], fill="black"); d.text((X_ + 8, Y_ - 6), nm, fill="black")
    d.text((10, 10), "-236.5: blue = Achaean League, orange = Elis, red = Arcadian League", fill="black")
    im.save(EXP + r"\arcadia236_preview.png")
