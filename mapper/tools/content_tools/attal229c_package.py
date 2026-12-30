"""-229 Attalus: territory handovers 0.1 y later (HP -229.5 -> -229.4, Lydia -229.2 -> -229.1).  Package attal229c."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from par_pol_range_edit import X, locate_par, par_set_ranges
from event_package import package, EXP
M = r"C:\My stuff\mapper"
pk = open(os.path.join(HERE, "rome229_package.py"), encoding="utf-8").read()
exec(pk[pk.index("def read_par(p):"):pk.index("files, info = [], {}")])
NEW = {-229.5: -229.4, -229.2: -229.1}; files = []
HP, LY = -229.5, -229.2
for (a, b), areas in ((("125", "025"), {10: HP, 11: HP, 750: HP, 752: HP, 753: LY, 21: LY, 22: LY, 30: LY}), (("125", "030"), {328: HP}), (("130", "024"), {10: HP, 395: HP, 401: HP})):
    sq = M + r"\polareas\%s\PAR%s.ASC" % (a, b); lines, tail = read_par(sq); Ea = X.parse_par_full(X.read_lines(sq))
    for e, d in areas.items():
        cur = [r[:4] for r in locate_par(lines)[e]["ranges"]]
        i = next(k for k, r in enumerate(cur) if r[0] == -237.5 and r[1] == d and r[2].startswith("Kingdom of Antiochus Hierax"))
        assert cur[i+1][:3] == (d, -1.0, "Pergamon"), (e, cur[i+1])
        cur[i] = (cur[i][0], NEW[d]) + tuple(cur[i][2:]); cur[i+1] = (NEW[d],) + tuple(cur[i+1][1:])
        lines = par_set_ranges(lines, e, cur)
    dq = EXP + r"\PAR%s_%s_attal229c_draft.ASC" % (b, a); open(dq, "wb").write(b"\r\n".join(lines) + b"\r\n" + tail)
    Eb = X.parse_par_full(X.read_lines(dq)); changed = sorted(x["entryIndex"] for x, y in zip(Ea, Eb) if x != y)
    assert len(Ea) == len(Eb) and changed == sorted(areas), changed
    for e in Eb:
        if e["entryIndex"] in areas: print(a, b, e["entryIndex"], [(r["from"], r["to"]) for r in e["dateRanges"] if -238 < r["from"] < -200])
    files.append((dq, sq, "%s/%s: handover to Pergamon 0.1 later" % (a, b)))
package("attal229c", files)
