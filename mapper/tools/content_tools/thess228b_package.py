"""-228: internal Macedonia/Thessaly border (POL 125/020 173, 776, 777) ends at -228.5.  Package thess228b."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from par_pol_range_edit import X, locate_pol, pol_set_ranges, load, save
from event_package import package, EXP
sp = r"C:\My stuff\mapper\pols\125\POL020.PRN"
Pa = X.parse_cst_pol_full(X.read_lines(sp)); L = load(sp)
for p in (173, 776, 777):
    cur = [(a, b) for a, b, _ in locate_pol(L)[p]["ranges"]]; a, b = cur[-1]
    assert b == -1.0 and a < -228.5, (p, cur)
    L = pol_set_ranges(L, p, cur[:-1] + [(a, -228.5)]); print(p, cur[1:], "->", (a, -228.5))
dp = EXP + r"\POL020_125_thess228b_draft.PRN"; save(dp, L)
Pb = X.parse_cst_pol_full(X.read_lines(dp))
assert len(Pa) == len(Pb) and sorted(k for k in Pa if Pa[k] != Pb[k]) == [173, 776, 777] and all(Pa[k]["points"] == Pb[k]["points"] for k in Pa)
package("thess228b", [(dp, sp, "125/020: POL 173, 776, 777 end -228.5")])
