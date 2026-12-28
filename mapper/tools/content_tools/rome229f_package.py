r"""-229: drop Teuta's flight; Roman relief legs at Epidamnus and Issa move to new PAR entries at the end so they cover the sieges.  Package rome229f."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from par_pol_range_edit import X, locate_par, par_set_ranges
from event_package import package, EXP
M = r"C:\My stuff\mapper"
pk = open(os.path.join(HERE, "rome229_package.py"), encoding="utf-8").read()
exec(pk[pk.index("def read_par(p):"):pk.index("files, info = [], {}")])
files = []
def drop(rng):
    def fn(cur):
        out = [r for r in cur if (r[0], r[1]) != rng]; assert len(out) == len(cur) - 1, (rng, cur); return out
    return fn
def do(band, lon, ranges, new):
    """new = (pol, (from, to), name, colour) appended at the physical end"""
    sq = M + r"\polareas\%s\PAR%s.ASC" % (band, lon); lines, tail = read_par(sq); Ea = X.parse_par_full(X.read_lines(sq))
    for ent, fn in ranges.items():
        lines = par_set_ranges(lines, ent, fn([r[:4] for r in locate_par(lines)[ent]["ranges"]]))
    c = len(Ea); assert c == max(e["entryIndex"] for e in Ea)
    i0 = next(i for i, l in enumerate(lines) if l.strip()); lines[i0] = lines[i0].replace(b"%d" % c, b"%d" % (c + 1), 1)
    pol, (a, b), nm, col = new
    lines += [b" %d " % (c + 1), b"   1", b" 1 ", b"%.1f   ,   %.1f" % (a, b), nm.encode(), b"%d" % col, b" 1 ", b"   %d  ,  0" % (1000 + pol)]
    dq = EXP + r"\PAR%s_%s_rome229f_draft.ASC" % (lon, band); open(dq, "wb").write(b"\r\n".join(lines) + b"\r\n" + tail)
    Eb = X.parse_par_full(X.read_lines(dq)); changed = sorted(a["entryIndex"] for a, b in zip(Ea, Eb) if a != b)
    assert len(Eb) == c + 1 and changed == sorted(ranges) and Eb[-1]["polyRefs"][0][0] == 1000 + pol, (changed, Eb[-1])
    print(band, lon, "new PAR", c + 1, "POL", pol, [(r["from"], r["to"], r["name"]) for r in Eb[-1]["dateRanges"]])
    files.append((dq, sq, "%s/%s: ranges removed from %s; new PAR %d" % (band, lon, changed, c + 1)))
do("130", "018", {255: drop((-229.4, -229.3)), 326: drop((-229.3, -229.2))}, (303, (-229.4, -229.3), "Roman Republic - Consular army", 15))
do("130", "012", {871: drop((-229.3, -229.2)), 445: drop((-229.3, -229.2))}, (377, (-229.3, -229.2), "Roman Republic - Consular naval expedition", 56))
package("rome229f", files)
