r"""-229 Argos, Phlius (-229.5) and Aegina (-228.7) join the Achaean League.  Package achaea229."""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from par_pol_range_edit import X, locate_par, par_set_ranges
from event_package import package, EXP
M = r"C:\My stuff\mapper"
pk = open(os.path.join(HERE, "rome229_package.py"), encoding="utf-8").read()
exec(pk[pk.index("def read_par(p):"):pk.index("files, info = [], {}")])
def split(at, old, new, colour):
    def fn(cur):
        k = [i for i, r in enumerate(cur) if r[2] == old and r[0] < at and (r[1] == -1.0 or at < r[1])]
        assert len(k) == 1, (old, cur)
        a, b, nm, col = cur[k[0]]
        return cur[:k[0]] + [(a, at, nm, col), (at, b, new, colour)] + cur[k[0]+1:]
    return fn
argos = split(-229.5, "Antigonid Ally - Argos", "Achaean League - Argos", 24)
ranges = {1134: argos, 176: argos, 663: split(-229.5, "Antigonid Ally - Phlius", "Achaean League - Phlius", 25),
          86: split(-228.7, "Kingdom of Macedonia - Aegina", "Achaean League - Aegina", 26),
          85: split(-228.7, "Antigonid Kingdom - Aegina", "Achaean League - Aegina", 26)}
sq = M + r"\polareas\125\PAR020.ASC"; lines, tail = read_par(sq); Ea = X.parse_par_full(X.read_lines(sq))
for ent, fn in ranges.items():
    lines = par_set_ranges(lines, ent, fn([r[:4] for r in locate_par(lines)[ent]["ranges"]]))
dq = EXP + r"\PAR020_125_achaea229_draft.ASC"; open(dq, "wb").write(b"\r\n".join(lines) + b"\r\n" + tail)
Eb = X.parse_par_full(X.read_lines(dq)); changed = sorted(a["entryIndex"] for a, b in zip(Ea, Eb) if a != b)
assert len(Eb) == len(Ea) and changed == sorted(ranges), changed
for e in Eb:
    if e["entryIndex"] in ranges: print(e["entryIndex"], [(r["from"], r["to"], r["name"], r["colorIndex"]) for r in e["dateRanges"] if -300 < r["from"] < 0])
package("achaea229", [(dq, sq, "125/020: PAR changed %s" % changed)])
plan = []
def row(a, cells):
    for c, v in [("A", str(a))] + cells: plan.append(dict(book="animation actions.xlsx", sheet="data", a=a, row=a + 1, cell=c, old="", new=v, when=dict(col=c, value="")))
row(13222, [("B", "12/28/2026"), ("C", "-229.5"), ("E", "Argos and Phlius join the Achaean League after their tyrants abdicate (date a guess; Hermione already a member)"), ("G", "125/20")])
row(13223, [("B", "12/28/2026"), ("C", "-228.7"), ("E", "Aegina joins the Achaean League (spring 228, CAH)"), ("G", "125/20")])
json.dump(plan, open(EXP + r"\sheets_achaea229.json", "w"), indent=1)
