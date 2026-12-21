r"""K13171: light POL 125/020 #145 (NE border Acarnania | Amphilochia-Aetolian) from -232.5. Draft only. Keeps the old (-695.5,-695.5) tombstone."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper")
import export_polity_polygons as X
from par_pol_range_edit import load, save, pol_set_ranges
M = r"C:\My stuff\mapper"; EXP = r"C:\My stuff\ClaudeTest\mapper\exports"
L = load(M + r"\pols\125\POL020.PRN"); L2 = pol_set_ranges(L, 145, [(-9998.0, -9997.0), (-695.5, -695.5), (-232.5, -1.0)])
out = EXP + r"\POL020_125_k13171_draft.PRN"; save(out, L2)
rd = lambda p: X.parse_cst_pol_full(X.read_lines(p)); a, b = rd(M + r"\pols\125\POL020.PRN"), rd(out)
print("POL count", len(a), len(b), "| changed", [k for k in a if a[k] != b[k]], "| 145 ranges", b[145]["dateRanges"], "| points same", a[145]["points"] == b[145]["points"])
raw = open(out, "rb").read(); print("bareLF", raw.count(b"\n") - raw.count(b"\r\n"), "ends ctrl-Z", raw.endswith(b"\x1a"))
