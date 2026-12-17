r"""-234 Tegea, Mantinea, Orchomenus + Caphyae leave the (never-Achaean in our data) Arcadian state for the Aetolian League at -234.3: PAR 125/020 range edits only.
#517 Tegea, #953 Mantinea ('Arcadian League' 323 km2), #1129 Arcadian League rump (Orchomenus + Caphyae, 1253 km2). Never writes C:\My stuff\mapper."""
import sys, difflib
sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper\tools\content_tools"); sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper")
import export_polity_polygons as X
from par_pol_range_edit import load, save, locate_par, par_set_ranges
src = r"C:\My stuff\mapper\polareas\125\PAR020.ASC"; EXP = r"C:\My stuff\ClaudeTest\mapper\exports"; out = EXP + r"\PAR020_125_arcadia234_draft.ASC"
SW = -234.3
CH = {517: ("Tegea", ("Aetolian League - Tegea", 14)), 953: ("Arcadian League", ("Aetolian League - Mantineia", 15)), 1129: ("Arcadian League", ("Aetolian League - Orchomenus", 16))}
L = load(src); info = locate_par(L)
for e, (oldname, (nn, nc)) in CH.items():
    old = [r[:4] for r in info[e]["ranges"]]; assert old[-1][1] == -1.0 and old[-1][2] == oldname and old[-1][0] < SW, old[-1]
    L = par_set_ranges(L, e, old[:-1] + [(old[-1][0], SW, old[-1][2], old[-1][3]), (SW, -1.0, nn, nc)]); info = locate_par(L)
save(out, L)
A, B = X.parse_par_full(X.read_lines(src)), X.parse_par_full(X.read_lines(out)); d = open(out, "rb").read(); s = open(src, "rb").read()
print("entries %d -> %d | changed %s | bareLF %d | ends ctrl-Z %s (src %s)" % (len(A), len(B), [a["entryIndex"] for a, b in zip(A, B) if a != b], d.count(b"\n") - d.count(b"\r\n"), d.endswith(b"\x1a"), s.endswith(b"\x1a")))
for e in CH: print(" #%d" % e, [(r["from"], r["to"], r["name"], r["colorIndex"]) for r in next(x for x in B if x["entryIndex"] == e)["dateRanges"]][-3:])
print([x for x in difflib.unified_diff(s.decode("latin-1").split("\r\n"), d.decode("latin-1").split("\r\n"), lineterm="", n=0) if not x.startswith(("---", "+++", "@@"))])
day = "12/17/2026"; ac = [[13141, day, SW, "", "Tegea from independent to Aetolian League (guess; sources: NCAH VII_1.12 pp 450-1, CAH VII.23 p 747)", "", "125/20"],
      [13142, day, SW, "", "Mantinea from Arcadian League to Aetolian League (guess)", "", "125/20"],
      [13143, day, SW, "", "Orchomenus and Caphyae (Arcadian League rump) from Arcadian League to Aetolian League (guess)", "", "125/20"]]
open(EXP + r"\actions_rows_arcadia234.tsv", "w", newline="").write("".join("\t".join(map(str, r)) + "\r\n" for r in ac))
open(EXP + r"\admins_rows_aetolia_arcadia234.tsv", "w", newline="").write("".join("Aetolia\t%s\t%d\t\t%s\t\r\n" % (n, c, SW) for _, (n, c) in CH.values()))
