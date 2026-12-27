r"""Oretani army (PAR 125/355 #49) end date -229.0 -> -228.9."""
import sys, os, filecmp
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper")
import export_polity_polygons as X
from event_package import package, EXP
sq = r"C:\My stuff\mapper\polareas\125\PAR355.ASC"
assert filecmp.cmp(sq, EXP + r"\PAR355_125_helike229b_draft.ASC", False), "canonical edited since helike229b"
raw = open(sq, "rb").read(); lines = raw.split(b"\r\n")
i = max(i for i, l in enumerate(lines) if l == b"Iberians - Army of the Oretani") - 1
assert lines[i] == b"-229.2   ,   -229.0"; lines[i] = b"-229.2   ,   -228.9"
dq = EXP + r"\PAR355_125_helike229c_draft.ASC"; open(dq, "wb").write(b"\r\n".join(lines))
a = X.parse_par_full(X.read_lines(sq)); b = X.parse_par_full(X.read_lines(dq))
assert [e["entryIndex"] for x, e in zip(a, b) if x != e] == [49] and len(a) == len(b)
package("helike229c", [(dq, sq, "125/355 #49: Oretani end -229.0 -> -228.9")])
