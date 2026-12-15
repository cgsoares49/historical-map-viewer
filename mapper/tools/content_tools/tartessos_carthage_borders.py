r"""Borders-sheet paste rows for the -234.5 Tartessos/Carthage split: new A 6269-6271 (POL350 #26, POL355 #29, #30) + updated parent POL355 #16."""
import sys
sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper"); sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper\tools\content_tools")
import export_polity_polygons as X, xlsx_shared as x
EXP = r"C:\My stuff\ClaudeTest\mapper\exports"
POL = {t: X.parse_cst_pol_full(X.read_lines(EXP + r"\POL%s_125_tartessos234_draft.PRN" % t)) for t in ("350", "355")}
g5 = lambda v: ("%.5f" % v).rstrip("0").rstrip(".")
def geo(t, p): q = POL[t][p]["points"]; return [str(len(q)), g5(q[0][0]), g5(q[0][1]), g5(q[-1][0]), g5(q[-1][1])]
def win(t, p):
    out = []
    for a, b in POL[t][p]["dateRanges"]:
        if a > -9000: out += [g5(a), "" if b == -1.0 else g5(b)]
    return (out + [""] * 4)[:4]
def row(a, t, p, desc, note): return [str(a), "12/15/2026", "POLBND", "125/" + t, str(p)] + geo(t, p) + win(t, p) + [desc, note]
new = [row(6269, "350", 26, "tartessos_carthage", "user's cgs line (Guadalquivir estuary NE) + Claude crest continuation along the Sierra Morena"),
       row(6270, "355", 29, "exp tartessos_oretani", "split from #16"),
       row(6271, "355", 30, "tartessos_carthage", "continuation of 350 #26 east of lon -5.0 (Claude estimate along the crest)")]
cols = [chr(ord("A") + i) for i in range(26)] + ["A" + chr(ord("A") + i) for i in range(11)]
def day(v):
    import datetime; d = datetime.date(1899, 12, 30) + datetime.timedelta(days=int(float(v))); return "%d/%d/%d" % (d.month, d.day, d.year)
par = None
for n, d in x.rows("ancient index.xlsx", "borders"):
    if d.get("C") == "POLBND" and d.get("D") == "125/355" and d.get("E") == "16":
        par = n; r = [d.get(c, "") for c in cols]; r[1] = day(r[1]); r[5:10] = geo("355", 16); r[10:14] = win("355", 16)
        j = 16
        while r[j]: j += 1
        r[j] = "split 12/15/26 for Carthage: #16 => 16, 29"
        for k in (6, 7, 8, 9): r[k] = g5(float(r[k]))
        while r and r[-1] == "": r.pop()
        par_row = r
open(EXP + r"\borders_sheet_edits_tartessos234_new.tsv", "w", newline="").write("".join("\t".join(r) + "\r\n" for r in new))
open(EXP + r"\borders_sheet_edits_tartessos234_parent355_16.tsv", "w", newline="").write("\t".join(par_row) + "\r\n")
print("parent sheet row", par)
for r in new + [par_row]: print(" | ".join(r))
