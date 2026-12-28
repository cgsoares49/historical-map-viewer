r"""Re-lay the -229 Illyrian war from -229.9 (dates only).  Package rome229c, on top of applied rome229b."""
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
    dq = EXP + r"\PAR%s_%s_rome229c_draft.ASC" % (lon, band); open(dq, "wb").write(b"\r\n".join(lines) + b"\r\n" + tail)
    Eb = X.parse_par_full(X.read_lines(dq)); changed = sorted(a["entryIndex"] for a, b in zip(Ea, Eb) if a != b)
    assert len(Eb) == len(Ea) and changed == sorted(ranges), (band, lon, changed)
    files.append((dq, sq, "%s/%s: dates on %s" % (band, lon, changed)))
def m(a, b, c, d): return move(((a, b), (c, d)))
corcyra = move(((-232.5, -229.4), (-232.5, -229.6)), ((-229.4, -229.2), (-229.6, -229.5)), ((-229.2, -1.0), (-229.5, -1.0)))
rom1 = m(-229.3, -229.2, -229.6, -229.5); rom2 = m(-229.2, -229.1, -229.5, -229.4); epi = m(-229.4, -229.1, -229.6, -229.4)
south = m(-229.7, -229.6, -229.9, -229.8); paxos = m(-229.5, -229.3, -229.7, -229.5)
do("125", "015", {8: corcyra, 69: epi, 222: rom1, 328: south, 329: m(-229.7, -229.4, -229.9, -229.6), 330: paxos, 331: rom1, 332: rom1, 333: rom2})
do("125", "020", {5: corcyra, 1149: m(-229.6, -229.4, -229.8, -229.6), 1150: paxos, 1151: paxos, 1152: rom1})
do("130", "012", {510: rom1, 872: m(-230.3, -229.2, -230.3, -229.3)})
do("130", "018", {327: south, 328: epi, 329: rom2, 330: rom2})
cs = M + r"\cities\125\CIT020.TXT"; raw = open(cs, "rb").read(); L = raw.split(b"\r\n")
i = next(k for k, l in enumerate(L) if l.strip() == b"Paxos (battle)"); old = L[i-1]
assert old.split() == [b"-229.5", b",", b"-209.5"], old
L[i-1] = old.replace(b"-229.5", b"-229.7").replace(b"-209.5", b"-209.7")
cd = EXP + r"\CIT020_rome229c_draft.TXT"; open(cd, "wb").write(b"\r\n".join(L)); files.append((cd, cs, "Paxos (battle) -229.7 .. -209.7"))
package("rome229c", files)

# workbook plan
plan = []
def p(book, sheet, a, row, cell, old, new, col="A", key=None):
    plan.append(dict(book=book, sheet=sheet, a=a, row=row, cell=cell, old=old, new=new, when=dict(col=col, value=key or str(a))))
T = ("ancient index.xlsx", "transients"); A = ("animation actions.xlsx", "data")
def dates(book, sheet, a, cols, old, new):
    for c, o, n in zip(cols, old, new):
        if o != n: p(book, sheet, a, a + 1, c, "%.1f" % o, "%.1f" % n)
for a, o, n in ((6205, (-230.3,-229.2), (-230.3,-229.3)), (6208, (-229.7,-229.6), (-229.9,-229.8)), (6209, (-229.7,-229.4), (-229.9,-229.6)),
                (6210, (-229.6,-229.4), (-229.8,-229.6)), (6211, (-229.5,-229.3), (-229.7,-229.5)), (6212, (-229.5,-229.3), (-229.7,-229.5)),
                (6213, (-229.4,-229.1), (-229.6,-229.4)), (6214, (-229.3,-229.2), (-229.6,-229.5)), (6215, (-229.3,-229.2), (-229.6,-229.5)),
                (6216, (-229.2,-229.1), (-229.5,-229.4)), (6217, (-229.2,-229.1), (-229.5,-229.4))):
    dates(*T, a, "DE", o, n)
for row, o, n in ((13193, (-230.3,-229.2), (-230.3,-229.3)), (13202, (-229.7,-229.6), (-229.9,-229.8)), (13203, (-229.7,-229.4), (-229.9,-229.6)),
                  (13204, (-229.6,-229.4), (-229.8,-229.6)), (13205, (-229.5,-229.3), (-229.7,-229.5)), (13206, (-229.5,-229.3), (-229.7,-229.5)),
                  (13207, (-229.5,-209.5), (-229.7,-209.7)), (13209, (-229.4,-229.1), (-229.6,-229.4)), (13210, (-229.3,-229.2), (-229.6,-229.5)),
                  (13212, (-229.2,-229.1), (-229.5,-229.4)), (13213, (-229.2,-229.1), (-229.5,-229.4))):
    dates(*A, row - 1, "CF", o, n)
p(*A, 13207, 13208, "C", "-229.4", "-229.6"); p(*A, 13210, 13211, "C", "-229.2", "-229.5")
txt = "Illyrians besiege Issa (siege shape; start a guess; lifted by the Roman arrival c. -229.2)"
p(*T, 6205, 6206, "F", txt, txt.replace("-229.2", "-229.3")); p(*A, 13192, 13193, "E", txt, txt.replace("-229.2", "-229.3"))
for c, o, n in (("N", "-229.5", "-229.7"), ("O", "-209.5", "-209.7")): p("cities.xlsx", "cities", 1156, 1051, c, o, n)
for c, o, n in (("F", "-229.5", "-229.7"), ("G", "-209.5", "-209.7")): p("cities.xlsx", "cards", "card-paxos", 551, c, o, n, key="125/020")
for row, key, o, n in ((2, "Acarnania", "-229.5", "-229.7"), (42, "Achaea", "-229.6", "-229.8"), (2942, "Greeks", "-229.2", "-229.5"), (3102, "@ILL", "-229.4", "-229.6")):
    p("ancient secondaries.xlsx", "admins", "admin-%d" % row, row, "E", o, n, key=key)
json.dump(plan, open(EXP + r"\sheets_rome229c.json", "w"), indent=1)
