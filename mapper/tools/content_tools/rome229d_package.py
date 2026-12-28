r"""Everything after the battle off Paxos +0.1.  Package rome229d, on top of applied rome229c."""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from par_pol_range_edit import X, locate_par, par_set_ranges
from event_package import package, EXP
M = r"C:\My stuff\mapper"
pk = open(os.path.join(HERE, "rome229_package.py"), encoding="utf-8").read()
exec(pk[pk.index("def read_par(p):"):pk.index("files, info = [], {}")])
files = []
def move(*pairs):
    """pairs = (old range, new range); each old must match exactly one range of the entry"""
    def fn(cur):
        out = list(cur); hit = []
        for old, new in pairs:
            k = [i for i, r in enumerate(cur) if (r[0], r[1]) == old]; assert len(k) == 1, (old, cur)
            out[k[0]] = (new[0], new[1]) + tuple(cur[k[0]][2:])
        return out
    return fn
def do(band, lon, ranges):
    sq = M + r"\polareas\%s\PAR%s.ASC" % (band, lon); lines, tail = read_par(sq); Ea = X.parse_par_full(X.read_lines(sq))
    for ent, fn in ranges.items():
        lines = par_set_ranges(lines, ent, fn([r[:4] for r in locate_par(lines)[ent]["ranges"]]))
    dq = EXP + r"\PAR%s_%s_rome229d_draft.ASC" % (lon, band); open(dq, "wb").write(b"\r\n".join(lines) + b"\r\n" + tail)
    Eb = X.parse_par_full(X.read_lines(dq)); changed = sorted(a["entryIndex"] for a, b in zip(Ea, Eb) if a != b)
    assert len(Eb) == len(Ea) and changed == sorted(ranges), (band, lon, changed)
    files.append((dq, sq, "%s/%s: dates on %s" % (band, lon, changed)))
def m(a, b, c, d): return move(((a, b), (c, d)))
corcyra = move(((-232.5, -229.6), (-232.5, -229.5)), ((-229.6, -229.5), (-229.5, -229.4)), ((-229.5, -1.0), (-229.4, -1.0)))
rom1 = m(-229.6, -229.5, -229.5, -229.4); rom2 = m(-229.5, -229.4, -229.4, -229.3); epi = m(-229.6, -229.4, -229.5, -229.3)
do("125", "015", {8: corcyra, 69: epi, 222: rom1, 329: m(-229.9, -229.6, -229.9, -229.5), 331: rom1, 332: rom1, 333: rom2})
do("125", "020", {5: corcyra, 1152: rom1})
do("130", "012", {510: rom1, 872: m(-230.3, -229.3, -230.3, -229.2)})
do("130", "018", {328: epi, 329: rom2, 330: rom2})
package("rome229d", files)

plan = []
def p(book, sheet, a, row, cell, old, new, col="A", key=None):
    plan.append(dict(book=book, sheet=sheet, a=a, row=row, cell=cell, old=old, new=new, when=dict(col=col, value=key or str(a))))
T = ("ancient index.xlsx", "transients"); A = ("animation actions.xlsx", "data")
def later(v): return "%.1f" % (v + 0.1)
def shift(book, sheet, a, **cells):
    for c, v in cells.items(): p(book, sheet, a, a + 1, c, "%.1f" % v, later(v))
shift(*T, 6205, E=-229.3); shift(*T, 6209, E=-229.6); shift(*T, 6213, D=-229.6, E=-229.4)
shift(*T, 6214, D=-229.6, E=-229.5); shift(*T, 6215, D=-229.6, E=-229.5); shift(*T, 6216, D=-229.5, E=-229.4); shift(*T, 6217, D=-229.5, E=-229.4)
for row, cells in ((13193, dict(F=-229.3)), (13203, dict(F=-229.6)), (13208, dict(C=-229.6)), (13209, dict(C=-229.6, F=-229.4)),
                   (13210, dict(C=-229.6, F=-229.5)), (13211, dict(C=-229.5)), (13212, dict(C=-229.5, F=-229.4)), (13213, dict(C=-229.5, F=-229.4))):
    shift(*A, row - 1, **cells)
txt = "Illyrians besiege Issa (siege shape; start a guess; lifted by the Roman arrival c. -229.3)"
p(*T, 6205, 6206, "F", txt, txt.replace("-229.3", "-229.2")); p(*A, 13192, 13193, "E", txt, txt.replace("-229.3", "-229.2"))
for row, key, o, n in ((2942, "Greeks", "-229.5", "-229.4"), (3102, "@ILL", "-229.6", "-229.5")):
    p("ancient secondaries.xlsx", "admins", "admin-%d" % row, row, "E", o, n, key=key)
json.dump(plan, open(EXP + r"\sheets_rome229d.json", "w"), indent=1)
