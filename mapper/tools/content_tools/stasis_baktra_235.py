r"""-235.6..-235.5 Stasis dot at Bactra (Diodotus II overthrown): new PAR 125/065 dot entry at the end (drawn on top)."""
import sys, difflib
sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper"); sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper\tools\content_tools")
import export_polity_polygons as X
from par_pol_range_edit import load, save
src = r"C:\My stuff\mapper\polareas\125\PAR065.ASC"; EXP = r"C:\My stuff\ClaudeTest\mapper\exports"; out = EXP + r"\PAR065_125_stasis235_draft.ASC"
LON, LAT, A0, A1 = "66.9011", "36.7679", -235.6, -235.5      # Bactra from CIT065
L = load(src); E = X.parse_par_full(X.read_lines(src)); n = len(E); assert max(e["entryIndex"] for e in E) == n
first = next(i for i, l in enumerate(L) if l.strip()); assert L[first].strip() == str(n).encode()
L[first] = L[first].replace(str(n).encode(), str(n + 1).encode(), 1)
while L and not L[-1].strip(): L.pop()
L += [b" %d " % (n + 1), b"   1", b" 1 ", b"%.1f   ,   %.1f" % (A0, A1), b"Stasis", b"0", b"-1 ", ("%s\t%s" % (LON, LAT)).encode()]
save(out, L)
B = X.parse_par_full(X.read_lines(out)); d = open(out, "rb").read(); s = open(src, "rb").read()
print("entries %d -> %d | old unchanged %s | bareLF %d, ends ctrl-Z %s (src %s)" % (len(E), len(B), E == B[:len(E)], d.count(b"\n") - d.count(b"\r\n"), d.endswith(b"\x1a"), s.endswith(b"\x1a")))
print(B[-1]["entryIndex"], B[-1]["areaType"], [(r["from"], r["to"], r["name"], r["colorIndex"]) for r in B[-1]["dateRanges"]])
print([x for x in difflib.unified_diff(s.decode("latin-1").split("\r\n"), d.decode("latin-1").split("\r\n"), lineterm="", n=0) if not x.startswith(("---", "+++", "@@"))])
open(EXP + r"\tribal_dots_rows_stasis235.tsv", "w", newline="").write("\t".join(map(str, [7439, "12/14/2026", LON, LAT, "Stasis", "125/065", "", n + 1, A0, A1, "", "", "(Baktra)"])) + "\r\n")
open(EXP + r"\actions_rows_stasis235.tsv", "w", newline="").write("\t".join(map(str, [13130, "12/14/2026", A0, "", "Stasis in Baktra", A1, "125/65"])) + "\r\n")
