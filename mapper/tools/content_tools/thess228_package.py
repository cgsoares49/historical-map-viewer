r"""-228 Antigonus III recovers eastern Thessaly: new contour line (POL 777 -> POL 501 vertex), #835 split, march rerun.  Package thess228."""
import os, sys, re, math, pickle
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from par_pol_range_edit import X, locate_par, par_set_ranges, locate_pol, pol_set_ranges, par_insert_after, load, save, _fmt_pol_range
from event_package import package, EXP
from shapely.geometry import Polygon
M = r"C:\My stuff\mapper"; sp = M + r"\pols\125\POL020.PRN"; sq = M + r"\polareas\125\PAR020.ASC"; sc = M + r"\coasts\125\CST020.PRN"
def dec(b): return b.decode("latin-1").replace("\x1a", "").strip()
# helpers (blocks/split/refs) shared with aria303_files.py
src = open(os.path.join(HERE, "aria303_files.py"), encoding="utf-8").read()
def nums(b): return [x for x in re.split(r"[\s,]+", dec(b)) if x]
asrc = open(os.path.join(HERE, "arcadia_236.py"), encoding="utf-8").read()
exec(asrc[asrc.index("def blocks(lines):"):asrc.index("def split(lines, bi, k, new):")])
exec(src[src.index("def split(lines, bi, k, new):"):src.index("def rg(lines, e):")])
Pa = X.parse_cst_pol_full(X.read_lines(sp)); Ea = X.parse_par_full(X.read_lines(sq)); cst = X.parse_cst_pol_full(X.read_lines(sc))
n = max(Pa); B777, B501, LINE = n + 1, n + 2, n + 3
c = len(Ea); assert c == max(e["entryIndex"] for e in Ea); WEST = c + 1

# ---- POL
L = load(sp)
L = split(L, 777, 21, B777); L = split(L, 501, 16, B501)
def vert(lines, bi, k):
    i = blocks(lines)[bi]["pts"][k]; t = nums(lines[i]); return (float(t[0]), float(t[1])), lines[i]
v_n = Pa[777]["points"][21]; v_s = Pa[501]["points"][16]
assert math.dist(v_n, (21.9742, 39.6931)) < 1e-3 and math.dist(v_s, (22.156, 39.3638)) < 1e-3
trace = pickle.load(open(os.path.join(HERE, "thess228_line.pkl"), "rb"))
first, last = vert(L, B777, 0)[1], vert(L, B501, 0)[1]
mids = [("%.4f" % x, "%.4f" % y) for x, y in trace[1:-1] if math.dist((x, y), v_n) > .002 and math.dist((x, y), v_s) > .002]
assert max(blocks(L)) + 1 == LINE
sep = "  ,  " if "," in dec(first) else "   "
pts = [first] + [("  %s%s%s" % (x, sep, y)).encode() for x, y in mids] + [last]
bump(L); L += [(" 1             %d " % LINE).encode(), b" 2 ", _fmt_pol_range(-9998.0, -9997.0), _fmt_pol_range(-228.5, -1.0), b" %d " % len(pts)] + pts
def win(p): return [(a, b) for a, b, _ in locate_pol(L)[p]["ranges"]]
for p in (501, 499, 500):
    cur = win(p); assert all(b != -1.0 and b < -228.5 for a, b in cur), (p, cur)
    L = pol_set_ranges(L, p, cur + [(-228.5, -1.0)])
for p in (775, 912, 783, 911, 780):
    cur = win(p); assert cur[-1] == (-229.5, -1.0), (p, cur)
    L = pol_set_ranges(L, p, cur[:-1] + [(-229.5, -228.5)])
dp = EXP + r"\POL020_125_thess228_draft.PRN"; save(dp, L)

# ---- PAR
P = load(sq)
old835 = [(a, b, nm, col) for a, b, nm, col, _ in locate_par(P)[835]["ranges"]]
assert old835[-1] == (-229.5, -1.0, "Aetolian League - Thessaly", 17)
SUB = {1777: 1000 + B777, 1501: 1000 + B501}
touched = []
for e in Ea:
    r = [tuple(x) for x in e["polyRefs"]]
    if not any(a in SUB for a, f in r): continue
    new = []
    for a, f in r:
        if a in SUB: new += [(a, 0), (SUB[a], 0)] if f == 0 else [(SUB[a], 1), (a, 1)]
        else: new.append((a, f))
    P = set_refs(P, e["entryIndex"], new); touched.append(e["entryIndex"])
east, west = [], []
cur = refs(P, 835)
assert cur[:5] == [(196, 0), (1500, 1), (1499, 1), (1501, 0), (1000 + B501, 0)], cur[:6]
i506 = cur.index((1506, 0)); i7 = cur.index((1000 + B777, 1)); assert cur[i7 + 1] == (1777, 1)
west = [(1000 + B501, 0)] + cur[i506:i7] + [(1000 + B777, 1), (1000 + LINE, 0)]
east = cur[:4] + [(1000 + LINE, 1)] + cur[i7 + 1:]
P = set_refs(P, 835, east)
P = par_set_ranges(P, 835, old835[:-1] + [(-229.5, -228.5, "Aetolian League - Thessaly", 17), (-228.5, -1.0, "Kingdom of Macedonia - Thessaly", 16)])
P = par_insert_after(P, 835, WEST, old835, west)
m = [(a, b, nm, col) for a, b, nm, col, _ in locate_par(P)[823]["ranges"]]; assert m[-1][1] < -228.7
P = par_set_ranges(P, 823, m + [(-228.7, -228.5, "Kingdom of Macedonia - Army of Antigonus III", 37)])
dq = EXP + r"\PAR020_125_thess228_draft.ASC"; save(dq, P)

# ---- verify
Pb = X.parse_cst_pol_full(X.read_lines(dp)); Eb = X.parse_par_full(X.read_lines(dq))
assert len(Pb) == n + 3
assert sorted(k for k in Pa if Pa[k] != Pb[k]) == [499, 500, 501, 775, 777, 780, 783, 911, 912]
assert Pb[777]["points"] + Pb[B777]["points"][1:] == Pa[777]["points"] and Pb[501]["points"] + Pb[B501]["points"][1:] == Pa[501]["points"]
A = {e["entryIndex"]: e for e in Ea}; Bm = {e["entryIndex"]: e for e in Eb}
assert len(Eb) == c + 1 and sorted(i for i in A if A[i] != Bm[i]) == sorted(set(touched) | {823, 835})
def area(E, pols, i):
    q = []
    for ref, fl in E[i]["polyRefs"]:
        s, k = (pols, ref - 1000) if ref >= 1000 else (cst, ref)
        p = s[k]["points"]; q += p[::-1] if fl else p
    return Polygon(q)
for i in touched:
    if i != 835: assert area(A, Pa, i).symmetric_difference(area(Bm, Pb, i)).area < 1e-9 if area(A, Pa, i).is_valid else True, i
e_, w_, o_ = area(Bm, Pb, 835), area(Bm, Pb, WEST), area(A, Pa, 835)
print("valid", o_.is_valid, e_.is_valid, w_.is_valid, "areas old/east/west", round(o_.area, 4), round(e_.area, 4), round(w_.area, 4), "overlap", round(e_.intersection(w_).area, 6))
assert abs(o_.area - e_.area - w_.area) < 2e-3 and e_.intersection(w_).area < 1e-6
print("refs updated in", touched, "| POL", B777, B501, LINE, "| PAR", WEST, "| line pts", len(pts))
dg = EXP + r"\exp aetolia_thessaly.txt"
open(dg, "w", newline="").write("%d\r\n" % len(pts) + "".join("%.4f , %.4f\r\n" % q for q in Pb[LINE]["points"]))
package("thess228", [(dp, sp, "125/020: split 777/501, new line %d, border dates" % LINE), (dq, sq, "125/020: #835 split (west = %d), refs, march on #823" % WEST),
                     (dg, M + r"\digin files\exp aetolia_thessaly.txt", "digin backup: border")])
