r"""-230.5: Qin absorbs Hann (120/110). PAR #570 turns Qin; the nine Hann-Qin lines go off. Drafts only."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper")
import export_polity_polygons as X
from par_pol_range_edit import load, save, par_set_ranges, pol_set_ranges
from event_package import package
M = r"C:\My stuff\mapper"; EXP = r"C:\My stuff\ClaudeTest\mapper\exports"
XS = -230.5
POLS = [793, 223, 221, 220, 536, 535, 557, 667, 677]

par = M + r"\polareas\120\PAR110.ASC"; outpar = EXP + r"\PAR120_110_hannqin230_draft.ASC"
save(outpar, par_set_ranges(load(par), 570, [(-231.3, XS, "Hann", 0), (XS, -1.0, "Qin", 0)]))
a, b = X.parse_par_full(X.read_lines(par)), X.parse_par_full(X.read_lines(outpar))
assert len(a) == len(b)
ch = [x["entryIndex"] for x, y in zip(a, b) if x != y]; assert ch == [570], ch
print("PAR", [(d["from"], d["to"], d["name"]) for x in b if x["entryIndex"] == 570 for d in x["dateRanges"]])

pol = M + r"\pols\120\POL110.PRN"; outpol = EXP + r"\POL110_120_hannqin230_draft.PRN"
data = open(pol, "rb").read(); L = data.split(b"\r\n")
old = X.parse_cst_pol_full(X.read_lines(pol))
for p in POLS:
    w = list(old[p]["dateRanges"])
    assert w[-1][1] == -1.0 and w[-1][0] < XS, (p, w)
    L = pol_set_ranges(L, p, w[:-1] + [(w[-1][0], XS)])
open(outpol, "wb").write(b"\r\n".join(L))
now = X.parse_cst_pol_full(X.read_lines(outpol))
assert now.keys() == old.keys() and all(now[k]["points"] == old[k]["points"] for k in old)
assert sorted(k for k in old if now[k]["dateRanges"] != old[k]["dateRanges"]) == sorted(POLS)
for p in POLS: print(p, old[p]["dateRanges"][-1], "->", now[p]["dateRanges"][-1])
assert open(outpol, "rb").read()[-3:] == data[-3:]
package("hannqin230", [(outpar, par, "120/110 #570 Hann becomes Qin from -230.5"),
                       (outpol, pol, "120/110 nine Hann-Qin lines off from -230.5")], [], ["sheets: Claude writes them after the copy"])
