import sys, datetime
sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper"); sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper\tools\content_tools")
import export_polity_polygons as X, xlsx_shared as x
EXP = r"C:\My stuff\ClaudeTest\mapper\exports"
SRC = {"120/065": "POL065_120", "125/060": "POL060_125", "125/065": "POL065_125"}
POL = {t: X.parse_cst_pol_full(X.read_lines(EXP + "\\%s_aria303b_draft.PRN" % f)) for t, f in SRC.items()}
g5 = lambda v: ("%.5f" % v).rstrip("0").rstrip(".")
def win(t, p):
    out = []
    for a, b in POL[t][p]["dateRanges"]:
        if a > -9000: out += [g5(a), "" if b == -1.0 else g5(b)]
    return (out + [""] * 4)[:4]
def day(v): d = datetime.date(1899, 12, 30) + datetime.timedelta(days=int(float(v))); return "%d/%d/%d" % (d.month, d.day, d.year)
NOTE = {("120/065", 28): "dark -303.4..-232.5 12/21/26 (Maurya|Maurya inside Aria)", ("125/060", 40): "unlit 12/21/26 (Bactria|Bactria; start=end = off)", ("125/065", 51): "unlit 12/21/26 (Bactria|Bactria; start=end = off)"}
cols = [chr(ord("A") + i) for i in range(26)] + ["A" + chr(ord("A") + i) for i in range(11)]
found = {}
for n, d in x.rows("ancient index.xlsx", "borders"):
    k = (d.get("D"), int(d["E"])) if d.get("E", "").isdigit() else None
    if d.get("C") == "POLBND" and k in NOTE:
        found[k] = n; r = [d.get(c, "") for c in cols]; r[1] = day(r[1]); r[10:14] = win(*k)
        j = max(16, max(i for i, v in enumerate(r) if v) + 1); r[j] = NOTE[k]
        for q in (6, 7, 8, 9): r[q] = g5(float(r[q]))
        while r[-1] == "": r.pop()
        open(EXP + r"\borders_sheet_edits_aria303b_%s_%d.tsv" % (k[0].replace("/", "-"), k[1]), "w", newline="").write("\t".join(r) + "\r\n")
        print("sheet row", n, k, "|", " | ".join(r))
assert set(found) == set(NOTE), found
