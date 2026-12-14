r"""Borders-sheet paste rows for the Cleonae split (-235.1): new A 6266-6268 (POL 1088, 1089, 1090) + updated parents 579, 111."""
import sys, datetime
sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper"); sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper\tools\content_tools")
import export_polity_polygons as X
import xlsx_shared as x
EXP = r"C:\My stuff\ClaudeTest\mapper\exports"
POL = X.parse_cst_pol_full(X.read_lines(EXP + r"\POL020_125_cleonae235b_draft.PRN"))
g5 = lambda v: ("%.5f" % v).rstrip("0").rstrip(".")
def geo(p):
    q = POL[p]["points"]; return [str(len(q)), g5(q[0][0]), g5(q[0][1]), g5(q[-1][0]), g5(q[-1][1])]
def win(p):
    out = []
    for a, b in POL[p]["dateRanges"]:
        if a > -9000: out += [g5(a), "" if b == -1.0 else g5(b)]
    return (out + [""] * 4)[:4]
def day(v): d = datetime.date(1899, 12, 30) + datetime.timedelta(days=int(float(v))); return "%d/%d/%d" % (d.month, d.day, d.year)
def row(a, p, desc, note): return [str(a), "12/14/2026", "POLBND", "125/020", str(p)] + geo(p) + win(p) + [desc, note]
new = [row(6266, 1088, "phlius_argolis", "split from #579"), row(6267, 1089, "(sicyon_argolis)", "split from #111"),
       row(6268, 1090, "argos_cleonae", "freehand along the hill crest (Claude estimate)")]
NOTE = {111: "split 12/14/26 for Cleonae: #111 => 111, 1089", 579: "split 12/14/26 for Cleonae: #579 => 579, 1088"}
cols = [chr(ord("A") + i) for i in range(26)] + ["A" + chr(ord("A") + i) for i in range(11)]
parents, found = [], {}
for n, d in x.rows("ancient index.xlsx", "borders"):
    if d.get("C") == "POLBND" and d.get("D") == "125/020" and d.get("E") in ("111", "579"):
        p = int(d["E"]); found[p] = n; r = [d.get(c, "") for c in cols]
        r[1] = day(r[1]); r[5:10] = geo(p); r[10:14] = win(p)
        j = 16
        while r[j]: j += 1
        r[j] = NOTE[p]
        for k in (6, 7, 8, 9): r[k] = g5(float(r[k]))
        while r and r[-1] == "": r.pop()
        parents.append((n, r))
assert set(found) == {111, 579}, found
parents.sort()
open(EXP + r"\borders_sheet_edits_cleonae235_new.tsv", "w", newline="").write("".join("\t".join(r) + "\r\n" for r in new))
for n, r in parents:
    open(EXP + r"\borders_sheet_edits_cleonae235_parent%s.tsv" % r[4], "w", newline="").write("\t".join(r) + "\r\n")
print("parent sheet rows", found)
for r in new + [r for _, r in parents]: print(" | ".join(r))
