"""-229.5 Boeotia breaks from Macedonia (keeps Opuntian Locris); -228.5 Opuntian Locris to Macedonia.  Package boeot229."""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from par_pol_range_edit import X, locate_par, par_set_ranges
from event_package import package, EXP
M = r"C:\My stuff\mapper"; sq = M + r"\polareas\125\PAR020.ASC"
pk = open(os.path.join(HERE, "rome229_package.py"), encoding="utf-8").read()
exec(pk[pk.index("def read_par(p):"):pk.index("files, info = [], {}")])
lines, tail = read_par(sq); Ea = X.parse_par_full(X.read_lines(sq))
KM = "Kingdom of Macedonia - Opuntian Locris"
PLAN = {200: ("Antigonid Ally - Boeotian League", [("Boeotia", 0)]), 563: ("Antigonid Ally - Boeotian League", [("Boeotia", 0)]),
        232: ("Antigonid Ally - Opuntian Locris", [("Boeotia - Opuntian Locris", 11), (KM, 38)]),
        44: ("Antigonid Ally - Opuntian Locris", [("Boeotia - Opuntian Locris", 11), (KM, 38)]),
        43: ("Antigonid Ally - Opuntian Locris - Atalante", [("Boeotia - Opuntian Locris - Atalante", 12), (KM + " - Atalante", 39)])}
for e, (oldname, new) in PLAN.items():
    cur = [r[:4] for r in locate_par(lines)[e]["ranges"]]
    i = next(k for k, r in enumerate(cur) if r[2] == oldname and r[1] == -1.0 and r[0] < -229.5)
    a, b, nm, col = cur[i]
    add = [(a, -229.5, nm, col)]
    if len(new) == 1: add.append((-229.5, -1.0) + new[0])
    else: add += [(-229.5, -228.5) + new[0], (-228.5, -1.0) + new[1]]
    lines = par_set_ranges(lines, e, cur[:i] + add + cur[i+1:])
dq = EXP + r"\PAR020_125_boeot229_draft.ASC"; open(dq, "wb").write(b"\r\n".join(lines) + b"\r\n" + tail)
Eb = X.parse_par_full(X.read_lines(dq)); assert len(Ea) == len(Eb) and sorted(a["entryIndex"] for a, b in zip(Ea, Eb) if a != b) == sorted(PLAN)
for e in Eb:
    if e["entryIndex"] in PLAN: print(e["entryIndex"], [(r["from"], r["to"], r["name"], r["colorIndex"]) for r in e["dateRanges"] if r["from"] < 0 and (r["to"] == -1 or r["to"] > -232)])
package("boeot229", [(dq, sq, "125/020: #200, 563 Boeotia from -229.5; #232, 44, 43 to Boeotia -229.5, Macedonia -228.5")])
