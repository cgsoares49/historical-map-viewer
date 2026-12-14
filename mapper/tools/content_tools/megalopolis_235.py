r"""-235.0: Megalopolis joins the Achaean League: every PAR 125/020 entry named 'Megalopolis' then changes name/colour. No POL change."""
import sys, difflib
sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper"); sys.path.insert(0, r"C:\My stuff\ClaudeTest\mapper\tools\content_tools")
import export_polity_polygons as X
from par_pol_range_edit import load, save, locate_par, par_set_ranges
src = r"C:\My stuff\mapper\polareas\125\PAR020.ASC"; EXP = r"C:\My stuff\ClaudeTest\mapper\exports"; out = EXP + r"\PAR020_125_megalopolis235_draft.ASC"
XS, NEW, COL = -235.0, "Achaean League - Megalopolis", 22
E = X.parse_par_full(X.read_lines(src))
hits = [e for e in E if any(d["from"] < XS < d["to"] and "Megalopolis" in d["name"] for d in e["dateRanges"])]
for e in hits: print("  #%d type %d refs %d current %s" % (e["entryIndex"], e["areaType"], len(e["polyRefs"]), [(d["from"], d["to"], d["name"], d["colorIndex"]) for d in e["dateRanges"] if d["to"] > XS]))
L = load(src)
for e in hits:
    rg = [r[:4] for r in locate_par(L)[e["entryIndex"]]["ranges"]]
    i = next(k for k, r in enumerate(rg) if r[0] < XS < r[1]); a, b, n, c = rg[i]
    assert n == "Megalopolis", (e["entryIndex"], rg[i])
    L = par_set_ranges(L, e["entryIndex"], rg[:i] + [(a, XS, n, c), (XS, b, NEW, COL)] + rg[i + 1:])
save(out, L)
A, B = E, X.parse_par_full(X.read_lines(out)); d = open(out, "rb").read()
print("entries %d -> %d | changed %s | bareLF %d, ends ctrl-Z %s" % (len(A), len(B), [a["entryIndex"] for a, b in zip(A, B) if a != b], d.count(b"\n") - d.count(b"\r\n"), d.endswith(b"\x1a")))
print([x for x in difflib.unified_diff(open(src, "rb").read().decode("latin-1").split("\r\n"), d.decode("latin-1").split("\r\n"), lineterm="", n=0) if not x.startswith(("---", "+++", "@@"))])
open(EXP + r"\actions_rows_megalopolis235.tsv", "w", newline="").write("\t".join(map(str, [13129, "12/14/2026", XS, "", "Megalopolis joins the Achaean League", "", "125/20"])) + "\r\n")
