"""Fix-up to hasdrubal228 (125/355): POL29 (old Carthage north edge, now internal) ends -228.5; NIW355 #5 (island in IWA group 34
ring 2) -> Carthage from -228.5.  Package hasdrubal228b."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from par_pol_range_edit import X, load, save, pol_set_ranges
from event_package import package, EXP
M = r"C:\My stuff\mapper"
pol_src = M + r"\pols\125\POL355.PRN"; niw_src = M + r"\niw\125\NIW355.ASC"
# POL29
raw = open(pol_src, "rb").read(); tail = b"\x1a" if raw.endswith(b"\x1a") else b""
lines = (raw[:-1] if tail else raw).split(b"\r\n")
Pa = X.parse_cst_pol_full(X.read_lines(pol_src)); assert Pa[29]["dateRanges"] == [(-9998.0, -9997.0), (-600.0, -1.0)]
lines = pol_set_ranges(lines, 29, [(-9998.0, -9997.0), (-600.0, -228.5)])
dp = EXP + r"\POL355_125_hasdrubal228b_draft.PRN"; open(dp, "wb").write(b"\r\n".join(lines) + tail)
Pb = X.parse_cst_pol_full(X.read_lines(dp))
assert len(Pa) == len(Pb) and [k for k in Pa if Pa[k] != Pb[k]] == [29] and Pa[29]["points"] == Pb[29]["points"]
# NIW #5
raw = open(niw_src, "rb").read(); L = raw.split(b"\r\n")
s = lambda i: L[i].strip()
i = next(k for k in range(len(L)) if s(k).replace(b" ", b"") == b"34,2")      # the entry's only reference
a = max(k for k in range(i) if s(k).startswith(b"-9999.0"))                    # its first date range
assert s(a - 1) == b"2" and s(a - 2) == b"5" and s(a + 1) == b"UNKNOWN" and s(a + 2) == b"0" and s(a + 3).startswith(b"1990.0")
L[a - 1] = L[a - 1].replace(b"2", b"4")
L[a:a + 3] = [b"-9999.0   ,   -228.5", b"UNKNOWN", b"0", b"-228.5   ,   -1.0 ", b"Carthage", b"0", b"-1.0   ,   1990.0 ", b"UNKNOWN", b"0"]
dn = EXP + r"\NIW355_125_hasdrubal228b_draft.ASC"; open(dn, "wb").write(b"\r\n".join(L))
exec(open(os.path.join(HERE, "niw_parse.py")).read())
A, B = niw(niw_src), niw(dn)
assert len(A) == len(B) == 6 and [x["entryIndex"] for x, y in zip(A, B) if x != y] == [5]
print(B[4])
package("hasdrubal228b", [(dp, pol_src, "125/355: POL29 ends -228.5 (internal line)"), (dn, niw_src, "125/355: island #5 -> Carthage from -228.5")])
