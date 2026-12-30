"""-229 Li Mu's army ends -229.4 (125/110 #467).  Package zhao229b."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from par_pol_range_edit import X, locate_par, par_set_ranges
from event_package import package, EXP
pk = open(os.path.join(HERE, "rome229_package.py"), encoding="utf-8").read()
exec(pk[pk.index("def read_par(p):"):pk.index("files, info = [], {}")])
sq = r"C:\My stuff\mapper\polareas\125\PAR110.ASC"; lines, tail = read_par(sq); Ea = X.parse_par_full(X.read_lines(sq))
cur = [r[:4] for r in locate_par(lines)[467]["ranges"]]; assert cur == [(-229.5, -229.1, "Zhao - Army", 1)], cur
lines = par_set_ranges(lines, 467, [(-229.5, -229.4, "Zhao - Army", 1)])
dq = EXP + r"\PAR110_125_zhao229b_draft.ASC"; open(dq, "wb").write(b"\r\n".join(lines) + b"\r\n" + tail)
Eb = X.parse_par_full(X.read_lines(dq)); assert len(Ea) == len(Eb) and [a["entryIndex"] for a, b in zip(Ea, Eb) if a != b] == [467]
package("zhao229b", [(dq, sq, "125/110: #467 Zhao - Army ends -229.4")])
