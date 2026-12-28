r"""-229: Roman winter army; Parthini and Atintanes (#323) become their own polities; Pharos and Corcyra Nigra to Greek City State.  Package rome229g."""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from par_pol_range_edit import X, locate_par, par_set_ranges
from event_package import package, EXP
M = r"C:\My stuff\mapper"
pk = open(os.path.join(HERE, "rome229_package.py"), encoding="utf-8").read()
exec(pk[pk.index("def read_par(p):"):pk.index("files, info = [], {}")])
files = []
def split(at, old, new, colour):
    def fn(cur):
        k = [i for i, r in enumerate(cur) if r[2] == old and r[0] < at < (r[1] if r[1] != -1.0 else 0)]
        assert len(k) == 1, cur
        a, b, nm, col = cur[k[0]]
        return cur[:k[0]] + [(a, at, nm, col), (at, b, new, colour)] + cur[k[0]+1:]
    return fn
def do(band, lon, ranges, new=None):
    sq = M + r"\polareas\%s\PAR%s.ASC" % (band, lon); lines, tail = read_par(sq); Ea = X.parse_par_full(X.read_lines(sq))
    for ent, fn in ranges.items():
        lines = par_set_ranges(lines, ent, fn([r[:4] for r in locate_par(lines)[ent]["ranges"]]))
    c = len(Ea); assert c == max(e["entryIndex"] for e in Ea)
    if new:
        i0 = next(i for i, l in enumerate(lines) if l.strip()); lines[i0] = lines[i0].replace(b"%d" % c, b"%d" % (c + 1), 1)
        pol, (a, b), nm, col = new
        lines += [b" %d " % (c + 1), b"   1", b" 1 ", b"%.1f   ,   %.1f" % (a, b), nm.encode(), b"%d" % col, b" 1 ", b"   %d  ,  0" % (1000 + pol)]
    dq = EXP + r"\PAR%s_%s_rome229g_draft.ASC" % (lon, band); open(dq, "wb").write(b"\r\n".join(lines) + b"\r\n" + tail)
    Eb = X.parse_par_full(X.read_lines(dq)); changed = sorted(a["entryIndex"] for a, b in zip(Ea, Eb) if a != b)
    assert len(Eb) == c + (1 if new else 0) and changed == sorted(ranges), (changed,)
    for e in Eb:
        if e["entryIndex"] in ranges or e["entryIndex"] > c: print(band, lon, e["entryIndex"], [(r["from"], r["to"], r["name"], r["colorIndex"]) for r in e["dateRanges"][-2:]])
    files.append((dq, sq, "%s/%s: PAR changed %s%s" % (band, lon, changed, ", new %d" % (c + 1) if new else "")))
    return c + 1
winter = do("130", "018", {257: split(-229.3, "Illyrian Kingdom", "Parthini", 0), 323: split(-229.3, "Illyrian Kingdom", "Atintanes", 0)}, (302, (-229.1, -228.7), "Roman Republic - Consular army", 15))
do("130", "012", {88: split(-229.1, "Illyrian Kingdom - Pharus", "Greek City State - Pharos", 4),
                  95: split(-229.1, "Illyrian Kingdom - Corcyra Nigra", "Greek City State - Corcyra Nigra", 5)})
package("rome229g", files)

plan = []
T = ("ancient index.xlsx", "transients"); A = ("animation actions.xlsx", "data")
def row(book, sheet, a, cells):
    for c, v in [("A", str(a))] + cells: plan.append(dict(book=book, sheet=sheet, a=a, row=a + 1, cell=c, old="", new=v, when=dict(col=c, value="")))
d1 = "Roman army winters in Illyria near Epidamnus until Teuta submits (place a guess; reuses the Glaucias army shape)"
row(*T, 6224, [("B", "12/28/2026"), ("C", "taulanti0314"), ("D", "-229.1"), ("E", "-228.7"), ("F", d1), ("G", "130/18"), ("H", "302"), ("I", str(winter))])
row(*A, 13219, [("B", "12/28/2026"), ("C", "-229.3"), ("E", "the Parthini and neighbors submit to the Romans; the area round Epidamnus passes from the Illyrian Kingdom to the Parthini, and Atintania to the Atintanes"), ("G", "130/18")])
row(*A, 13220, [("B", "12/28/2026"), ("C", "-229.1"), ("E", "the Romans take Pharos and Corcyra Nigra; shown as Greek city states (guess)"), ("G", "130/12")])
row(*A, 13221, [("B", "12/28/2026"), ("C", "-229.1"), ("D", "taulanti0314"), ("E", d1), ("F", "-228.7"), ("G", "130/18")])
json.dump(plan, open(EXP + r"\sheets_rome229g.json", "w"), indent=1)
