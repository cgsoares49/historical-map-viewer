"""-229.5 northern Phocis (#1056) free of Aetolia again.  Package phoc229."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from par_pol_range_edit import X, locate_par, par_set_ranges
from event_package import package, EXP
M = r"C:\My stuff\mapper"; sq = M + r"\polareas\125\PAR020.ASC"
pk = open(os.path.join(HERE, "rome229_package.py"), encoding="utf-8").read()
exec(pk[pk.index("def read_par(p):"):pk.index("files, info = [], {}")])
lines, tail = read_par(sq); Ea = X.parse_par_full(X.read_lines(sq))
cur = [r[:4] for r in locate_par(lines)[1056]["ranges"]]
i = next(k for k, r in enumerate(cur) if r[:3] == (-232.5, -1.0, "Aetolian League"))
lines = par_set_ranges(lines, 1056, cur[:i] + [(-232.5, -229.5, "Aetolian League", cur[i][3]), (-229.5, -1.0, "Phocis", 0)] + cur[i+1:])
dq = EXP + r"\PAR020_125_phoc229_draft.ASC"; open(dq, "wb").write(b"\r\n".join(lines) + b"\r\n" + tail)
Eb = X.parse_par_full(X.read_lines(dq)); assert len(Ea) == len(Eb) and [a["entryIndex"] for a, b in zip(Ea, Eb) if a != b] == [1056]
print([(r["from"], r["to"], r["name"], r["colorIndex"]) for r in Eb[1055]["dateRanges"] if r["from"] < 0 and (r["to"] == -1 or r["to"] > -260)])
package("phoc229", [(dq, sq, "125/020: #1056 Phocis from -229.5")])
