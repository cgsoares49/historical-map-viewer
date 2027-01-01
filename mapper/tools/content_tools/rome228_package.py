r"""-228: Postumius sails home once the treaty is made (rerun of the Apollonia/Brundisium fleet, 130/018 #330).  Package rome228."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from par_pol_range_edit import X, locate_par, par_set_ranges
from event_package import package, EXP
pk = open(os.path.join(HERE, "rome229_package.py"), encoding="utf-8").read()
exec(pk[pk.index("def read_par(p):"):pk.index("files, info = [], {}")])
sq = r"C:\My stuff\mapper\polareas\130\PAR018.ASC"
lines, tail = read_par(sq); Ea = X.parse_par_full(X.read_lines(sq))
cur = [r[:4] for r in locate_par(lines)[330]["ranges"]]
for r in cur: print(r)
assert cur[-1][1] <= -228.7
lines = par_set_ranges(lines, 330, cur + [(-228.7, -228.6, cur[-1][2], cur[-1][3])])
dq = EXP + r"\PAR018_130_rome228_draft.ASC"; open(dq, "wb").write(b"\r\n".join(lines) + b"\r\n" + tail)
Eb = X.parse_par_full(X.read_lines(dq))
assert len(Ea) == len(Eb) and [a["entryIndex"] for a, b in zip(Ea, Eb) if a != b] == [330]
print("new:", [(r["from"], r["to"], r["name"], r["colorIndex"]) for r in Eb[329]["dateRanges"]])
package("rome228", [(dq, sq, "130/018: PAR #330 new date range -228.7..-228.6 (Postumius sails home)")])
