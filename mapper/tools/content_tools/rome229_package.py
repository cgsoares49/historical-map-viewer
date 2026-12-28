r"""-229 Roman expedition steps 1-2 + Corcyra -> Greek City State at -229.3 + Epidamnus siege to -229.2.  Package rome229."""
import sys, os, pickle
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from par_pol_range_edit import X, locate_par, par_set_ranges
from shapely.geometry import Polygon, box
from shapely.geometry.polygon import orient
from event_package import package, EXP
M = r"C:\My stuff\mapper"; NAV = ("Roman Republic - Consular naval expedition", 56)
L1, L2 = (-229.4, -229.3), (-229.3, -229.2)
R = pickle.load(open(EXP + r"\rome229_legs.pkl", "rb"))
def clean(g):
    r = [(round(x, 4), round(y, 4)) for x, y in orient(g, -1.0).exterior.coords][:-1]
    return [q for i, q in enumerate(r) if q != r[i-1]]
def pieces(ring, bx):
    g = Polygon(ring).intersection(bx); return [clean(p) for p in sorted(getattr(g, "geoms", [g]), key=lambda p: -p.area) if p.geom_type == "Polygon" and p.area > 1e-6]
west, east = pieces(R["ION"], box(15, 35, 20, 40)), pieces(R["ION"], box(20, 35, 25, 40))
assert len(west) == 2 and len(east) == 1, (len(west), len(east))
assert sorted(q for p in west for q in p if q[0] == 20.0) == sorted(q for q in east[0] if q[0] == 20.0)
(ia, ic), ib = west, east[0]
bru = [(round(x, 4), round(y, 4)) for x, y in orient(Polygon(R["BRU"]), -1.0).exterior.coords][:-1]
assert min(q[0] for q in bru) >= 17.9999, min(q[0] for q in bru)
def read_par(p):
    raw = open(p, "rb").read(); tail = b"\x1a" if raw.endswith(b"\x1a") else b""
    lines = (raw[:-1] if tail else raw).split(b"\r\n")
    while not lines[-1].strip(): lines.pop()
    return lines, tail
files, info = [], {}
def do(band, lon, newpols=(), ranges=None, newpars=()):
    """newpols=[(name, ring)], ranges={entry: fn(list)->list}, newpars=[(name, polindex or newpol name, (from,to), area, colour)]"""
    pols = {}
    if newpols:
        sp = M + r"\pols\%s\POL%s.PRN" % (band, lon); raw = open(sp, "rb").read(); end = b"\r\n\x1a" if raw.endswith(b"\x1a") else b"\r\n"
        body = raw.rstrip(b"\x1a").rstrip(b"\r\n").split(b"\r\n"); Pa = X.parse_cst_pol_full(X.read_lines(sp)); n = int(body[0]); assert n == max(Pa) == len(Pa)
        body[0] = body[0].replace(b"%d" % n, b"%d" % (n + len(newpols)), 1)
        for k, (nm, ring) in enumerate(newpols):
            assert Polygon(ring).is_valid; pols[nm] = n + 1 + k
            body += [b" 1             %d " % pols[nm], b" 1 ", b" -9999.0  ,   -9998.0", b"%d" % len(ring)] + [("%.4f , %.4f" % q).encode() for q in ring]
        dp = EXP + r"\POL%s_%s_rome229_draft.PRN" % (lon, band); open(dp, "wb").write(b"\r\n".join(body) + end)
        Pb = X.parse_cst_pol_full(X.read_lines(dp)); assert len(Pb) == len(Pa) + len(newpols) and all(Pa[k] == Pb[k] for k in Pa)
        files.append((dp, sp, "%s/%s: NEW POL %s" % (band, lon, list(pols.values()))))
        for nm, ring in newpols:
            f = EXP + "\\" + nm + ".txt"; open(f, "w", newline="").write("%d\r\n" % len(ring) + "".join("%.4f , %.4f\r\n" % q for q in ring))
            files.append((f, M + r"\digin files\%s.txt" % nm, "digin backup"))
    sq = M + r"\polareas\%s\PAR%s.ASC" % (band, lon); lines, tail = read_par(sq); Ea = X.parse_par_full(X.read_lines(sq))
    for ent, fn in (ranges or {}).items():
        cur = [r[:4] for r in locate_par(lines)[ent]["ranges"]]; lines = par_set_ranges(lines, ent, fn(cur))
    c = len(Ea); assert c == max(e["entryIndex"] for e in Ea)
    if newpars:
        i0 = next(i for i, l in enumerate(lines) if l.strip()); lines[i0] = lines[i0].replace(b"%d" % c, b"%d" % (c + len(newpars)), 1)
        for k, (nm, pol, (a, b)) in enumerate(newpars):
            pol = pols.get(pol, pol); info[(band, lon, nm)] = (pol, c + 1 + k)
            lines += [b" %d " % (c + 1 + k), b"   1", b" 1 ", b"%.1f   ,   %.1f" % (a, b), NAV[0].encode(), b"%d" % NAV[1], b" 1 ", b"   %d  ,  0" % (1000 + pol)]
    dq = EXP + r"\PAR%s_%s_rome229_draft.ASC" % (lon, band); open(dq, "wb").write(b"\r\n".join(lines) + b"\r\n" + tail)
    Eb = X.parse_par_full(X.read_lines(dq)); changed = [a["entryIndex"] for a, b in zip(Ea, Eb) if a != b]
    assert len(Eb) == c + len(newpars) and sorted(changed) == sorted(ranges or {}), (band, lon, changed)
    files.append((dq, sq, "%s/%s: PAR changed %s, new %d" % (band, lon, changed, len(newpars))))
    for e in Eb:
        if e["entryIndex"] in (ranges or {}): print(band, lon, e["entryIndex"], [(r["from"], r["to"], r["name"], r["colorIndex"]) for r in e["dateRanges"] if -231 < r["from"] < -227])
add = lambda a, b: (lambda cur: sorted(cur + [(a, b, NAV[0], NAV[1])]))
def add_dated(a, b):   # keep chronological order: insert before the first later range
    def fn(cur):
        i = next((k for k, r in enumerate(cur) if r[0] > a), len(cur)); return cur[:i] + [(a, b, NAV[0], NAV[1])] + cur[i:]
    return fn
def end_to(old, new):
    def fn(cur):
        assert sum(1 for r in cur if (r[0], r[1]) == old) == 1, cur
        return [(new[0], new[1], r[2], r[3]) if (r[0], r[1]) == old else r for r in cur]
    return fn
def corcyra(cur):
    i = next(k for k, r in enumerate(cur) if r[2] == "Illyrian Kingdom - Corcyra"); assert (cur[i][0], cur[i][1]) == (-229.4, -1.0)
    return cur[:i] + [(-229.4, -229.3, cur[i][2], cur[i][3]), (-229.3, -1.0, "Greek City State - Corcyra", 3)] + cur[i+1:]
siege = end_to((-229.4, -229.3), (-229.4, -229.2))
do("130", "012", ranges={510: add_dated(*L1)})
do("125", "015", newpols=[("rome0229_1a", ia), ("rome0229_1c", ic)], ranges={222: add_dated(*L1), 69: siege, 8: corcyra},
   newpars=[("ion", "rome0229_1a", L1), ("head", "rome0229_1c", L1), ("corc", 48, L2)])
do("125", "020", newpols=[("rome0229_1b", ib)], ranges={5: corcyra}, newpars=[("ion", "rome0229_1b", L1)])
do("130", "018", newpols=[("rome0229_2", bru)], ranges={328: siege}, newpars=[("corc", 306, L2), ("bru", "rome0229_2", L2)])
package("rome229", files)
for k, v in info.items(): print(k, "POL %d PAR %d" % v)
