r"""-229 Romans: Epidamnus relief, Issa, Teuta to Rhizon, Pharos, return home.  All reused shapes; dates only added.  Package rome229e."""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from par_pol_range_edit import X, locate_par, par_set_ranges
from event_package import package, EXP
M = r"C:\My stuff\mapper"
pk = open(os.path.join(HERE, "rome229_package.py"), encoding="utf-8").read()
exec(pk[pk.index("def read_par(p):"):pk.index("files, info = [], {}")])
ARMY = ("Roman Republic - Consular army", 15); NAV = ("Roman Republic - Consular naval expedition", 56); ILL = ("Illyrian Kingdom - Naval expedition", 12)
A_, B_, D_, H = (-229.4, -229.3), (-229.3, -229.2), (-229.2, -229.1), (-229.1, -229.0)
files = []
def add(*new):
    def fn(cur):
        out = list(cur)
        for (a, b), (nm, col) in new:
            assert not any(r[0] < b and a < r[1] and r[0] != r[1] for r in out), ("overlap", a, b, out)
            i = next((k for k, r in enumerate(out) if r[0] > a), len(out)); out.insert(i, (a, b, nm, col))
        return out
    return fn
def do(band, lon, ranges):
    sq = M + r"\polareas\%s\PAR%s.ASC" % (band, lon); lines, tail = read_par(sq); Ea = X.parse_par_full(X.read_lines(sq))
    for ent, fn in ranges.items():
        lines = par_set_ranges(lines, ent, fn([r[:4] for r in locate_par(lines)[ent]["ranges"]]))
    dq = EXP + r"\PAR%s_%s_rome229e_draft.ASC" % (lon, band); open(dq, "wb").write(b"\r\n".join(lines) + b"\r\n" + tail)
    Eb = X.parse_par_full(X.read_lines(dq)); changed = sorted(a["entryIndex"] for a, b in zip(Ea, Eb) if a != b)
    assert len(Eb) == len(Ea) and changed == sorted(ranges), (band, lon, changed)
    files.append((dq, sq, "%s/%s: ranges added to %s" % (band, lon, changed)))
    for e in Eb:
        if e["entryIndex"] in ranges: print(band, lon, e["entryIndex"], [(r["from"], r["to"], r["name"][:30]) for r in e["dateRanges"] if r["from"] > -231 and r["from"] < -228])
do("130", "018", {255: add((A_, ARMY), (H, ARMY)), 72: add((B_, NAV), (H, NAV)), 326: add((B_, ILL)), 330: add((H, NAV))})
do("130", "012", {445: add((B_, NAV), (H, NAV)), 871: add((B_, ILL)), 451: add((D_, NAV))})
package("rome229e", files)

plan = []
T = ("ancient index.xlsx", "transients"); A = ("animation actions.xlsx", "data")
def row(book, sheet, a, cells):
    for c, v in [("A", str(a))] + cells: plan.append(dict(book=book, sheet=sheet, a=a, row=a + 1, cell=c, old="", new=v, when=dict(col=c, value="")))
S = lambda *c: list(zip("GHIJKL", c))
P18 = lambda pol, par: ("130/18", str(pol), str(par)); P12 = lambda pol, par: ("130/12", str(pol), str(par))
legs = [  # file, dates, text, tile/pol/par parts
 ("cassander0314_2", A_, "rerun exp of the consular army of L. Postumius Albinus by land from Apollonia to relieve Epidamnus (route a guess)", [P18(303, 255)]),
 ("illyrians0628 & ionians0385_2a-d", B_, "rerun (naval exp) of the consuls from Epidamnus to relieve Issa and on to Pharos (route a guess)", [P18(71, 72), P12(377, 445)]),
 ("illyria0230_3a&b", B_, "rerun (naval exp) of Teuta fleeing from Issa to Rhizon", [P18(376, 326), P12(871, 871)]),
 ("syracuse0384_3", D_, "rerun (naval exp) of the Romans from Issa to take Pharos", [P12(383, 451)]),
 ("illyrians0628 & ionians0385_2a-d", H, "rerun (naval exp) of the consuls returning to Epidamnus", [P18(71, 72), P12(377, 445)]),
 ("cassander0314_2", H, "rerun exp of the consular army from Epidamnus back to Apollonia", [P18(303, 255)]),
 ("rome0229_2", H, "rerun (naval exp) of consul Postumius returning from Apollonia to Brundisium with most of the forces", [P18(379, 330)])]
for k, (fn_, (a, b), text, parts) in enumerate(legs):
    row(*T, 6218 + k, [("B", "12/28/2026"), ("C", fn_), ("D", "%.1f" % a), ("E", "%.1f" % b), ("F", text)] + S(*[x for p in parts for x in p]))
    row(*A, 13213 + k, [("B", "12/28/2026"), ("C", "%.1f" % a), ("D", fn_), ("E", text), ("F", "%.1f" % b)] + list(zip("GH", [p[0] for p in parts])))
json.dump(plan, open(EXP + r"\sheets_rome229e.json", "w"), indent=1)
