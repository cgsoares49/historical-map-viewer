r"""-234: light up the borders between Aetolian Mantineia (#953) and Aetolian Orchomenus (#1129): POL 125/020 #427, #428, #672 get a third range (-234.3,-1.0).
Drafts POL020 (on current canonical, incl. user's Boeotia POLs) + borders-sheet row TSV (T = third start date, U blank). Never writes C:\My stuff\mapper."""
import sys, difflib, datetime
sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper\tools\content_tools"); sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper")
import export_polity_polygons as X
from par_pol_range_edit import load, save, locate_pol, pol_set_ranges
import openpyxl, os
src = r"C:\My stuff\mapper\pols\125\POL020.PRN"; EXP = r"C:\My stuff\ClaudeTest\mapper\exports"; out = EXP + r"\POL020_125_arcadia234_draft.PRN"
L = load(src); info = locate_pol(L)
for p in (427, 428, 672):
    old = [tuple(r[:2]) for r in info[p]["ranges"]]; print("POL %d old" % p, old); assert old[-1][1] == -264.8, old
    L = pol_set_ranges(L, p, old + [(-234.3, -1.0)]); info = locate_pol(L)
save(out, L)
A, B = X.parse_cst_pol_full(X.read_lines(src)), X.parse_cst_pol_full(X.read_lines(out)); d = open(out, "rb").read(); s = open(src, "rb").read()
print("POL", len(A), "->", len(B), "changed", [k for k in A if A[k] != B[k]], "points unchanged", all(A[k]["points"] == B[k]["points"] for k in A), "bareLF", d.count(b"\n") - d.count(b"\r\n"), "ctrlZ", d.endswith(b"\x1a"))
for p in (427, 428, 672): print("  new POL %d ranges" % p, B[p]["dateRanges"])
print([x for x in difflib.unified_diff(s.decode("latin-1").split("\r\n"), d.decode("latin-1").split("\r\n"), lineterm="", n=0) if not x.startswith(("---", "+++", "@@"))])
# borders sheet rows (read the user's current OneDrive copy; rows 2934, 2935, 2990 hold #427, #428, #672)
ws = openpyxl.load_workbook(os.environ["TMPD"] + r"\ai3.xlsx", read_only=True, data_only=True)["borders"]; rows = list(ws.iter_rows(values_only=True)); lines = []
for sr, p in ((2934, 427), (2935, 428), (2990, 672)):
    r = list(rows[sr - 1]) + [None] * 24; assert str(r[3]) == "125/020" and str(r[4]) == str(p), (sr, r[3], r[4])
    cells = []
    for j in range(19):
        v = r[j]
        if isinstance(v, datetime.datetime): v = "%d/%d/%d" % (v.month, v.day, v.year)
        elif isinstance(v, float) and v == int(v) and j in (4, 5, 0): v = int(v)
        cells.append("" if v is None else str(v))
    cells += ["-234.3", ""]
    lines.append("\t".join(cells))
open(EXP + r"\borders_sheet_edits_arcadia234.tsv", "w", newline="").write("".join(l.rstrip("\t") + "\r\n" for l in lines))
print("\n".join(lines))
