"""-229.4 Tenedos keeps its island name under Pergamon (#11, color 3).  Package attal229d."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from par_pol_range_edit import X, locate_par, par_set_ranges
from event_package import package, EXP
pk = open(os.path.join(HERE, "rome229_package.py"), encoding="utf-8").read()
exec(pk[pk.index("def read_par(p):"):pk.index("files, info = [], {}")])
sq = r"C:\My stuff\mapper\polareas\125\PAR025.ASC"; lines, tail = read_par(sq); Ea = X.parse_par_full(X.read_lines(sq))
cur = [r[:4] for r in locate_par(lines)[11]["ranges"]]
i = next(k for k, r in enumerate(cur) if r[:3] == (-229.4, -1.0, "Pergamon"))
assert cur[i-1][2].endswith("Tenedos"), cur[i-1]
cur[i] = (-229.4, -1.0, "Pergamon - Tenedos", 3)
lines = par_set_ranges(lines, 11, cur)
dq = EXP + r"\PAR025_125_attal229d_draft.ASC"; open(dq, "wb").write(b"\r\n".join(lines) + b"\r\n" + tail)
Eb = X.parse_par_full(X.read_lines(dq)); assert len(Ea) == len(Eb) and [a["entryIndex"] for a, b in zip(Ea, Eb) if a != b] == [11]
package("attal229d", [(dq, sq, "125/025: #11 Pergamon - Tenedos (color 3) from -229.4")])
