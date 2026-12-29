"""Thessaly passes at -229.5 (was -229.4); Perrhaebia (#833) stays Macedonian.  Package thess229c."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from par_pol_range_edit import X, locate_par, par_set_ranges, locate_pol, pol_set_ranges
from event_package import package, EXP
M = r"C:\My stuff\mapper"; sq = M + r"\polareas\125\PAR020.ASC"; sp = M + r"\pols\125\POL020.PRN"
pk = open(os.path.join(HERE, "rome229_package.py"), encoding="utf-8").read()
exec(pk[pk.index("def read_par(p):"):pk.index("files, info = [], {}")])
lines, tail = read_par(sq); Ea = X.parse_par_full(X.read_lines(sq))
for e in (583, 585, 835, 833):
    cur = [r[:4] for r in locate_par(lines)[e]["ranges"]]; old, new = cur[-2], cur[-1]
    assert old[1] == -229.4 and new[:3] == (-229.4, -1.0, "Aetolian League - Thessaly"), (e, cur[-2:])
    if e == 833: cur = cur[:-2] + [(old[0], -1.0, old[2], old[3])]
    else: cur = cur[:-2] + [(old[0], -229.5, old[2], old[3]), (-229.5, -1.0, new[2], new[3])]
    lines = par_set_ranges(lines, e, cur)
dq = EXP + r"\PAR020_125_thess229c_draft.ASC"; open(dq, "wb").write(b"\r\n".join(lines) + b"\r\n" + tail)
Eb = X.parse_par_full(X.read_lines(dq)); assert len(Ea) == len(Eb) and sorted(a["entryIndex"] for a, b in zip(Ea, Eb) if a != b) == [583, 585, 833, 835]
raw = open(sp, "rb").read(); end = b"\r\n\x1a" if raw.endswith(b"\x1a") else b"\r\n"
body = raw.rstrip(b"\x1a").rstrip(b"\r\n").split(b"\r\n"); Pa = X.parse_cst_pol_full(X.read_lines(sp))
for p in (775, 912, 783, 911, 780, 778):
    cur = [(a, b) for a, b, _ in locate_pol(body)[p]["ranges"]]; assert cur[-1] == (-229.4, -1.0), (p, cur)
    body = pol_set_ranges(body, p, cur[:-1] + ([] if p == 778 else [(-229.5, -1.0)]))   # 778 borders Perrhaebia only: unlit again
dp = EXP + r"\POL020_125_thess229c_draft.PRN"; open(dp, "wb").write(b"\r\n".join(body) + end)
Pb = X.parse_cst_pol_full(X.read_lines(dp)); assert len(Pa) == len(Pb) and sorted(k for k in Pa if Pa[k] != Pb[k]) == [775, 778, 780, 783, 911, 912]
package("thess229c", [(dp, sp, "125/020: frontier lit from -229.5; #778 unlit"), (dq, sq, "125/020: #583, 585, 835 switch -229.5; #833 stays Macedonian")])
