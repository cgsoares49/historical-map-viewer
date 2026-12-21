r"""Borders-sheet paste rows for the Aria carve: new A 6300 (POL34, split from #25), 6301 (POL35 connector) + updated parent rows."""
import sys, datetime
sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper"); sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper\tools\content_tools")
import export_polity_polygons as X
import xlsx_shared as x
EXP = r"C:\My stuff\ClaudeTest\mapper\exports"
POLS = {"120/060": X.parse_cst_pol_full(X.read_lines(EXP + r"\POL060_120_aria303_draft.PRN")), "120/065": X.parse_cst_pol_full(X.read_lines(EXP + r"\POL065_120_aria303_draft.PRN"))}
g5 = lambda v: ("%.5f" % v).rstrip("0").rstrip(".")
def geo(t, p):
    q = POLS[t][p]["points"]; return [str(len(q)), g5(q[0][0]), g5(q[0][1]), g5(q[-1][0]), g5(q[-1][1])]
def win(t, p):
    out = []
    for a, b in POLS[t][p]["dateRanges"]:
        if a > -9000: out += [g5(a), "" if b == -1.0 else g5(b)]
    return (out + [""] * 4)[:4]
def day(v): d = datetime.date(1899, 12, 30) + datetime.timedelta(days=int(float(v))); return "%d/%d/%d" % (d.month, d.day, d.year)
cols = [chr(ord("A") + i) for i in range(26)] + ["A" + chr(ord("A") + i) for i in range(11)]
NOTE = {("120/060", 25): "split 12/21/26 for Aria: #25 => 25, 34", ("120/060", 7): "relit -303.4 12/21/26 (Aria|Drangiana border, Seleucid/Maurya)", ("120/060", 8): "end -237.5 -> -232.5 12/21/26 (Aria core|extension border)",
        ("120/065", 7): "relit -303.4 12/21/26 (Aria|Drangiana border, Seleucid/Maurya)", ("120/065", 5): "end -237.5 -> -232.5 12/21/26 (Aria core|extension border)", ("120/065", 6): "end -237.5 -> -232.5 12/21/26 (Aria core|extension border)"}
want = set(NOTE); found = {}; parents = []; desc25 = None
for n, d in x.rows("ancient index.xlsx", "borders"):
    t, e = d.get("D"), d.get("E")
    if d.get("C") == "POLBND" and e and e.isdigit() and (t, int(e)) in want:
        key = (t, int(e)); found[key] = n; r = [d.get(c, "") for c in cols]
        if key == ("120/060", 25): desc25 = d.get("O", "")
        r[1] = day(r[1]); r[5:10] = geo(*key); r[10:14] = win(*key)
        j = max(16, max(i for i, v in enumerate(r) if v) + 1)      # after the last used cell (rows have intentional gaps)
        r[j] = NOTE[key]
        for k in (6, 7, 8, 9): r[k] = g5(float(r[k]))
        while r and r[-1] == "": r.pop()
        parents.append((n, key, r))
missing = want - set(found); print("parent sheet rows:", {"%s #%d" % k: v for k, v in sorted(found.items())}, "| MISSING:", sorted(missing))
row = lambda a, t, p, desc, note: [str(a), "12/21/2026", "POLBND", t, str(p)] + geo(t, p) + win(t, p) + [desc, note]
new = [row(6300, "120/060", 34, desc25 or "", "split from #25"), row(6301, "120/060", 35, "aria_drangiana", "Aria|Drangiana connector from the POL25 vertex to the west end of #7 (Claude estimate)")]
open(EXP + r"\borders_sheet_edits_aria303_new.tsv", "w", newline="").write("".join("\t".join(r) + "\r\n" for r in new))
for n, key, r in sorted(parents):
    open(EXP + r"\borders_sheet_edits_aria303_parent%s_%d.tsv" % (key[0].replace("/", "-"), key[1]), "w", newline="").write("\t".join(r) + "\r\n")
for r in new: print("NEW   ", " | ".join(r))
for n, key, r in sorted(parents): print("ROW %d %s #%d: " % (n, key[0], key[1]) + " | ".join(r))
