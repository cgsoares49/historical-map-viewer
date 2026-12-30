"""-229 Battle of Koloe: CIT025 entry 67 (city ID 1050), battle symbol at the shared army head.  Package koloe229."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from par_pol_range_edit import X
from event_package import package, EXP
src = r"C:\My stuff\mapper\cities\125\CIT025.TXT"
raw = open(src, "rb").read(); assert raw.endswith(b"\r\n\x1a")
if raw.startswith(b" 67\r\n"): cut = raw.index(b" 67\r\n 1\r\n  -229.2"); raw = b" 66" + raw[3:cut] + b"\x1a"
assert raw.startswith(b" 66\r\n")
new = b" 67\r\n 1\r\n  -229.3  ,    -209.3\r\nKoloe (battle)\r\n1050\r\n -1 \r\n   7 \r\n1\r\n27.9\t38.66\r\n"
dp = EXP + r"\CIT025_koloe229_draft.TXT"; open(dp, "wb").write(b" 67\r\n" + raw[5:-1] + new + b"\x1a")
A = X.parse_cit_full(X.read_lines(src)); B = X.parse_cit_full(X.read_lines(dp))
assert len(B) == 67 and B[:66] == A[:66]; print(len(A), "->", len(B), B[-1])
package("koloe229", [(dp, src, "125/025: CIT entry 67 Koloe (battle), ID 1050")])
